# AGENTS.md

`ovos-skill-naptime` is an OpenVoiceOS skill that puts the voice listener to sleep and wakes it.
The skill is one class, `NapTimeSkill`, with the skill id `ovos-skill-naptime.openvoiceos`.

## Map

| Path | Content |
| :--- | :--- |
| `__init__.py` | The skill: two intents, the sleep and wake-up events, Mark 1 eyes, face. |
| `locale/<lang>/` | Intents, blacklist, dialogs and `skill.json` for each language. |
| `test/unittests/` | Load, topic, dialog and intent file tests. |
| `test/end2end/` | `ovoscope` tests, with golden and negative utterances in JSONL. |
| `pyproject.toml` | Package metadata, entry point, dependencies, routing rate floor. |
| `version.py` | The release workflow writes it. Do not edit it. |
| `docs/` | User and developer pages, and `check_examples.py`. |

## Commands

Install for tests. CI installs the built package, so install again after a source change.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow ".[test]"
```

Tests of `.github/workflows/build-tests.yml` and `coverage.yml`:

```bash
.venv/bin/pytest test/unittests test/end2end/test_plugin.py
```

Tests of `.github/workflows/ovoscope.yml`, which needs the system packages `swig` and `libfann-dev`:

```bash
.venv/bin/pytest test/end2end/
```

Lint: `.github/workflows/lint.yml` runs `ruff`, which only reports.
It also runs `actionlint` over the workflow files, and a finding there fails the job.

```bash
uvx ruff check .
```

Docs tables against the source:

```bash
python3 docs/check_examples.py
```

## Rules that tests and workflows enforce

- Each `speak_dialog` name is a string literal, and each locale with dialogs has that file.
- Each dialog line of a locale holds `{wake_word}` when the en-US file of that name uses it.
- Each locale with an intent file has a golden utterance file in `test/end2end/`.
- Each locale with negative utterances also has golden utterances.
- A golden utterance routes to its intent, and a negative utterance reaches no intent of the skill.
- The routing rate floor is `ovoscope_min_routing_rate` in `pyproject.toml`.
- The ru-RU blacklist must not stop the sleep sentences of that language.
- `.github/workflows/skill-check.yml` fails when the en-US locale is missing.
- The sleep intent puts `ovos.listener.sleep` on the bus.
- The wake-up handler runs one time for `ovos.listener.awoken` or `mycroft.awoken`.
- A typed wake-up restores the device without an answer from the listener, and speaks `i_am_awake` one time.
- The release workflow runs when a pull request merges into `dev`.
- The label workflow reads conventional commit titles.
