"""Restart must release the previous owner before installing or launching."""

import unittest
from unittest.mock import MagicMock, patch

from gi.repository import Gio, GLib

from nerd_dock.restart import stop_running


class TestRestart(unittest.TestCase):
    def bus(self, owners):
        values = iter(owners)
        bus = MagicMock()

        def call(*args):
            if args[3] == "NameHasOwner":
                return GLib.Variant("(b)", (next(values),))
            return None

        bus.call_sync.side_effect = call
        return bus

    def test_absent_app_is_not_started_just_to_stop_it(self):
        bus = self.bus([False])
        stop_running(bus)
        self.assertEqual(bus.call_sync.call_count, 1)
        self.assertEqual(bus.call_sync.call_args.args[3], "NameHasOwner")

    def test_waits_for_owner_release_after_graceful_quit(self):
        bus = self.bus([True, True, False])
        with patch("time.sleep") as sleep:
            stop_running(bus)
        calls = bus.call_sync.call_args_list
        self.assertEqual(calls[1].args[3], "Activate")
        self.assertEqual(calls[1].args[4].unpack(), ("quit", [], {}))
        self.assertEqual(calls[1].args[6], Gio.DBusCallFlags.NO_AUTO_START)
        sleep.assert_called_once()

    def test_unresponsive_owner_fails_instead_of_launching_another_copy(self):
        bus = self.bus([True, True])
        with (
            patch("time.monotonic", side_effect=[0, 6]),
            self.assertRaises(TimeoutError),
        ):
            stop_running(bus)

    def test_owner_disappearing_before_quit_is_success(self):
        bus = self.bus([True, False])
        original = bus.call_sync.side_effect

        def call(*args):
            if args[3] == "Activate":
                raise GLib.Error("owner already gone")
            return original(*args)

        bus.call_sync.side_effect = call
        stop_running(bus)

    def test_quit_failure_while_owner_still_exists_is_not_hidden(self):
        bus = self.bus([True, True])
        original = bus.call_sync.side_effect

        def call(*args):
            if args[3] == "Activate":
                raise GLib.Error("cannot quit")
            return original(*args)

        bus.call_sync.side_effect = call
        with self.assertRaises(GLib.Error):
            stop_running(bus)
