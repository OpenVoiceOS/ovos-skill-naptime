# Bus messages

<!-- agent-hint
covers: messages sent and received, the listen sound patch, Mark 1 eyes, the face on the screen
source: __init__.py
generated: no
verify: python3 docs/check_examples.py
see: voice-commands.md
-->

This page is for a developer who connects a component to the sleep mode.
It lists what the skill sends, what it receives and what it draws.

## Messages that the skill sends

| Message | In the source | When |
| :--- | :--- | :--- |
| `ovos.listener.sleep` | `SpecMessage.LISTENER_SLEEP` | After the sleep sentence. |
| `mycroft.volume.mute` | `"mycroft.volume.mute"` | After the sleep intent, when `mute` is `true`. |
| `mycroft.volume.unmute` | `"mycroft.volume.unmute"` | At wake-up, when `mute` is `true`. |
| `configuration.patch` | `"configuration.patch"` | When the skill changes `confirm_listening`. |
| `recognizer_loop:wake_up` | `"recognizer_loop:wake_up"` | When `wake_up.intent` matches. |

## Messages that the skill receives

| Message | In the source | What the skill does |
| :--- | :--- | :--- |
| `ovos.listener.sleep` | `SpecMessage.LISTENER_SLEEP` | Dims the Mark 1 eyes, shows the sleeping face, sets the `sleeping_state` context. |
| `ovos.listener.awoken` | `SpecMessage.LISTENER_AWOKEN` | Undoes the mute and the patch, removes the context, shows the awake eyes and face. |

The older names of these two messages are `recognizer_loop:sleep` and `mycroft.awoken`.
`ovos-bus-client` translates between the two names by default.

The skill reacts to both messages from any sender.
A different component can thus start the sleep mode.
In that case, the skill does not mute the audio and does not change `confirm_listening`.
A wake-up by voice is then silent.

## Listen sound

The sleep intent reads `confirm_listening` from the configuration.
When the value is `true`, the skill sends this message data:

```json
{
  "config": {
    "confirm_listening": false
  }
}
```

At wake-up, it sends the same message with `true`.
The patch stays in memory and changes no configuration file.

## Mark 1 eyes

The skill sends these enclosure messages on each device.
A Mark 1 enclosure draws them.

| Method call | Message | When |
| :--- | :--- | :--- |
| `eyes_brightness` | `enclosure.eyes.level` | Dims from 30 to 12 at sleep, and returns to 30 at wake-up. |
| `eyes_look` | `enclosure.eyes.look` | Looks down at sleep. |
| `eyes_reset` | `enclosure.eyes.reset` | At wake-up. |
| `eyes_blink` | `enclosure.eyes.blink` | When `ovos.listener.awoken` arrives. |

## Face on the screen

At sleep, the skill asks the GUI for the sleeping face, with no time limit.
At wake-up, it asks for the awake face and holds the idle screen for 5 seconds.
The GUI page name is `SYSTEM_Face`.

---

[← Prev](voice-commands.md) · [Home](index.md)
