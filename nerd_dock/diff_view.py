"""Read-only text with removed and added characters highlighted."""

from collections.abc import Callable

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

from nerd_dock.text_diff import ADDED, REMOVED, Segments

# Translucent backgrounds stay readable in light and dark themes.
DIFF_STYLES = {
    REMOVED: {"background": "rgba(224,27,36,0.35)", "strikethrough": True},
    ADDED: {"background": "rgba(46,194,126,0.35)"},
}


CHOOSE_CLICK = "choose-text"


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


def choose_on_click(view: Gtk.TextView, choose: Callable[[], None]) -> None:
    """A click picks this text; dragging still selects part of it."""

    def released(_gesture, _presses, _x, _y) -> None:
        if not view.get_buffer().get_has_selection():
            choose()

    click = Gtk.GestureClick(name=CHOOSE_CLICK)
    click.connect("released", released)
    view.add_controller(click)
    view.set_tooltip_text("Click to use this text")
