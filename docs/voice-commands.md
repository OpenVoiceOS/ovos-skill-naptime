# Voice commands

<!-- agent-hint
covers: intents, sleep and wake-up steps, dialogs, wake word name, languages, limits
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you how to put the listener to sleep and how to wake it.
It also lists the intents, the languages and the limits.

## Intents

| Intent file | Handler | Needs context |
| :--- | :--- | :--- |
| `naptime.intent` | `handle_go_to_sleep` | none |
| `wake_up.intent` | `handle_wakeup` | `sleeping_state` |

The sentences of each intent are in `locale/<lang>/`.
For English, read [naptime.intent](../locale/en-US/naptime.intent) and
[wake_up.intent](../locale/en-US/wake_up.intent).

## Put the listener to sleep

Say "go to sleep". The skill then does these steps:

1. It speaks a sleep sentence and waits for the end of the speech.
2. It sends `ovos.listener.sleep`.
3. When `mute` is `true`, it mutes the audio output.
4. When `confirm_listening` is `true`, it sets it to `false`.
5. It sets the `sleeping_state` context.

Some words stop a match of `naptime.intent`.
In en-US these words are `timer`, `alarm` and `play`.
So "set a sleep timer" does not put the listener to sleep.
Each language has its own list in `naptime.blacklist`.

## Wake the listener by voice

A sleeping listener does not transcribe speech.
With [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener), wake it like this:

1. Say the wake word, for example "Hey Mycroft".
2. In the next 10 seconds, say "wake up".
3. The listener wakes and sends `ovos.listener.awoken`.
4. The skill undoes the mute and its change of `confirm_listening`.
5. The skill says "I'm awake", when the sleep intent started the sleep.

The listener detects "wake up" with a wake-up hotword, not with the files of this skill.

A wake-up hotword is an entry of `hotwords` with `"wakeup": true`.
`listener.stand_up_word` enables the entry with that name when the entry has no `active` value.
The default of `listener.stand_up_word` is `wake_up`.
The default `mycroft.conf` defines `wake_up` for the English phrase "wake up".
For a phrase in another language, change that entry and keep `"wakeup": true`.
The [wake word page](https://openvoiceos.github.io/beta-technical-manual/wake-word-plugins/) of the manual describes wake-up words.

## Wake the listener with text

`wake_up.intent` serves text input, for example from a command line client.
Speech does not reach it while the listener sleeps, because a sleeping listener does not transcribe.
When it matches, the skill does these steps, and it does not wait for an answer from the listener:

1. It undoes the mute and its change of `confirm_listening`, and removes the `sleeping_state` context.
2. It shows the awake face and resets the Mark 1 eyes.
3. It sends `recognizer_loop:wake_up` to the listener.
4. It says "I'm awake".

The intent matches only while the `sleeping_state` context is live.
`ovos-workshop` gives this context a life of `context.timeout` minutes, and the default is 2.
After that time, wake the listener by voice.

## Dialogs

| Dialog file | When the skill speaks it |
| :--- | :--- |
| `going_to_sleep.dialog` | Before sleep, when the skill has a wake word name. |
| `going_to_sleep_short.dialog` | Before sleep, when the skill has no wake word name. |
| `i_am_awake.dialog` | After wake-up, when a skill intent started the sleep or the wake-up. |

## Wake word name

The skill speaks the value of `listener.wake_word` when `hotwords` has a key with that name.
Set `listener.wake_word` to a key of `hotwords`.
With another value, the sleep command can stop with an error, and the listener stays awake.
Read [issue 177](https://github.com/OpenVoiceOS/ovos-skill-naptime/issues/177).

## Languages

| Language | Sleep sentence | Text for the wake intent |
| :--- | :--- | :--- |
| pt-PT | "vai dormir" | "acorda" |
| pt-BR | "vamos dormir" | "acorde" |
| es-CO | "ve a dormir" | "despierta" |
| fr-FR | "va dormir" | "debout" |
| it-IT | "vai a dormire" | "svegliati" |
| de-DE | "geh schlafen" | "wach auf" |
| nl-NL | "ga slapen" | "word wakker" |
| da-DK | "gå i seng" | "vågn op" |
| kab | "akud n ṭṭes" | "ekker" |
| hi-IN | Not supported | Not supported |
| bn-IN | Not supported | Not supported |
| mwr | Not supported | Not supported |

This command prints all the languages of the skill:

```bash
ls locale
```

## Limits

- During sleep, the wake word can still start the listening signals of the device.
  One signal is the listen sound. On a Mark 1, another signal is the listening mouth.
  Read [issue 17](https://github.com/OpenVoiceOS/ovos-skill-naptime/issues/17).

---

[Home](index.md) · [Next →](bus-messages.md)
