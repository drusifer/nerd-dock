"""Compact dictation controls with native preferences and explicit recovery."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

from nerd_dock.text_diff import ADDED, REMOVED, Segments

LOOK = {
    True: ("audio-input-microphone-symbolic", "Mic on", "Stop"),
    False: ("microphone-disabled-symbolic", "Mic off", "Start"),
}
# Translucent backgrounds stay readable in light and dark themes.
DIFF_STYLES = {
    REMOVED: {"background": "rgba(224,27,36,0.35)", "strikethrough": True},
    ADDED: {"background": "rgba(46,194,126,0.35)"},
}
HINT = {
    False: "Press Super+Z to start or stop.",
    True: "Hold Super+Z while you speak.",
}


class NerdDockWindow(Adw.ApplicationWindow):
    """Closing leaves dictation available; the pinned Quit action exits it."""

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application, title="Nerd-Dock")
        self.set_default_size(420, 640)
        self.set_hide_on_close(True)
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
            subtitle="Correct grammar after stopping. Uses Gemini.",
            action_name="app.cleanup",
        )
        settings = Adw.PreferencesGroup()
        settings.add(self._hold_row)
        settings.add(self._cleanup_row)
        self._cleanup_status = Gtk.Label(wrap=True, xalign=0, visible=False)
        self._result = ""
        self._diff: Segments = ()
        self._diff_text = Gtk.TextView(
            editable=False,
            cursor_visible=False,
            wrap_mode=Gtk.WrapMode.WORD_CHAR,
            left_margin=8,
            right_margin=8,
            top_margin=8,
            bottom_margin=8,
        )
        buffer = self._diff_text.get_buffer()
        for kind, style in DIFF_STYLES.items():
            buffer.create_tag(kind, **style)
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
        self._copy.set_visible(bool(result))
        self._diff_scroll.set_visible(bool(diff))
        if diff != self._diff:
            self._diff = diff
            self._show_diff(diff)

    def _show_diff(self, diff: Segments) -> None:
        buffer = self._diff_text.get_buffer()
        buffer.set_text("")
        for kind, text in diff:
            tags = [kind] if kind in DIFF_STYLES else []
            buffer.insert_with_tags_by_name(buffer.get_end_iter(), text, *tags)

    def _copy_result(self, _button) -> None:
        if self._result:
            self.get_clipboard().set(self._result)
