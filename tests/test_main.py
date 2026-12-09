"""The wiring that unit tests of the parts cannot see. Nothing real is started."""

import tempfile
import unittest
from unittest.mock import MagicMock, patch

from nerd_dock import main
from nerd_dock.ibus_engine import IBusTextEntry, NerdDockEngine


class TestWiring(unittest.TestCase):
    def test_fix_reads_the_memory_the_input_method_feeds(self):
        entry = IBusTextEntry(MagicMock())
        self.addCleanup(
            setattr,
            NerdDockEngine,
            "on_shortcut_key_up",
            NerdDockEngine.on_shortcut_key_up,
        )
        with (
            tempfile.TemporaryDirectory() as config,
            patch("gi.repository.GLib.get_user_config_dir", return_value=config),
            patch("nerd_dock.main.load_api_key", return_value="fake"),
            patch("nerd_dock.ibus_engine.IBusTextEntry", return_value=entry),
            patch("nerd_dock.sounds.Sounds"),
            patch("nerd_dock.portal_shortcut.PortalShortcut"),
            patch("nerd_dock.talk_mode.TalkMode"),
            patch("nerd_dock.app.NerdDockApp") as app,
        ):
            app.return_value.run.return_value = 0
            self.assertEqual(main._run_app(), 0)
        cleanup = app.call_args.args[2]
        self.assertIs(cleanup.memory, entry.memory)
        self.assertIs(NerdDockEngine.memory, entry.memory)
