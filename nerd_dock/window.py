"""The Nerd-Dock window: mic state, its button, the hold-to-talk switch, Quit."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

# mic on -> (icon, title, button label)
LOOK = {
    True: ("audio-input-microphone-symbolic", "Mic on", "Turn mic off"),
    False: ("microphone-disabled-symbolic", "Mic off", "Turn mic on"),
}
# hold-to-talk -> hint
HINT = {
    False: "Super+Z turns the mic on and off. Words go into the focused text field.",
    True: "Hold Super+Z to talk. Words go into the focused text field.",
}


class NerdDockWindow(Adw.ApplicationWindow):
    """Closing it leaves Nerd-Dock running; Quit ends it."""

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application, title="Nerd-Dock")
        self.set_default_size(380, 400)
        self.set_hide_on_close(True)
        self._toggle = Gtk.Button(action_name="app.toggle", css_classes=["pill"])
        buttons = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        buttons.append(self._toggle)
        buttons.append(
            Gtk.Button(label="Quit", action_name="app.quit", css_classes=["pill"])
        )
        mode = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        mode.append(Gtk.Label(label="Hold to talk"))
        mode.append(Gtk.Switch(action_name="app.hold-to-talk", valign=Gtk.Align.CENTER))
        controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        controls.append(buttons)
        controls.append(mode)
        self._hint = HINT[False]
        self._error: str | None = None
        self._status = Adw.StatusPage(child=controls)
        view = Adw.ToolbarView()
        view.add_top_bar(Adw.HeaderBar())
        view.set_content(self._status)
        self.set_content(view)

    def show_state(self, mic_on: bool, error: str | None) -> None:
        icon, title, label = LOOK[mic_on]
        self._status.set_icon_name(icon)
        self._status.set_title(title)
        self._error = error
        self._status.set_description(error or self._hint)
        self._toggle.set_label(label)

    def show_mode(self, hold: bool) -> None:
        self._hint = HINT[hold]
        self._status.set_description(self._error or self._hint)
