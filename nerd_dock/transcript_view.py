"""A titled, read-only box of dictated text, to copy from when no field had the
cursor.
"""

from collections.abc import Callable

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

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
        self.view = Gtk.TextView(
            editable=False,
            cursor_visible=False,
            wrap_mode=Gtk.WrapMode.WORD_CHAR,
            top_margin=8,
            bottom_margin=8,
            left_margin=8,
            right_margin=8,
        )
        scroll = Gtk.ScrolledWindow(
            min_content_height=120,
            vexpand=True,
            has_frame=True,
            hscrollbar_policy=Gtk.PolicyType.NEVER,
        )
        scroll.set_child(self.view)
        self.append(header)
        self.append(scroll)
        self._shown = ""

    def show_text(self, text: str) -> None:
        """Appends where it can, so a selection survives words still arriving."""
        if text == self._shown:
            return
        buffer = self.view.get_buffer()
        if text.startswith(self._shown):
            buffer.insert(buffer.get_end_iter(), text[len(self._shown) :])
        else:
            buffer.set_text(text)
        self._shown = text
        self.copy_button.set_visible(bool(text))
        end = buffer.create_mark(None, buffer.get_end_iter(), False)
        self.view.scroll_mark_onscreen(end)
        buffer.delete_mark(end)
