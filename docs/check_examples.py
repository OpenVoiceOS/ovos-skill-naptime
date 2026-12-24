#!/usr/bin/env python3
"""Compare the tables of README.md and docs/ with the source files.

Standard library only. Reads __init__.py as an AST, pyproject.toml and the
locale files as text. Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
# Topic of each SpecMessage member the skill uses (ovos_spec_tools/messages.py)
SPEC_TOPICS = {"SpecMessage.LISTENER_SLEEP": "ovos.listener.sleep",
               "SpecMessage.LISTENER_AWOKEN": "ovos.listener.awoken"}
# Message of each EnclosureAPI method (ovos_gui_api_client/enclosure.py)
EYE_TOPICS = {"eyes_brightness": "enclosure.eyes.level", "eyes_look": "enclosure.eyes.look",
              "eyes_reset": "enclosure.eyes.reset", "eyes_blink": "enclosure.eyes.blink"}

errors = []
compared = 0


def check(ok, what):
    global compared
    compared += 1
    if not ok:
        errors.append(what)


def tables(page):
    """Map each table header of a page to its rows."""
    found, header = {}, None
    for line in (ROOT / page).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            header = tuple(cells)
            found[header] = []
        elif not all(set(c) <= set(":-") for c in cells):
            found[header].append(cells)
    return found


def squash(text):
    return " ".join(text.split())


def lines(lang, name):
    text = (LOCALE / lang / name).read_text(encoding="utf-8")
    return [squash(l) for l in text.splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def expand(template):
    group = re.search(r"[(\[]([^()\[\]]*)[)\]]", template)
    if not group:
        return {squash(template).lower()}
    options = group.group(1).split("|")
    if group.group(0).startswith("["):
        options.append("")
    out = set()
    for option in options:
        out |= expand(template[:group.start()] + option + template[group.end():])
    return out


def sentences(lang, intent):
    out = set()
    for line in lines(lang, intent):
        out |= expand(line)
    return out


def quoted(cell):
    return re.findall(r'"([^"]*)"', cell)


def code(cell):
    return cell.strip("`")


tree = ast.parse((ROOT / "__init__.py").read_text(encoding="utf-8"))
calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
         and isinstance(n.func, ast.Attribute)]


def source_name(node):
    """A topic as the source writes it: SpecMessage.X or a quoted string."""
    if isinstance(node, ast.Constant):
        return json.dumps(node.value)
    return ast.unparse(node)


# package, skill id, settings
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
skill_id = next(iter(project["entry-points"]["ovos.plugin.skill"]))
readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
check(f"uv pip install --prerelease=allow {project['name']}\n" in readme_text,
      "README: install line")
check(f"skills/{skill_id}/settings.json" in readme_text, "README: settings path")

settings = {c.args[0].value: json.dumps(c.args[1].value) for c in calls
            if ast.unparse(c.func) == "self.settings.get"}
readme = tables("README.md")
documented = {code(r[0]): code(r[1]) for r in readme[("Key", "Default", "Effect")]}
check(documented == settings, f"README settings {documented} != source {settings}")

# what to say, en-US
sleep = sentences("en-US", "naptime.intent")
wake = sentences("en-US", "wake_up.intent")
sleep_answers = set(lines("en-US", "going_to_sleep.dialog"))
wake_answers = set(lines("en-US", "i_am_awake.dialog"))
for say, result, answer in readme[("You say", "Result", "It answers")]:
    is_wake = result == "The listener wakes."
    check(quoted(say)[0].lower() in (wake if is_wake else sleep),
          f"README: {say} is not in the intent file")
    check(squash(answer[1:-1]) in (wake_answers if is_wake else sleep_answers),
          f"README: {answer} is not in the dialog file")

# intents
voice = tables("docs/voice-commands.md")
intents = {}
for func in ast.walk(tree):
    if not isinstance(func, ast.FunctionDef):
        continue
    for dec in func.decorator_list:
        if isinstance(dec, ast.Call) and ast.unparse(dec.func) == "intent_handler":
            context = [v for k in dec.keywords if k.arg == "requires_context"
                       for v in ast.literal_eval(k.value)]
            intents[dec.args[0].value] = (func.name, ", ".join(context) or "none")
documented = {code(r[0]): (code(r[1]), code(r[2]))
              for r in voice[("Intent file", "Handler", "Needs context")]}
check(documented == intents, f"intents {documented} != source {intents}")

# blacklist words, en-US
page = (ROOT / "docs/voice-commands.md").read_text(encoding="utf-8")
sentence = re.search(r"In en-US these words are (.*)\.", page).group(1)
words = set(re.findall(r"`([^`]+)`", sentence))
check(words == set(lines("en-US", "naptime.blacklist")), f"blacklist words {words}")

# dialogs
spoken = {f"{c.args[0].value}.dialog" for c in calls if c.func.attr == "speak_dialog"}
documented = {code(r[0]) for r in voice[("Dialog file", "When the skill speaks it")]}
check(documented == spoken, f"dialogs {documented} != source {spoken}")

# languages
for lang, asleep, awake in voice[("Language", "Sleep sentence",
                                  "Text for the wake intent")]:
    if asleep == "Not supported":
        check(not list(LOCALE.glob(f"{lang.split('-')[0]}*")),
              f"{lang}: a locale folder exists")
        continue
    check(quoted(asleep)[0].lower() in sentences(lang, "naptime.intent"),
          f"{lang}: {asleep} is not in naptime.intent")
    check(quoted(awake)[0].lower() in sentences(lang, "wake_up.intent"),
          f"{lang}: {awake} is not in wake_up.intent")

# bus messages
bus = tables("docs/bus-messages.md")
sent = {source_name(n.args[0]) for n in ast.walk(tree) if isinstance(n, ast.Call)
        and ast.unparse(n.func) in ("Message", "message.forward")}
received = {source_name(c.args[0]) for c in calls
            if ast.unparse(c.func) == "self.add_event"}
for header, actual in ((("Message", "In the source", "When"), sent),
                       (("Message", "In the source", "What the skill does"), received)):
    documented = {code(r[1]) for r in bus[header]}
    check(documented == actual, f"messages {documented} != source {actual}")
    for topic, name, _ in bus[header]:
        name = code(name)
        expected = SPEC_TOPICS.get(name, name.strip('"'))
        check(code(topic) == expected, f"topic {topic} does not match {name}")

eyes = {c.func.attr for c in calls if ast.unparse(c.func).startswith("self.enclosure.")}
documented = {code(r[0]): code(r[1]) for r in bus[("Method call", "Message", "When")]}
check(documented == {m: EYE_TOPICS.get(m) for m in eyes},
      f"eye methods {documented} != source {eyes}")

for error in errors:
    print("FAIL", error)
print(f"compared: {compared}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
