"""Compact dictation controls with native preferences and explicit recovery."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from nerd_dock.compare_pane import ComparePane
from nerd_dock.diff_view import choose_on_click, diff_view, show_diff
from nerd_dock.level_meter import LevelMeter
from nerd_dock.settings_window import SettingsWindow
from nerd_dock.text_diff import Segments, cleaned_text
from nerd_dock.transcript_view import TranscriptView
from nerd_dock.voice_command import CLEANUP, FIX, PROMPT, Mode

COPY_LABEL: dict[Mode, str] = {
    CLEANUP: "Copy cleaned text",
    PROMPT: "Copy answer",
    FIX: "Copy correction",
}
NARROW = (420, 840)
WIDE = (1180, 840)  # controls plus a two-column comparison

LOOK = {
    True: ("audio-input-microphone-symbolic", "Mic on", "Stop"),
    False: ("microphone-disabled-symbolic", "Mic off", "Start"),
}
CONNECTING = ("content-loading-symbolic", "Connecting…", "Stop")
OFFLINE = ("network-offline-symbolic", "Not connected", "Stop")
OFFLINE_HINT = "Your words are not being typed. Retrying…"
HINT = {
    False: "Press Super+Z to start or stop.",
    True: "Hold Super+Z while you speak.",
}


class NerdDockWindow(Adw.ApplicationWindow):
    """The title-bar X quits, like the Quit button: nothing is left running."""

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application, title="Nerd-Dock")
        self.set_default_size(*NARROW)
        self.connect("close-request", self._quit_on_close)
        self._mic_on = False
        self._hold = False
        self._offline = False
        self._banner = Adw.Banner(use_markup=False)
        self._icon = Gtk.Image(pixel_size=48)
        self._title = Gtk.Label(css_classes=["title-2"])
        status = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        status.append(self._icon)
        status.append(self._title)
        self._hint = Gtk.Label(
            wrap=True, justify=Gtk.Justification.CENTER, css_classes=["dim-label"]
        )
        self._toggle = Gtk.Button(
            action_name="app.toggle",
            css_classes=["pill", "suggested-action"],
            halign=Gtk.Align.CENTER,
        )
        self._hold_row = Adw.SwitchRow(
            title="Hold to talk",
            subtitle="Hold Super+Z instead of toggling.",
            action_name="app.hold-to-talk",
        )
        self._cleanup_row = Adw.SwitchRow(
            title="Cleanup",
            subtitle="Correct grammar after stopping, or start with 'prompt' or 'fix'.",
            action_name="app.cleanup",
        )
        settings = Adw.PreferencesGroup()
        settings.add(self._hold_row)
        settings.add(self._cleanup_row)
        self._model_row = Adw.ComboRow(title="Cleanup model", visible=False)
        self._model_row.connect("notify::selected", self._pick_model)
        self._models: tuple[str, ...] = ()
        settings.add(self._model_row)
        self._compare_row = Adw.SwitchRow(
            title="Compare models",
            subtitle="Also run the other models, side by side.",
            action_name="app.compare",
            visible=False,
        )
        settings.add(self._compare_row)
        self.on_choose = lambda _name, _text: None  # the app records the choice
        self._pane = ComparePane(
            lambda text: self.get_clipboard().set(text),
            self._switch_model,
            self._choose,
        )
        self._pane.set_visible(False)
        self._cleanup_status = Gtk.Label(wrap=True, xalign=0, visible=False)
        self._result = ""
        self._diff: Segments = ()
        self._diff_text = diff_view()
        choose_on_click(
            self._diff_text, lambda: self._choose("", cleaned_text(self._diff))
        )
        self._diff_scroll = Gtk.ScrolledWindow(
            min_content_height=220,
            vexpand=True,
            visible=False,
            has_frame=True,
            hscrollbar_policy=Gtk.PolicyType.NEVER,
        )
        self._diff_scroll.set_child(self._diff_text)
        self._copy = Gtk.Button(label=COPY_LABEL[CLEANUP], visible=False)
        self._copy.connect("clicked", self._copy_result)
        self._said = ""
        self._copy_said = Gtk.Button(label="Copy what I said", visible=False)
        self._copy_said.connect(
            "clicked", lambda _button: self.get_clipboard().set(self._said)
        )
        self._old_text = ""
        self._copy_old = Gtk.Button(label="Copy old text", visible=False)
        self._copy_old.connect(
            "clicked", lambda _button: self.get_clipboard().set(self._old_text)
        )
        self._transcript = TranscriptView(lambda text: self.get_clipboard().set(text))
        self._meter = LevelMeter()
        self._mic_label = Gtk.Label(
            wrap=True, justify=Gtk.Justification.CENTER, visible=False
        )
        content = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=18,
            margin_top=20,
            margin_bottom=24,
            margin_start=20,
            margin_end=20,
        )
        for widget in (
            status,
            self._mic_label,
            self._meter,
            self._hint,
            self._toggle,
            settings,
            self._transcript,
            self._diff_scroll,
            self._copy,
            self._copy_said,
            self._copy_old,
            self._cleanup_status,
        ):
            content.append(widget)
        clamp = Adw.Clamp(maximum_size=460, tightening_threshold=380, child=content)
        self._controls = Gtk.ScrolledWindow(
            hscrollbar_policy=Gtk.PolicyType.NEVER, hexpand=True
        )
        self._controls.set_child(clamp)
        columns = Gtk.Box()
        columns.append(self._controls)
        columns.append(self._pane)
        header = Adw.HeaderBar()
        header.pack_end(Gtk.Button(label="Quit", action_name="app.quit"))
        settings_button = Gtk.Button(label="Settings")
        settings_button.connect("clicked", self.open_settings)
        header.pack_end(settings_button)
        self.settings_window: SettingsWindow | None = None
        view = Adw.ToolbarView()
        view.add_top_bar(header)
        view.add_top_bar(self._banner)
        view.set_content(columns)
        self.set_content(view)
        self.show_state(False, None)

    def _quit_on_close(self, _window) -> bool:
        self.get_application().activate_action("quit", None)
        return True  # application shutdown destroys the window

    def open_settings(self, _button=None) -> None:
        """One at a time; a closed one is rebuilt so it shows the files as they are."""
        if not (self.settings_window and self.settings_window.get_visible()):
            self.settings_window = SettingsWindow(self)
        self.settings_window.present()

    def show_state(
        self, mic_on: bool, error: str | None, connected: bool = True
    ) -> None:
        """An error shows in a banner; a mic with no server never reads "Mic on"."""
        self._mic_on = mic_on
        self._offline = mic_on and not connected and bool(error)
        look = LOOK[mic_on]
        if mic_on and not connected:
            look = OFFLINE if error else CONNECTING
        icon, title, label = look
        self._icon.set_from_icon_name(icon)
        self._title.set_label(title)
        self._toggle.set_label(label)
        for widget in (self._icon, self._title):
            if error:
                widget.add_css_class("error")
            else:
                widget.remove_css_class("error")
        self._banner.set_title(error or "")
        self._banner.set_revealed(bool(error))
        self._update_hint()

    def show_level(self, level: float | None) -> None:
        self._meter.show_level(level)

    def show_transcript(self, text: str, italic: bool = False) -> None:
        self._transcript.show_text(text, italic)

    def show_mic(self, name: str) -> None:
        self._mic_label.set_label(name)
        self._mic_label.set_visible(bool(name))

    def show_mode(self, hold: bool) -> None:
        self._hold = hold
        self._update_hint()

    def _update_hint(self) -> None:
        self._hint.set_label(OFFLINE_HINT if self._offline else HINT[self._hold])
        self._toggle.set_visible(not self._hold or self._mic_on)

    def show_cleanup(
        self,
        enabled: bool,
        processing: bool,
        error: str | None,
        result: str,
        diff: Segments,
        status: str = "",
        warning: str | None = None,
        mode: Mode = CLEANUP,
        said: str = "",
        old_text: str = "",
        unsent: str = "",
    ) -> None:
        message = error or ((status or "Cleaning text…") if processing else status)
        # A settings warning stays above the passage's own status, never twice.
        message = "\n".join(dict.fromkeys(filter(None, (warning, message))))
        self._cleanup_status.set_label(message)
        self._cleanup_status.set_visible(bool(message))
        # An unsent correction outlives whatever the next dictation shows.
        self._result = unsent or result
        self._copy.set_label(COPY_LABEL[FIX if unsent else mode])
        self._copy.set_visible(bool(self._result or diff))
        self._old_text = old_text
        self._copy_old.set_visible(bool(old_text))
        self._said = said
        self._copy_said.set_visible(bool(said))
        self._diff_scroll.set_visible(bool(diff))
        if diff != self._diff:
            self._diff = diff
            show_diff(self._diff_text, diff)

    def show_models(self, models: tuple[str, ...], selected: str) -> None:
        self._models = ()  # filling the list is not a choice by the user
        self._model_row.set_model(Gtk.StringList.new(list(models)))
        self._model_row.set_selected(models.index(selected))
        self._model_row.set_visible(True)
        self._models = models

    def _pick_model(self, row, _property) -> None:
        index = row.get_selected()
        if index < len(self._models):
            self.get_application().activate_action(
                "cleanup-model", GLib.Variant.new_string(self._models[index])
            )

    def show_comparison(self, results: tuple, enabled: bool) -> None:
        self._compare_row.set_visible(True)
        # The selected model has its own cell, so don't show its diff twice.
        self._diff_scroll.set_visible(bool(self._diff) and not results)
        if enabled != self._pane.get_visible():
            self._widen(enabled)
        self._pane.show_results(results)

    def show_chosen(self, name: str) -> None:
        self._pane.mark_chosen(name)

    def _choose(self, name: str, text: str) -> None:
        self.get_clipboard().set(text.strip())
        self.on_choose(name, text)

    def _widen(self, comparing: bool) -> None:
        """Make room beside the controls; resize only when the switch changes."""
        self._pane.set_visible(comparing)
        self._controls.set_hexpand(not comparing)
        self._controls.set_size_request(NARROW[0] if comparing else -1, -1)
        self.set_default_size(*(WIDE if comparing else NARROW))

    def _switch_model(self, name: str, on: bool) -> None:
        self.get_application().activate_action(
            "model-on", GLib.Variant("(sb)", (name, on))
        )

    def _copy_result(self, _button) -> None:
        if text := self._result or cleaned_text(self._diff):
            self.get_clipboard().set(text)
