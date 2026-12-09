"""A titled, read-only box of dictated text, to copy from when no field had the
cursor.
"""

from collections.abc import Callable

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Pango

from nerd_dock.text_box import text_box

TITLE = "Output text"


class TranscriptView(Gtk.Box):
    """Read-only, so the input method never types into it a second time."""

    def __init__(self, copy: Callable[[str], None]) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6, vexpand=True)
        header = Gtk.Box(spacing=8, height_request=34)  # as in the compare cells
        header.append(
            Gtk.Label(label=TITLE, xalign=0, hexpand=True, css_classes=["heading"])
        )
        self.copy_button = Gtk.Button(
            icon_name="edit-copy-symbolic",
            tooltip_text="Copy the output text",
            css_classes=["flat"],
            visible=False,
        )
        self.copy_button.connect("clicked", lambda _button: copy(self._shown))
        header.append(self.copy_button)
        self.view, scroll = text_box(120, editable=False, cursor_visible=False)
        self.append(header)
        self.append(scroll)
        self._shown = ""
        self._italic = self.view.get_buffer().create_tag(None, style=Pango.Style.ITALIC)

    def show_text(self, text: str, italic: bool = False) -> None:
        """`italic` marks a command being heard; the text itself is unchanged."""
        if text != self._shown:
            self._write(text)
        buffer = self.view.get_buffer()
        style = buffer.apply_tag if italic else buffer.remove_tag
        style(self._italic, *buffer.get_bounds())

    def _write(self, text: str) -> None:
        """Append live words at the end; open full replacements at line 1."""
        buffer = self.view.get_buffer()
        appended = bool(self._shown) and text.startswith(self._shown)
        if appended:
            buffer.insert(buffer.get_end_iter(), text[len(self._shown) :])
        else:
            buffer.set_text(text)
        self._shown = text
        self.copy_button.set_visible(bool(text))
        if appended:
            mark = buffer.create_mark(None, buffer.get_end_iter(), False)
            self.view.scroll_mark_onscreen(mark)
            buffer.delete_mark(mark)
        else:
            if vadj := self.view.get_vadjustment():
                vadj.set_value(vadj.get_lower())
            mark = buffer.create_mark(None, buffer.get_start_iter(), True)
            self.view.scroll_mark_onscreen(mark)
            buffer.delete_mark(mark)
