# Naptime

<!-- agent-hint
covers: what the skill does, install, sentences to say, the mute setting, links to the docs
source: __init__.py, pyproject.toml, locale/en-US/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill puts the voice listener to sleep when you ask.
A sleeping listener does not send your speech to speech-to-text.
To wake it, say the wake word, then "wake up".

## Install

```bash
uv pip install --prerelease=allow ovos-skill-naptime
```

The releases that match these pages are prereleases, so the command needs `--prerelease=allow`.
Run it in the Python environment that runs OpenVoiceOS, then restart OpenVoiceOS.

The skill needs a listener that handles the sleep message, such as
[ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener).
It needs no internet connection and no API key.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "Go to sleep" | The listener sleeps. | `I'm going to sleep. Say '{wake_word}, wake up' to get my attention again.` |
| "Nap time" | The listener sleeps. | `Alright, going to sleep. You can rouse me by saying '{wake_word}, wake up'.` |
| "Take a power nap" | The listener sleeps. | `Going to sleep now. Say '{wake_word}, wake up' to get me up.` |
| "Enter sleep mode" | The listener sleeps. | `I'm going to sleep. Say '{wake_word}, wake up' to get my attention again.` |
| "Stop listening" | The listener sleeps. | `Going to sleep now. Say '{wake_word}, wake up' to get me up.` |
| The wake word, then "wake up" | The listener wakes. | `I'm awake` |

The skill picks one of its sleep sentences at random.
`{wake_word}` is the name of your wake word in the configuration, for example `hey_mycroft`.

Sentences in other languages include "vai dormir" (pt-PT), "va dormir" (fr-FR) and "geh schlafen" (de-DE).

## Settings

| Key | Default | Effect |
| :--- | :--- | :--- |
| `mute` | `false` | When `true`, the skill mutes the audio output while the listener sleeps. |

The settings file is `~/.config/mycroft/skills/ovos-skill-naptime.openvoiceos/settings.json`.

```json
{
  "mute": true
}
```

The mute needs a volume plugin, such as
[ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa).

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | Intents, the two ways to wake the listener, languages and limits. |
| [Bus messages](docs/bus-messages.md) | Messages, the listen sound, the Mark 1 eyes and the face on the screen. |
| [Naptime in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/skill-examples-alerts-time/) | The skill among the other OpenVoiceOS skills. |

## Related projects

- [ovos-core](https://github.com/OpenVoiceOS/ovos-core): the assistant core that loads this skill.
- [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the framework of this skill.

## Credits

- OpenVoiceOS
- Mycroft AI

## License

[Apache License 2.0](LICENSE).
