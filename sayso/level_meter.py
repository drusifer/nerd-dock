"""A segmented microphone meter: red or yellow while too quiet, green when good."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gtk

SEGMENTS = 20
FALL = 0.04  # per update, so the bar stays readable between syllables
QUIET = 0.28  # about -45 dBFS: below this, barely audible
GOOD = 0.52  # about -32 dBFS: loud enough
CSS = """
.level-segment { min-height: 14px; border-radius: 3px;
  background-color: alpha(currentColor, 0.12); }
.level-segment.quiet { background-color: #e01b24; }
.level-segment.low { background-color: #e5a50a; }
.level-segment.good { background-color: #2ec27e; }
"""
LABELS = {"quiet": "Too quiet", "low": "A bit quiet", "good": "Good level"}


def rating(value: float) -> str:
    return "good" if value >= GOOD else "low" if value >= QUIET else "quiet"


class LevelMeter(Gtk.Box):
    def __init__(self) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        if display := Gdk.Display.get_default():
            Gtk.StyleContext.add_provider_for_display(
                display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )
        bar = Gtk.Box(spacing=3, homogeneous=True)
        self.segments = [
            Gtk.Box(css_classes=["level-segment"], hexpand=True)
            for _ in range(SEGMENTS)
        ]
        for segment in self.segments:
            bar.append(segment)
        self.label = Gtk.Label(css_classes=["caption", "dim-label"])
        self.append(bar)
        self.append(self.label)
        self._shown = 0.0
        self.show_level(None)

    def show_level(self, value: float | None) -> None:
        """None means the microphone is off."""
        if value is None:
            self._shown, lit, color = 0.0, 0, ""
            text = "Mic level"
        else:
            self._shown = max(value, self._shown - FALL)
            color = rating(self._shown)
            # At least one segment, so "too quiet" is visible as red.
            lit = max(1, round(self._shown * SEGMENTS))
            text = LABELS[color]
        for number, segment in enumerate(self.segments):
            classes = ["level-segment"] + ([color] if number < lit else [])
            segment.set_css_classes(classes)
        self.label.set_label(text)
