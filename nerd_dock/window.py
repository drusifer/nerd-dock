"""Compact dictation controls with native preferences and explicit recovery."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from nerd_dock.diff_view import diff_view, show_diff
from nerd_dock.text_diff import Segments, cleaned_text

LOOK = {
    True: ("audio-input-microphone-symbolic", "Mic on", "Stop"),
    False: ("microphone-disabled-symbolic", "Mic off", "Start"),
}
HINT = {
    False: "Press Super+Z to start or stop.",
    True: "Hold Super+Z while you speak.",
}


class NerdDockWindow(Adw.ApplicationWindow):
    """The title-bar X quits, like the Quit button: nothing is left running."""

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application, title="Nerd-Dock")
        self.set_default_size(420, 640)
        self.connect("close-request", self._quit_on_close)
        self._mic_on = False
        self._hold = False
        self._error: str | None = None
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
            subtitle="Correct grammar after stopping.",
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
            subtitle="Also run the other two and show all three.",
            action_name="app.compare",
            visible=False,
        )
        settings.add(self._compare_row)
        self._comparisons = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self._compared: tuple = ()
        self._cleanup_status = Gtk.Label(wrap=True, xalign=0, visible=False)
        self._result = ""
        self._diff: Segments = ()
        self._diff_text = diff_view()
        self._diff_scroll = Gtk.ScrolledWindow(
            min_content_height=220,
            vexpand=True,
            visible=False,
            has_frame=True,
            hscrollbar_policy=Gtk.PolicyType.NEVER,
        )
        self._diff_scroll.set_child(self._diff_text)
        self._copy = Gtk.Button(label="Copy cleaned text", visible=False)
        self._copy.connect("clicked", self._copy_result)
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
            self._hint,
            self._toggle,
            settings,
            self._cleanup_status,
            self._diff_scroll,
            self._copy,
            self._comparisons,
        ):
            content.append(widget)
        clamp = Adw.Clamp(maximum_size=460, tightening_threshold=380, child=content)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(clamp)
        header = Adw.HeaderBar()
        header.pack_end(Gtk.Button(label="Quit", action_name="app.quit"))
        view = Adw.ToolbarView()
        view.add_top_bar(header)
        view.set_content(scroll)
        self.set_content(view)
        self.show_state(False, None)

    def _quit_on_close(self, _window) -> bool:
        self.get_application().activate_action("quit", None)
        return True  # application shutdown destroys the window

    def show_state(self, mic_on: bool, error: str | None) -> None:
        self._mic_on = mic_on
        self._error = error
        icon, title, label = LOOK[mic_on]
        self._icon.set_from_icon_name(icon)
        self._title.set_label(title)
        self._toggle.set_label(label)
        self._update_hint()

    def show_mode(self, hold: bool) -> None:
        self._hold = hold
        self._update_hint()

    def _update_hint(self) -> None:
        self._hint.set_label(self._error or HINT[self._hold])
        self._toggle.set_visible(not self._hold or self._mic_on)

    def show_cleanup(
        self,
        enabled: bool,
        processing: bool,
        error: str | None,
        result: str,
        diff: Segments,
        status: str = "",
    ) -> None:
        message = error or ("Cleaning text…" if processing else status)
        self._cleanup_status.set_label(message)
        self._cleanup_status.set_visible(bool(message))
        self._result = result
        self._copy.set_visible(bool(result or diff))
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

    def show_comparison(self, results: tuple) -> None:
        self._compare_row.set_visible(True)
        # Gemini has its own panel while comparing, so don't show its diff twice.
        self._diff_scroll.set_visible(bool(self._diff) and not results)
        if results == self._compared:
            return
        self._compared = results
        while child := self._comparisons.get_first_child():
            self._comparisons.remove(child)
        for result in results:
            title = " · ".join(filter(None, (result.name, result.summary)))
            label = Gtk.Label(label=title, xalign=0, wrap=True, css_classes=["heading"])
            label.set_hexpand(True)
            header = Gtk.Box(spacing=8)
            header.append(label)
            if result.diff:
                copy = Gtk.Button(
                    icon_name="edit-copy-symbolic",
                    tooltip_text=f"Copy {result.name}'s text",
                    css_classes=["flat"],
                )
                copy.connect("clicked", self._copy_text, cleaned_text(result.diff))
                header.append(copy)
            self._comparisons.append(header)
            if result.diff:  # empty while working, or after a failure
                view = diff_view()
                show_diff(view, result.diff)
                self._comparisons.append(Gtk.Frame(child=view))

    def _copy_text(self, _button, text: str) -> None:
        self.get_clipboard().set(text)

    def _copy_result(self, _button) -> None:
        if text := self._result or cleaned_text(self._diff):
            self.get_clipboard().set(text)
