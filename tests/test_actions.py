"""The toggle action and notifications (needs gi; no display)."""

import unittest
from unittest.mock import MagicMock

from gi.repository import Gio, GLib

from nerd_dock.actions import DictationActions
from nerd_dock.app import notice


class TestActions(unittest.TestCase):
    def setUp(self) -> None:
        self.dictation = MagicMock(mic_on=False, last_error=None, connected=False)
        self.mode = MagicMock(hold=False)
        self.group = Gio.SimpleActionGroup()
        self.changes: list = []
        self.actions = DictationActions(
            self.dictation, self.mode, self.group, lambda *c: self.changes.append(c)
        )

    def test_hold_mode_switches_toggle_off(self) -> None:
        self.assertEqual(sorted(self.group.list_actions()), ["hold-to-talk", "toggle"])
        self.group.change_action_state("hold-to-talk", GLib.Variant("b", True))
        self.mode.set_hold.assert_called_once_with(True)
        self.mode.hold = True
        self.actions.show_mode()
        self.assertTrue(self.group.get_action_state("hold-to-talk").get_boolean())
        self.assertFalse(self.group.get_action_enabled("toggle"))
        self.dictation.mic_on = True  # a missed release can be undone
        self.actions.refresh()
        self.group.activate_action("toggle", None)
        self.dictation.stop.assert_called_once()
        self.dictation.toggle.assert_not_called()

    def test_toggle_reaches_dictation(self) -> None:
        self.group.activate_action("toggle", None)
        self.dictation.toggle.assert_called_once()

    def test_poll_syncs_and_reports_only_changes(self) -> None:
        self.changes.clear()
        self.dictation.sync.reset_mock()
        self.assertTrue(self.actions.refresh())
        self.dictation.sync.assert_called_once()
        self.assertEqual(self.changes, [])
        self.dictation.mic_on = True
        self.actions.refresh()
        self.assertEqual(self.changes, [(False, True, None, False)])
        self.dictation.connected = True
        self.actions.refresh()
        self.assertEqual(self.changes[-1], (True, True, None, True))


class TestNotice(unittest.TestCase):
    def test_messages(self) -> None:
        self.assertIsNone(notice(None, False, None))  # at start-up
        self.assertEqual(notice(True, True, "no server"), "no server")
        self.assertIsNone(notice(True, True, "retrying", had_error=True))
        self.assertIsNone(notice(True, False, "no server", had_error=True))
        self.assertEqual(notice(False, True, None), "Mic on")
        self.assertEqual(notice(True, False, None), "Mic off")
        self.assertEqual(notice(True, False, "key rejected"), "key rejected")
        self.assertIsNone(notice(False, True, None, hold=True))
        self.assertEqual(notice(True, False, "lost", hold=True), "lost")


if __name__ == "__main__":
    unittest.main()
