"""Widget behavior on a real GTK display; displayless runs skip this layer."""

import os
import subprocess
import sys
import unittest
from unittest.mock import MagicMock, patch

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk

from nerd_dock.app import NerdDockApp
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.compare_pane import CHOSEN, PICKED, WAITING, ComparePane
from nerd_dock.comparison import Result
from nerd_dock.diff_view import CHOOSE_CLICK
from nerd_dock.voice_command import CLEANUP, FIX, PROMPT
from nerd_dock.window import NerdDockWindow


def find_action(widget, name):
    if isinstance(widget, Gtk.Actionable) and widget.get_action_name() == name:
        return widget
    child = widget.get_first_child()
    while child is not None:
        found = find_action(child, name)
        if found is not None:
            return found
        child = child.get_next_sibling()
    return None


class TestCleanupWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not Gtk.init_check() or Gdk.Display.get_default() is None:
            raise unittest.SkipTest("desktop display unavailable")

    def test_settings_and_quit_fit_default_window_without_scrolling(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.LayoutTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            window.show_state(False, None)
            window.show_mode(False)
            window.present()
            loop = GLib.MainLoop()
            GLib.timeout_add(120, lambda: (loop.quit(), False)[1])
            loop.run()
            self.assertLessEqual(window.get_height(), 840)
            for name in ("app.hold-to-talk", "app.cleanup", "app.quit"):
                control = find_action(window, name)
                self.assertIsNotNone(control)
                success, bounds = control.compute_bounds(window)
                self.assertTrue(success)
                self.assertGreater(bounds.get_height(), 0)
                self.assertGreaterEqual(bounds.get_y(), 0)
                self.assertLessEqual(
                    bounds.get_y() + bounds.get_height(), window.get_height() - 8
                )
        finally:
            window.destroy()

    def test_hold_mode_offers_only_a_relevant_mic_action(self):
        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.HoldWindowTest"
        )
        app.register(None)
        window = NerdDockWindow(app)
        try:
            window.show_state(False, None)
            window.show_mode(True)
            self.assertFalse(window._toggle.get_visible())
            window.show_state(True, None)
            self.assertTrue(window._toggle.get_visible())
            self.assertEqual(window._toggle.get_label(), "Stop")
            window.show_mode(False)
            window.show_state(False, None)
            self.assertTrue(window._toggle.get_visible())
            self.assertEqual(window._toggle.get_label(), "Start")
        finally:
            window.destroy()

    def test_mic_without_a_server_never_reads_mic_on(self):
        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.OfflineWindowTest"
        )
        app.register(None)
        window = NerdDockWindow(app)
        try:
            window.show_state(True, None, connected=False)
            self.assertEqual(window._title.get_label(), "Connecting…")
            window.show_state(True, "No connection", connected=False)
            self.assertEqual(window._title.get_label(), "Not connected")
            self.assertTrue(window._banner.get_revealed())
            window.show_state(False, "No connection", connected=False)
            self.assertTrue(window._banner.get_revealed())
            window.show_state(True, None, connected=True)
            self.assertEqual(window._title.get_label(), "Mic on")
            self.assertFalse(window._banner.get_revealed())
        finally:
            window.destroy()

    def test_transcript_box_is_read_only_and_keeps_a_selection(self):
        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.TranscriptWindowTest"
        )
        app.register(None)
        window = NerdDockWindow(app)
        try:
            view = window._transcript.view
            buffer = view.get_buffer()
            self.assertFalse(view.get_editable())
            button = window._transcript.copy_button
            self.assertFalse(button.get_visible())
            window.show_transcript("hello ")
            self.assertTrue(button.get_visible())
            self.assertEqual(button.get_icon_name(), "edit-copy-symbolic")
            buffer.select_range(buffer.get_start_iter(), buffer.get_end_iter())
            window.show_transcript("hello world ")
            self.assertTrue(buffer.get_has_selection())
            self.assertEqual(
                buffer.get_text(*buffer.get_bounds(), False), "hello world "
            )
            window.show_transcript("")
            self.assertEqual(buffer.get_char_count(), 0)
        finally:
            window.destroy()

    def test_clicking_a_preview_chooses_its_text_but_selecting_does_not(self):
        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.ChooseWindowTest"
        )
        app.register(None)
        window = NerdDockWindow(app)
        chosen = []
        window.on_choose = lambda name, text: chosen.append((name, text))
        try:
            diff = (("-", "h"), ("+", "H"), (" ", "ello."))
            results = (Result("Claude", "1.0s", diff), Result("Codex", "Working…"))
            window.show_comparison(results, True)
            cell = window._pane._cells["Claude"]
            view = cell.get_last_child().get_child()
            click = next(
                controller
                for controller in view.observe_controllers()
                if isinstance(controller, Gtk.GestureClick)
                and controller.get_name() == CHOOSE_CLICK
            )
            click.emit("released", 1, 5.0, 5.0)
            self.assertEqual(chosen, [("Claude", "Hello.")])
            window.show_chosen("Claude")
            self.assertTrue(cell.has_css_class(CHOSEN))
            self.assertFalse(window._pane._cells["Codex"].has_css_class(CHOSEN))
            buffer = view.get_buffer()
            buffer.select_range(buffer.get_start_iter(), buffer.get_end_iter())
            click.emit("released", 1, 5.0, 5.0)
            self.assertEqual(len(chosen), 1)
        finally:
            window.destroy()

    def test_cleanup_status_and_explicit_recovery(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.WindowTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            window.show_cleanup(True, True, None, "", ())
            self.assertIn("Cleaning", window._cleanup_status.get_label())
            self.assertFalse(window._diff_scroll.get_visible())
            window.show_cleanup(
                True,
                False,
                "Original text kept.",
                "Hello.",
                (("-", "h"), ("+", "H"), (" ", "ello")),
            )
            self.assertTrue(window._diff_scroll.get_visible())
            buffer = window._diff_text.get_buffer()
            self.assertEqual(buffer.get_text(*buffer.get_bounds(), False), "hHello")
            self.assertTrue(window._copy.get_sensitive())
            clipboard = MagicMock()
            with patch.object(window, "get_clipboard", return_value=clipboard):
                clipboard.set.assert_not_called()
                window._copy.emit("clicked")
                clipboard.set.assert_called_once_with("Hello.")
            window.show_cleanup(False, False, None, "", ())
            self.assertFalse(window._diff_scroll.get_visible())
            self.assertFalse(window._copy.get_visible())
            window.show_cleanup(True, False, None, "", (), status="No edits needed.")
            self.assertEqual(window._cleanup_status.get_label(), "No edits needed.")
            window.show_cleanup(
                True, False, None, "", (), status="Applied.", warning="Not saved."
            )
            self.assertEqual(window._cleanup_status.get_label(), "Not saved.\nApplied.")
            window.show_cleanup(True, False, "Not saved.", "", (), warning="Not saved.")
            self.assertEqual(window._cleanup_status.get_label(), "Not saved.")
        finally:
            window.destroy()

    def test_prompt_mode_status_copy_answer_button_and_subtitle(self):
        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.PromptWindowTest"
        )
        app.register(None)
        window = NerdDockWindow(app)
        try:
            self.assertEqual(
                window._cleanup_row.get_subtitle(),
                "Correct grammar after stopping, or start with 'prompt' or 'fix'.",
            )
            window.show_cleanup(
                True,
                True,
                None,
                "",
                (),
                status="Evaluating prompt…",
                mode=PROMPT,
            )
            self.assertEqual(window._cleanup_status.get_label(), "Evaluating prompt…")
            window.show_cleanup(
                True,
                False,
                "Original text kept. The answer is in Output text.",
                "42",
                (),
                mode=PROMPT,
            )
            self.assertTrue(window._copy.get_visible())
            self.assertEqual(window._copy.get_label(), "Copy answer")
            self.assertFalse(window._diff_scroll.get_visible())
            clipboard = MagicMock()
            with patch.object(window, "get_clipboard", return_value=clipboard):
                window._copy.emit("clicked")
                clipboard.set.assert_called_once_with("42")
            window.show_cleanup(
                True,
                False,
                "Original text kept. The cleaned text is in Output text.",
                "Hello.",
                (),
                mode=CLEANUP,
            )
            self.assertEqual(window._copy.get_label(), "Copy cleaned text")
            self.assertFalse(window._copy_said.get_visible())
        finally:
            window.destroy()

    def test_fix_offers_copy_correction_and_copy_what_i_said(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.FixTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            window.show_cleanup(
                True,
                False,
                "Not replaced. Delete the old text, then paste.",
                " a session ",
                (("+", "a session"),),
                mode=FIX,
                said="Fix smeshion to session",
            )
            self.assertEqual(window._copy.get_label(), "Copy correction")
            self.assertTrue(window._diff_scroll.get_visible())
            self.assertTrue(window._copy_said.get_visible())
            self.assertEqual(window._copy_said.get_label(), "Copy what I said")
            clipboard = MagicMock()
            with patch.object(window, "get_clipboard", return_value=clipboard):
                window._copy.emit("clicked")
                clipboard.set.assert_called_once_with(" a session ")
                window._copy_said.emit("clicked")
                clipboard.set.assert_called_with("Fix smeshion to session")
        finally:
            window.destroy()

    def test_marked_changes_scroll_into_view_in_a_long_box(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.MarkTest")
        app.register(None)
        window = NerdDockWindow(app)

        def pump(ms: int = 80) -> None:
            loop = GLib.MainLoop()
            GLib.timeout_add(ms, lambda: (loop.quit(), False)[1])
            loop.run()

        try:
            window.present()
            pump(120)
            lines = "\n".join(f"Line {i}" for i in range(1, 201))
            diff = (
                (" ", lines + "\nthe "),
                ("-", "smeshion"),
                ("+", "session"),
                (" ", " ended.\n" + lines),
            )
            window.show_cleanup(
                True, False, "Not replaced.", "", diff, mode=FIX, said="fix x"
            )
            pump(200)
            vadj = window._diff_text.get_parent().get_vadjustment()
            self.assertGreater(vadj.get_value(), 0.0)
            self.assertLess(vadj.get_value(), vadj.get_upper() - vadj.get_page_size())
        finally:
            window.destroy()

    def test_a_removal_offers_the_old_text_and_keeps_an_unsent_correction(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.OldTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            window.show_cleanup(True, False, None, "", ())
            self.assertFalse(window._copy_old.get_visible())
            # a newer dictation's result must not hide the unsent correction
            window.show_cleanup(
                True,
                False,
                None,
                "",
                (),
                old_text=" old text ",
                unsent=" new text ",
            )
            self.assertEqual(window._copy_old.get_label(), "Copy old text")
            self.assertTrue(window._copy_old.get_visible())
            self.assertEqual(window._copy.get_label(), "Copy correction")
            self.assertTrue(window._copy.get_visible())
            clipboard = MagicMock()
            with patch.object(window, "get_clipboard", return_value=clipboard):
                window._copy_old.emit("clicked")
                clipboard.set.assert_called_once_with(" old text ")
                window._copy.emit("clicked")
                clipboard.set.assert_called_with(" new text ")
        finally:
            window.destroy()

    def test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append(self):
        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.TranscriptScrollTest"
        )
        app.register(None)
        window = NerdDockWindow(app)

        def pump(ms: int = 80) -> None:
            loop = GLib.MainLoop()
            GLib.timeout_add(ms, lambda: (loop.quit(), False)[1])
            loop.run()

        try:
            window.present()
            pump(120)
            scroll = window._transcript.view.get_parent()
            vadj = scroll.get_vadjustment()
            # Initial multi-line text from empty must stay at line 1 (Smith Note #1)
            lines = "\n".join(f"Line {i}" for i in range(1, 51))
            window.show_transcript(lines)
            pump()
            self.assertEqual(vadj.get_value(), 0.0)

            # Live incremental append scrolls to bottom
            window.show_transcript("")
            pump(40)
            built = ""
            for i in range(1, 51):
                built += f"Word {i}\n"
                window.show_transcript(built)
            pump()
            self.assertGreater(vadj.get_value(), 0.0)

            # Full replacement with a multi-line prompt answer scrolls back to line 1
            answer = "\n".join(f"Answer line {i}" for i in range(1, 51))
            window.show_transcript(answer)
            pump()
            self.assertEqual(vadj.get_value(), 0.0)
        finally:
            window.destroy()

    def test_compare_prompt_boxes_render_plain_text_and_choose_without_dragging(self):
        from nerd_dock.text_diff import SAME

        app = Adw.Application(
            application_id="io.github.drusifer.NerdDock.PromptCompareTest"
        )
        app.register(None)
        window = NerdDockWindow(app)
        chosen = []
        window.on_choose = lambda name, text: chosen.append((name, text))
        try:
            results = (
                Result("Claude", "1.1s", ((SAME, "Answer A\nSecond line"),)),
                Result("Codex", "1.4s", ((SAME, "Answer B"),)),
            )
            window.show_comparison(results, True)
            cell = window._pane._cells["Claude"]
            view = cell.get_last_child().get_child()
            buffer = view.get_buffer()
            self.assertEqual(
                buffer.get_text(*buffer.get_bounds(), False), "Answer A\nSecond line"
            )
            click = next(
                controller
                for controller in view.observe_controllers()
                if isinstance(controller, Gtk.GestureClick)
                and controller.get_name() == CHOOSE_CLICK
            )
            click.emit("released", 1, 5.0, 5.0)
            self.assertEqual(chosen, [("Claude", "Answer A\nSecond line")])
            buffer.select_range(buffer.get_start_iter(), buffer.get_end_iter())
            click.emit("released", 1, 5.0, 5.0)
            self.assertEqual(len(chosen), 1)
        finally:
            window.destroy()

    def test_level_meter_colors_by_loudness_and_clears_when_off(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.MeterTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            meter = window._meter
            window.show_mic("Headset Mono")
            self.assertEqual(window._mic_label.get_label(), "Headset Mono")
            for value, color in ((0.1, "quiet"), (0.4, "low"), (0.8, "good")):
                window.show_level(None)
                window.show_level(value)
                self.assertIn(color, meter.segments[0].get_css_classes())
            window.show_level(None)
            self.assertEqual(meter.segments[0].get_css_classes(), ["level-segment"])
        finally:
            window.destroy()

    def test_model_dropdown_reports_only_the_users_choice(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.ModelTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            application = MagicMock()
            with patch.object(window, "get_application", return_value=application):
                window.show_models(("Gemini", "Claude", "Codex"), "Codex")
                application.activate_action.assert_not_called()
                window._model_row.set_selected(1)
            name, value = application.activate_action.call_args.args
            self.assertEqual((name, value.get_string()), ("cleanup-model", "Claude"))
        finally:
            window.destroy()

    def test_each_model_comparison_is_shown_and_cleared(self):
        app = Adw.Application(application_id="io.github.drusifer.NerdDock.CompareTest")
        app.register(None)
        window = NerdDockWindow(app)
        try:
            results = (
                Result("Claude", "1.2s", (("+", "Hi."),)),
                Result("Codex", "2.0s No changes"),
            )
            window.show_comparison(results, True)
            self.assertTrue(window._pane.get_visible())
            first = window._pane.get_first_child()
            second = first.get_next_sibling()
            self.assertEqual(window._pane.query_child(second)[:2], (1, 0))  # beside
            header = first.get_first_child()
            label = header.get_first_child().get_next_sibling()  # after checkbox
            self.assertEqual(label.get_label(), "Claude · 1.2s")
            clipboard = MagicMock()
            with patch.object(window, "get_clipboard", return_value=clipboard):
                header.get_last_child().emit("clicked")
                window.show_cleanup(
                    True, False, None, "", (("-", "h"), ("+", "H"), (" ", "i"))
                )
                self.assertTrue(window._copy.get_visible())
                window._copy.emit("clicked")
            copied = [call.args[0] for call in clipboard.set.call_args_list]
            self.assertEqual(copied, ["Hi.", "Hi"])
            window.show_comparison((), True)
            self.assertEqual(window._pane.get_first_child().get_label(), WAITING)
            window.show_comparison((), False)
            self.assertFalse(window._pane.get_visible())
        finally:
            window.destroy()

    def test_picked_box_is_outlined_and_checkboxes_switch_models(self):
        switch = MagicMock()
        pane = ComparePane(lambda _text: None, switch)
        pane.show_results(
            (
                Result("Claude", "Jev 90%", picked=True),
                Result("Codex", "Off", on=False),
                Result("Gemini", "Waiting", locked=True),
            )
        )
        cells = [pane.get_child_at(*at) for at in ((0, 0), (1, 0), (0, 1))]
        self.assertEqual([c.has_css_class(PICKED) for c in cells], [True, False, False])
        claude, codex, gemini = (c.get_first_child().get_first_child() for c in cells)
        self.assertEqual((codex.get_active(), gemini.get_sensitive()), (False, False))
        switch.assert_not_called()  # drawing a box is not a choice by the user
        codex.set_active(True)
        claude.set_active(False)
        self.assertEqual(
            [call.args for call in switch.call_args_list],
            [("Codex", True), ("Claude", False)],
        )

    def test_real_cleanup_action_persists_and_is_independent(self):
        # GTK's process-wide application/default-context state survives other
        # lifecycle tests. Exercise this native action in its own app process.
        if os.environ.get("NERD_DOCK_ISOLATED_GTK") != "1":
            result = subprocess.run(  # nosec B603
                [
                    sys.executable,
                    "-m",
                    "unittest",
                    "tests.test_cleanup_window.TestCleanupWindow."
                    "test_real_cleanup_action_persists_and_is_independent",
                ],
                env={**os.environ, "NERD_DOCK_ISOLATED_GTK": "1"},
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            mode = CleanupMode(
                MagicMock(available=True),
                MagicMock(),
                Path(directory) / "cleanup-mode",
            )
            dictation = MagicMock(mic_on=False, last_error=None)
            talk_mode = MagicMock(hold=False)
            app = NerdDockApp(dictation, talk_mode, mode)
            app.set_application_id("io.github.drusifer.NerdDock.CleanupTest")
            app.register(None)
            from gi.repository import GLib

            try:
                loop = GLib.MainLoop()
                row = app._window._cleanup_row
                row.connect(
                    "map",
                    lambda _row: GLib.idle_add(lambda: (row.activate(), False)[1]),
                )
                app.lookup_action("cleanup").connect(
                    "notify::state",
                    lambda action, _spec: (
                        loop.quit() if action.get_state().get_boolean() else None
                    ),
                )
                timeout = GLib.timeout_add_seconds(2, lambda: (loop.quit(), False)[1])
                app._window.present()
                loop.run()
                source = GLib.MainContext.default().find_source_by_id(timeout)
                if source is not None:
                    source.destroy()
                self.assertTrue(app.get_action_state("cleanup").get_boolean())
                self.assertTrue(mode.enabled)
                self.assertEqual(mode._path.read_text(), "on\n")
                talk_mode.set_hold.assert_not_called()
                mode._cleaner.available = False
                app.change_action_state("cleanup", GLib.Variant("b", False))
                app.change_action_state("cleanup", GLib.Variant("b", True))
                self.assertFalse(app.get_action_state("cleanup").get_boolean())
                self.assertIn("CLI", app._window._cleanup_status.get_label())
            finally:
                app._window.destroy()
                mode.shutdown()
