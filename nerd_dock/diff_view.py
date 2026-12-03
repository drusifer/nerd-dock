"""Read-only text with removed and added characters highlighted."""

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

from nerd_dock.text_diff import ADDED, REMOVED, Segments

# Translucent backgrounds stay readable in light and dark themes.
DIFF_STYLES = {
    REMOVED: {"background": "rgba(224,27,36,0.35)", "strikethrough": True},
    ADDED: {"background": "rgba(46,194,126,0.35)"},
}


def diff_view() -> Gtk.TextView:
    view = Gtk.TextView(
        editable=False,
        cursor_visible=False,
        wrap_mode=Gtk.WrapMode.WORD_CHAR,
        left_margin=8,
        right_margin=8,
        top_margin=8,
        bottom_margin=8,
    )
    for kind, style in DIFF_STYLES.items():
        view.get_buffer().create_tag(kind, **style)
    return view


def show_diff(view: Gtk.TextView, diff: Segments) -> None:
    buffer = view.get_buffer()
    buffer.set_text("")
    for kind, text in diff:
        tags = [kind] if kind in DIFF_STYLES else []
        buffer.insert_with_tags_by_name(buffer.get_end_iter(), text, *tags)
