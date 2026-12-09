"""Run the actual Quit button without touching real mic, shortcuts or app state."""

import tempfile
import unittest
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gdk, Gio, GLib, Gtk

from nerd_dock.app import NerdDockApp
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.window import WIDE


class TestCleanupNotices(unittest.TestCase):
    def test_background_cleanup_failure_notifies_once_and_can_repeat_next_passage(self):
        app = MagicMock()
        app._shutting_down = False
        app._cleanup_error = None
        app._cleanup = SimpleNamespace(
            enabled=True,
            processing=False,
            error=None,
            result="",
            diff=(),
            status="",
            transcript=SimpleNamespace(text=""),
        )
        NerdDockApp._refresh(app)
        app._notify.assert_not_called()
        app._cleanup.error = "Cleanup skipped: final words were not confirmed."
        NerdDockApp._refresh(app)
        NerdDockApp._refresh(app)
        app._notify.assert_called_once_with(app._cleanup.error, identifier="cleanup")
        app._cleanup.error = None
        NerdDockApp._refresh(app)
        app._cleanup.error = "Original text kept. The cleaned text is in Output text."
        NerdDockApp._refresh(app)
        self.assertEqual(app._notify.call_count, 2)

    def test_a_settings_error_reaches_the_status_line_and_notifies_once(self):
        app = MagicMock()
        app._shutting_down = False
        app._cleanup_error = app._settings_error = None
        app._cleanup = SimpleNamespace(
            enabled=True,
            processing=False,
            error=None,
            result="",
            diff=(),
            status="Cleanup applied.",
            transcript=SimpleNamespace(text=""),
            settings_error="Could not save the model checkboxes.",
        )
        NerdDockApp._refresh(app)
        NerdDockApp._refresh(app)
        shown = app._window.show_cleanup.call_args.kwargs
        self.assertEqual(shown["warning"], app._cleanup.settings_error)
        app._notify.assert_called_once_with(
            app._cleanup.settings_error, identifier="settings"
        )

    def test_refresh_forwards_mode_and_what_was_said_to_window(self):
        from nerd_dock.voice_command import CLEANUP, FIX, PROMPT

        app = MagicMock()
        app._shutting_down = False
        app._cleanup_error = app._settings_error = None
        app._cleanup = SimpleNamespace(
            enabled=True,
            processing=True,
            error=None,
            result="",
            diff=(),
            status="Evaluating prompt…",
            mode=PROMPT,
            transcript=SimpleNamespace(text=""),
        )
        NerdDockApp._refresh(app)
        shown = app._window.show_cleanup.call_args.kwargs
        self.assertEqual((shown["mode"], shown["said"]), (PROMPT, ""))
        app._cleanup.mode, app._cleanup.said = FIX, "fix x"
        NerdDockApp._refresh(app)
        shown = app._window.show_cleanup.call_args.kwargs
        self.assertEqual((shown["mode"], shown["said"]), (FIX, "fix x"))
        app._cleanup.mode = CLEANUP
        NerdDockApp._refresh(app)
        self.assertEqual(app._window.show_cleanup.call_args.kwargs["mode"], CLEANUP)

    def test_refresh_forwards_the_recovery_texts(self):
        app = MagicMock()
        app._shutting_down = False
        app._cleanup_error = app._settings_error = None
        app._cleanup = SimpleNamespace(
            enabled=True,
            processing=False,
            error=None,
            result="",
            diff=(),
            status="",
            transcript=SimpleNamespace(text=""),
            old_text="old",
            unsent="new",
        )
        NerdDockApp._refresh(app)
        shown = app._window.show_cleanup.call_args.kwargs
        self.assertEqual((shown["old_text"], shown["unsent"]), ("old", "new"))

    def test_a_removal_cut_off_by_quit_is_still_notified(self):
        app = MagicMock()
        app._cleanup = SimpleNamespace(quit_warning="Your field may have changed.")
        NerdDockApp._warn_at_quit(app)
        app._send.assert_called_once()
        self.assertEqual(app._send.call_args.args[0], app._cleanup.quit_warning)
        app._cleanup.quit_warning = ""
        NerdDockApp._warn_at_quit(app)
        app._send.assert_called_once()

    def test_a_correction_is_written_to_the_clipboard(self):
        app = MagicMock()
        NerdDockApp._copy_correction(app, "  fixed \n")
        app._window.get_clipboard.return_value.set.assert_called_once_with("  fixed \n")
        app._window = None  # after Quit
        NerdDockApp._copy_correction(app, "late")


def find_quit(widget):
    if isinstance(widget, Gtk.Button) and widget.get_label() == "Quit":
        return widget
    child = widget.get_first_child()
    while child is not None:
        button = find_quit(child)
        if button is not None:
            return button
        child = child.get_next_sibling()
    return None


class TestAppLifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not Gtk.init_check() or Gdk.Display.get_default() is None:
            raise unittest.SkipTest("desktop display unavailable")

    def run_quit_button(self, dictation, talk_mode, cleanup=None, use_x=False):
        app = NerdDockApp(dictation, talk_mode, cleanup)
        app_id = "io.github.drusifer.NerdDock.Test" + uuid.uuid4().hex
        app.set_application_id(app_id)
        result = {"clicked": False, "timed_out": False}

        def click():
            window = app.get_active_window()
            if window is None:
                return True
            button = find_quit(window)
            self.assertIsNotNone(button)
            self.assertEqual(button.get_action_name(), "app.quit")
            result["window"] = window
            result["clicked"] = True
            if use_x:
                window.close()
            else:
                button.emit("clicked")
                button.emit("clicked")  # a second click must not repeat teardown
            return False

        def timeout():
            result["timed_out"] = True
            app.quit()
            return False

        click_source = GLib.timeout_add(20, click)
        timeout_source = GLib.timeout_add_seconds(3, timeout)
        try:
            self.assertEqual(app.run(["nerd-dock-lifecycle-test"]), 0)
        finally:
            for identifier in (click_source, timeout_source):
                source = GLib.MainContext.default().find_source_by_id(identifier)
                if source is not None:
                    source.destroy()
        self.assertTrue(result["clicked"])
        self.assertFalse(result["timed_out"])
        self.assertEqual(app.get_windows(), [])
        self.assertIsNone(result["window"].get_application())
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        owner = bus.call_sync(
            "org.freedesktop.DBus",
            "/org/freedesktop/DBus",
            "org.freedesktop.DBus",
            "NameHasOwner",
            GLib.Variant("(s)", (app_id,)),
            GLib.VariantType.new("(b)"),
            Gio.DBusCallFlags.NONE,
            1000,
            None,
        )
        self.assertFalse(owner.unpack()[0])
        return app

    def test_quit_button_releases_window_bus_and_poll_callbacks(self):
        dictation = MagicMock(mic_on=False, last_error=None)
        talk_mode = MagicMock(hold=False)
        self.run_quit_button(dictation, talk_mode)
        dictation.shutdown.assert_called_once()
        talk_mode.shutdown.assert_called_once()
        calls_at_quit = dictation.sync.call_count
        loop = GLib.MainLoop()
        GLib.timeout_add(550, lambda: (loop.quit(), False)[1])
        loop.run()
        self.assertEqual(dictation.sync.call_count, calls_at_quit)

    def test_window_is_already_wide_when_it_opens_with_compare_on(self):
        cleanup = MagicMock(models=(), enabled=False, comparison=MagicMock())
        cleanup.comparison.enabled = True
        cleanup.comparison.results = ()
        app = NerdDockApp(
            MagicMock(mic_on=False, last_error=None), MagicMock(hold=False), cleanup
        )
        app.set_application_id("io.github.drusifer.NerdDock.Test" + uuid.uuid4().hex)
        sizes = []

        def before_first_poll(_app):
            sizes.append(app.get_active_window().get_default_size())
            app.quit()

        app.connect_after("activate", before_first_poll)
        self.assertEqual(app.run(["nerd-dock-width-test"]), 0)
        self.assertEqual(tuple(sizes[0]), WIDE)

    def test_startup_gives_cleanup_the_clipboard(self):
        cleanup = MagicMock(
            models=(), enabled=False, comparison=None, error=None, status=""
        )
        cleanup.processing, cleanup.result, cleanup.diff = False, "", ()
        cleanup.settings_error, cleanup.said, cleanup.mode = None, "", "cleanup"
        cleanup.transcript.text = ""
        app = self.run_quit_button(
            MagicMock(mic_on=False, last_error=None), MagicMock(hold=False), cleanup
        )
        self.assertEqual(cleanup.on_correction, app._copy_correction)

    def test_title_bar_close_quits_like_the_quit_button(self):
        dictation = MagicMock(mic_on=False, last_error=None)
        talk_mode = MagicMock(hold=False)
        self.run_quit_button(dictation, talk_mode, use_x=True)
        dictation.shutdown.assert_called_once()
        talk_mode.shutdown.assert_called_once()

    def test_shortcut_shutdown_failure_still_releases_dictation(self):
        dictation = MagicMock(mic_on=False, last_error=None)
        talk_mode = MagicMock(hold=False)
        talk_mode.shutdown.side_effect = RuntimeError("simulated portal failure")
        self.run_quit_button(dictation, talk_mode)
        dictation.shutdown.assert_called_once()
        talk_mode.shutdown.assert_called_once()

    def test_dictation_shutdown_failure_still_closes_window_and_shortcut(self):
        with tempfile.TemporaryDirectory() as directory:
            jobs = []
            entry = MagicMock()
            entry.begin_passage.return_value = SimpleNamespace(sensitive=False)
            cleaner = MagicMock(available=True)
            cleaner.clean.return_value = "Cleaned."
            cleanup = CleanupMode(
                cleaner, entry, Path(directory) / "cleanup-mode", submit=jobs.append
            )
            cleanup.set_enabled(True)
            session = cleanup.begin()
            session.receive("raw words ")
            cleanup.finish(session)
            self.assertTrue(cleanup.processing)
            dictation = MagicMock(mic_on=False, last_error=None)

            def shutdown():
                cleanup.shutdown()
                raise RuntimeError("simulated input-method close failure")

            dictation.shutdown.side_effect = shutdown
            talk_mode = MagicMock(hold=False)
            self.run_quit_button(dictation, talk_mode, cleanup)
            self.assertFalse(cleanup.processing)
            jobs[0]()  # a model completion arriving after the window disappeared
            cleanup.sync()
            entry.replace_passage.assert_not_called()
            dictation.shutdown.assert_called_once()
            talk_mode.shutdown.assert_called_once()
