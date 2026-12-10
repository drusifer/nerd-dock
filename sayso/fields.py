"""A grid of labelled one-line settings that reports only what was edited."""

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class Fields(Gtk.Grid):
    def __init__(self) -> None:
        super().__init__(row_spacing=6, column_spacing=12)
        self.entries: dict[str, Gtk.Editable] = {}
        self._shown: dict[str, str] = {}

    def add(self, name: str, label: str, value: str, secret: bool = False) -> None:
        entry = Gtk.PasswordEntry(show_peek_icon=True) if secret else Gtk.Entry()
        entry.set_hexpand(True)
        entry.set_text(value)
        row = len(self.entries)
        self.attach(
            Gtk.Label(label=label, xalign=0, mnemonic_widget=entry), 0, row, 1, 1
        )
        self.attach(entry, 1, row, 1, 1)
        self.entries[name], self._shown[name] = entry, value

    def changes(self) -> dict[str, str]:
        """Nothing while insensitive: the file behind it could not be read."""
        if not self.get_sensitive():
            return {}
        return {
            name: entry.get_text()
            for name, entry in self.entries.items()
            if entry.get_text() != self._shown[name]
        }
