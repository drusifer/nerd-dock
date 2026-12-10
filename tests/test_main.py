"""The wiring that unit tests of the parts cannot see. Nothing real is started."""

import tempfile
import unittest
from unittest.mock import MagicMock, patch

from sayso import main
from sayso.ibus_engine import IBusTextEntry, SaySoEngine


class TestWiring(unittest.TestCase):
    def test_fix_reads_the_memory_the_input_method_feeds(self):
        entry = IBusTextEntry(MagicMock())
        self.addCleanup(
            setattr,
            SaySoEngine,
            "on_shortcut_key_up",
            SaySoEngine.on_shortcut_key_up,
        )
        with (
            tempfile.TemporaryDirectory() as config,
            patch("gi.repository.GLib.get_user_config_dir", return_value=config),
            patch("sayso.ibus_engine.IBusTextEntry", return_value=entry),
            patch("sayso.sounds.Sounds"),
            patch("sayso.portal_shortcut.PortalShortcut"),
            patch("sayso.talk_mode.TalkMode"),
            patch("sayso.app.SaySoApp") as app,
        ):
            app.return_value.run.return_value = 0
            self.assertEqual(main._run_app(), 0)
        cleanup = app.call_args.args[2]
        self.assertIs(cleanup.memory, entry.memory)
        self.assertIs(SaySoEngine.memory, entry.memory)


class TestCommand(unittest.TestCase):
    def test_the_old_settings_are_copied_before_anything_reads_them(self):
        order = MagicMock()
        with (
            patch("sys.argv", ["sayso"]),
            patch("sayso.former_name.copy_config", order.copy),
            patch("sayso.main._run_app", order.app),
        ):
            order.app.return_value = 0
            main.main()
        self.assertEqual([name for name, *_ in order.mock_calls], ["copy", "app"])

    def test_setup_installs_the_desktop_parts_and_starts_nothing(self):
        with (
            patch("sys.argv", ["sayso", "setup"]),
            patch("sayso.desktop_setup.run", return_value=0) as setup,
            patch("sayso.main._run_app") as app,
        ):
            self.assertEqual(main.main(), 0)
        setup.assert_called_once_with()
        app.assert_not_called()

    def test_without_arguments_the_app_runs(self):
        with (
            patch("sys.argv", ["sayso"]),
            patch("sayso.desktop_setup.run") as setup,
            patch("sayso.main._run_app", return_value=0) as app,
        ):
            self.assertEqual(main.main(), 0)
        app.assert_called_once_with()
        setup.assert_not_called()
