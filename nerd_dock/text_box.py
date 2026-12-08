"""A wrapping text view in a framed, scrolling box."""

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


def text_box(min_height: int, **options) -> tuple[Gtk.TextView, Gtk.ScrolledWindow]:
    """The view and the box to place; options go to the view."""
    view = Gtk.TextView(
        wrap_mode=Gtk.WrapMode.WORD_CHAR,
        top_margin=8,
        bottom_margin=8,
        left_margin=8,
        right_margin=8,
        **options,
    )
    scroll = Gtk.ScrolledWindow(
        min_content_height=min_height,
        vexpand=True,
        has_frame=True,
        hscrollbar_policy=Gtk.PolicyType.NEVER,
    )
    scroll.set_child(view)
    return view, scroll
