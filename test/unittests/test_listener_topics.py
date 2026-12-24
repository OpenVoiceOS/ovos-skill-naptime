"""Regression tests for the listener-lifecycle bus topics.

Covers both directions of the ovos_spec_tools.SpecMessage migration: the
sleep intent must put the canonical ``ovos.listener.sleep`` topic on the
wire, and the wake-up handler must fire exactly once whether the awoken
signal arrives spelled as the legacy ``mycroft.awoken`` or the spec
``ovos.listener.awoken`` (the bus-client namespace bridge dedupes a handler
registered on one spelling against a twin on the wire in the other).
"""
import unittest
from unittest.mock import patch

from ovos_bus_client.message import Message
from ovos_spec_tools import SpecMessage
from ovos_utils.messagebus import FakeBus

from ovos_skill_naptime import NapTimeSkill

SKILL_ID = "ovos-skill-naptime.openvoiceos"


class TestListenerLifecycleTopics(unittest.TestCase):
    def _make_skill(self):
        bus = FakeBus()
        skill = NapTimeSkill()
        skill._startup(bus, SKILL_ID)
        return skill, bus

    def test_sleep_emits_spec_listener_sleep_topic(self):
        skill, bus = self._make_skill()
        seen = []
        bus.on("message", lambda m: seen.append(Message.deserialize(m).msg_type))
        skill.handle_go_to_sleep(Message("naptime.intent"))
        self.assertIn(SpecMessage.LISTENER_SLEEP, seen)

    def test_awoken_fires_once_on_spec_topic(self):
        skill, bus = self._make_skill()
        skill.started_by_skill = True
        with patch.object(skill, "awaken", wraps=skill.awaken) as awaken_mock:
            bus.emit(Message(SpecMessage.LISTENER_AWOKEN))
            self.assertEqual(awaken_mock.call_count, 1)

    def test_awoken_fires_once_on_legacy_topic(self):
        skill, bus = self._make_skill()
        skill.started_by_skill = True
        with patch.object(skill, "awaken", wraps=skill.awaken) as awaken_mock:
            bus.emit(Message("mycroft.awoken"))
            self.assertEqual(awaken_mock.call_count, 1)

    def _sleep_then_wake(self, listener_answers):
        """The topics and the dialogs of a typed "wake up", with the volume muted."""
        skill, bus = self._make_skill()
        skill.settings["mute"] = True
        topics = []
        bus.on("message", lambda m: topics.append(Message.deserialize(m).msg_type))
        if listener_answers:
            bus.on("recognizer_loop:wake_up",
                   lambda m: bus.emit(m.forward(SpecMessage.LISTENER_AWOKEN)))
        self.faces = []
        with patch.object(skill, "speak_dialog") as speak, \
                patch.object(type(skill.gui), "show_face", lambda gui, **kw: self.faces.append(kw)), \
                patch.dict(skill.config_core, {"confirm_listening": True}):
            skill.handle_go_to_sleep(Message("naptime.intent"))
            speak.reset_mock()
            topics.clear()
            skill.handle_wakeup(Message("wake_up.intent"))
        return skill, topics, [call.args[0] for call in speak.call_args_list]

    def test_wake_up_restores_the_device_when_the_listener_is_already_awake(self):
        """A listener that restarted while asleep is awake and sends no awoken signal."""
        skill, topics, dialogs = self._sleep_then_wake(listener_answers=False)
        self.assertFalse(skill.sleeping)
        self.assertFalse(skill.disabled_confirm_listening)
        self.assertIn("recognizer_loop:wake_up", topics)
        self.assertIn("mycroft.volume.unmute", topics)
        self.assertIn("configuration.patch", topics)
        self.assertEqual(dialogs, ["i_am_awake"])
        self.assertEqual(self.faces[-1], {"awake": True, "override_idle": 5})
        self.assertIn("enclosure.eyes.reset", topics)
        self.assertIn("enclosure.eyes.level", topics)

    def test_wake_up_is_announced_once_when_the_listener_answers(self):
        skill, topics, dialogs = self._sleep_then_wake(listener_answers=True)
        self.assertFalse(skill.sleeping)
        self.assertEqual(topics.count("configuration.patch"), 1)
        self.assertEqual(dialogs, ["i_am_awake"])


if __name__ == "__main__":
    unittest.main()
