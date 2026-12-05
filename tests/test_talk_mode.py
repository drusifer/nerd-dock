"""Toggle or hold: who owns Super+Z, and what the portal reports (needs gi)."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from gi.repository import GLib

from nerd_dock.portal_shortcut import PortalShortcut
from nerd_dock.talk_mode import TalkMode


class TestTalkMode(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "sub" / "talk-mode"
        self.autostart = Path(folder.name) / "autostart" / "nerd-dock.desktop"
        self.calls = MagicMock()
        self.errors: list[str] = []
        self.mode = self._mode()

    def _mode(self) -> TalkMode:
        mode = TalkMode(
            self.calls.dictation,
            self.calls.portal,
            self.calls.toggle_key,
            self.path,
            self.autostart,
        )
        mode.on_error = self.errors.append
        return mode

    def test_hold_takes_the_key_before_binding_and_is_saved(self) -> None:
        self.assertFalse(self.mode.hold)
        self.mode.set_hold(True)
        self.assertEqual(
            [c[0] for c in self.calls.mock_calls],
            ["dictation.stop", "toggle_key", "portal.bind"],
        )
        self.calls.toggle_key.assert_called_once_with(False)
        self.assertTrue(self._mode().hold)

    def test_start_at_login_follows_the_chosen_mode(self) -> None:
        self.mode.set_hold(True)
        self.assertIn("StartServiceByName", self.autostart.read_text())
        self.calls.portal.bind.call_args.args[2]("declined.")  # only a fallback
        self.assertTrue(self.autostart.exists())
        again = self._mode()
        again.start()
        again.set_hold(False)
        self.assertFalse(self.autostart.exists())

    def test_toggle_releases_the_portal_before_taking_the_key_back(self) -> None:
        self.mode.set_hold(True)
        self.calls.reset_mock()
        self.mode.set_hold(False)
        self.assertEqual(
            [c[0] for c in self.calls.mock_calls],
            ["dictation.stop", "portal.close", "toggle_key"],
        )
        self.calls.toggle_key.assert_called_once_with(True)

    def test_shutdown_in_hold_mode_gives_the_key_back(self) -> None:
        self.mode.set_hold(True)
        self.calls.reset_mock()
        self.mode.shutdown()
        self.calls.toggle_key.assert_called_once_with(True)
        self.assertTrue(self._mode().hold)

    def test_a_refused_shortcut_returns_to_toggle(self) -> None:
        self.mode.set_hold(True)
        self.calls.portal.bind.call_args.args[2]("declined.")
        self.assertFalse(self.mode.hold)
        self.calls.toggle_key.assert_called_with(True)
        self.assertEqual(self.errors, ["Hold to talk is not available. declined."])
        self.assertTrue(self._mode().hold)  # the saved choice is kept

    def test_no_gsettings_returns_to_toggle(self) -> None:
        self.calls.toggle_key.side_effect = FileNotFoundError
        self.mode.set_hold(True)
        self.assertFalse(self.mode.hold)
        self.calls.portal.bind.assert_not_called()
        self.assertTrue(self.autostart.exists())  # the choice is still hold


class TestPortalShortcut(unittest.TestCase):
    def setUp(self) -> None:
        self.bus = MagicMock()
        self.bus.get_unique_name.return_value = ":1.5"
        self.events = MagicMock()
        self.portal = PortalShortcut(lambda: self.bus)
        self.portal.bind(self.events.press, self.events.release, self.events.failed)
        self.portal._create_session(self.portal._attempt)

    def _signal(self, member: str, *values) -> None:
        """Delivers a signal to the newest subscriber for that member."""
        for call in reversed(self.bus.signal_subscribe.call_args_list):
            if call.args[2] == member:
                params = MagicMock()
                params.unpack.return_value = values
                call.args[6](None, None, None, None, member, params)
                return
        self.fail(f"nobody listens for {member}")

    def _bind(self) -> None:
        self._signal("Response", 0, {"session_handle": "/session/1"})
        self._signal("Response", 0, {"shortcuts": [("hold", {})]})

    def test_key_repeat_is_one_press_and_one_release(self) -> None:
        self._bind()
        for member in ("Activated", "Activated", "Activated", "Deactivated"):
            self._signal(member, "/session/1", "hold", 0, {})
        self.events.press.assert_called_once()
        self.events.release.assert_called_once()
        self.events.failed.assert_not_called()

    def test_a_key_up_releases_when_super_was_let_go_first(self) -> None:
        # The portal sends no Deactivated then; the input method sees the key.
        self._bind()
        self.portal.key_up()  # nothing held: Super or z used for something else
        self.events.release.assert_not_called()
        self._signal("Activated", "/session/1", "hold", 0, {})
        self.portal.key_up()
        self.portal.key_up()
        self._signal("Deactivated", "/session/1", "hold", 0, {})
        self.events.release.assert_called_once()
        self._signal("Activated", "/session/1", "hold", 0, {})
        self.assertEqual(self.events.press.call_count, 2)

    def test_declined_binding_fails(self) -> None:
        self._signal("Response", 1, {})
        self.events.failed.assert_called_once()

    def test_a_session_closed_while_held_releases(self) -> None:
        self._bind()
        self._signal("Activated", "/session/1", "hold", 0, {})
        self._signal("Closed", {})
        self.events.release.assert_called_once()
        self.events.failed.assert_called_once()

    def test_answers_after_close_are_ignored(self) -> None:
        self.portal.close()
        self._signal("Response", 1, {})
        self.events.failed.assert_not_called()
        self.assertFalse(self.portal._create_session(0))

    def test_unreachable_portal_fails(self) -> None:
        def connect():
            raise GLib.Error("no portal")

        failed = MagicMock()
        portal = PortalShortcut(connect)
        portal.bind(MagicMock(), MagicMock(), failed)
        portal._create_session(portal._attempt)
        failed.assert_called_once()


if __name__ == "__main__":
    unittest.main()
