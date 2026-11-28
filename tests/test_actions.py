"""The toggle action and notifications (needs gi; no display)."""

import unittest
from unittest.mock import MagicMock

from gi.repository import Gio

from nerd_dock.actions import DictationActions
from nerd_dock.app import notice


class TestActions(unittest.TestCase):
    def setUp(self) -> None:
        self.dictation = MagicMock(mic_on=False, last_error=None)
        self.group = Gio.SimpleActionGroup()
        self.changes: list = []
        self.actions = DictationActions(
            self.dictation, self.group, lambda *c: self.changes.append(c)
        )

    def test_toggle_is_the_only_action(self) -> None:
        self.assertEqual(self.group.list_actions(), ["toggle"])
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
        self.assertEqual(self.changes, [(False, True, None)])


class TestNotice(unittest.TestCase):
    def test_messages(self) -> None:
        self.assertIsNone(notice(None, False, None))  # at start-up
        self.assertIsNone(notice(True, True, "retrying"))
        self.assertEqual(notice(False, True, None), "Mic on")
        self.assertEqual(notice(True, False, None), "Mic off")
        self.assertEqual(notice(True, False, "key rejected"), "key rejected")


if __name__ == "__main__":
    unittest.main()
