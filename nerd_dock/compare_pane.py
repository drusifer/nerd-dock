"""The models' cleanups side by side, each scrolling within its own cell."""

from collections.abc import Callable

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gtk, Pango

from nerd_dock.diff_view import choose_on_click, diff_view, show_diff
from nerd_dock.text_diff import cleaned_text

COLUMNS = 2
WAITING = "Stop dictating to compare the models."
PICKED = "jev-picked"  # outlines the box Jev chose
CHOSEN = "owner-chosen"  # outlines the box clicked, over Jev's mark
CSS = (
    f".{PICKED} {{ outline: 3px solid @accent_bg_color; outline-offset: 4px;"
    " border-radius: 4px; }"
    f" .{CHOSEN} {{ outline: 3px solid #2ec27e; outline-offset: 4px;"
    " border-radius: 4px; }"
)


def _load_style() -> None:
    if display := Gdk.Display.get_default():
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )


class ComparePane(Gtk.Grid):
    """Equal columns, so no model pushes another off the screen."""

    def __init__(
        self,
        copy: Callable[[str], None],
        switch: Callable[[str, bool], None] | None = None,
        choose: Callable[[str, str], None] | None = None,
    ) -> None:
        super().__init__(
            column_spacing=12,
            row_spacing=12,
            column_homogeneous=True,
            hexpand=True,
            vexpand=True,
            margin_top=20,
            margin_bottom=24,
            margin_end=20,
        )
        _load_style()
        self._copy = copy
        self._switch = switch
        self._choose = choose
        self._cells: dict[str, Gtk.Box] = {}
        self._results: tuple | None = None
        self.show_results(())

    def show_results(self, results: tuple) -> None:
        if results == self._results:
            return  # rebuilding would lose the scroll positions
        self._results = results
        while child := self.get_first_child():
            self.remove(child)
        self._cells = {}
        if not results:
            waiting = Gtk.Label(label=WAITING, wrap=True, css_classes=["dim-label"])
            self.attach(waiting, 0, 0, 1, 1)
        for index, result in enumerate(results):
            row, column = divmod(index, COLUMNS)
            cell = self._cells[result.name] = self._cell(result)
            self.attach(cell, column, row, 1, 1)

    def mark_chosen(self, name: str) -> None:
        """Marks in place: rebuilding would lose the scroll positions."""
        for cell_name, cell in self._cells.items():
            if cell_name == name:
                cell.add_css_class(CHOSEN)
            else:
                cell.remove_css_class(CHOSEN)

    def _cell(self, result) -> Gtk.Box:
        title = " · ".join(filter(None, (result.name, result.summary)))
        # One line: a wrapping title upsets GTK's height measurement here.
        label = Gtk.Label(
            label=title,
            xalign=0,
            ellipsize=Pango.EllipsizeMode.END,
            tooltip_text=title,
            hexpand=True,
            css_classes=["heading"],
        )
        header = Gtk.Box(spacing=8, height_request=34)  # with or without a button
        if self._switch:
            header.append(self._checkbox(result))
        header.append(label)
        view = diff_view()
        if not result.diff:  # still working, or failed: the reason can wrap here
            view.get_buffer().set_text(result.summary)
        else:
            show_diff(view, result.diff)
            if self._choose:
                choose_on_click(
                    view,
                    lambda: self._choose(result.name, cleaned_text(result.diff)),
                )
            button = Gtk.Button(
                icon_name="edit-copy-symbolic",
                tooltip_text=f"Copy {result.name}'s text",
                css_classes=["flat"],
            )
            button.connect(
                "clicked", lambda _button: self._copy(cleaned_text(result.diff))
            )
            header.append(button)
        scroll = Gtk.ScrolledWindow(
            vexpand=True,
            has_frame=True,
            min_content_height=120,
            hscrollbar_policy=Gtk.PolicyType.NEVER,
        )
        scroll.set_child(view)
        cell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        if result.picked:
            cell.add_css_class(PICKED)
        cell.append(header)
        cell.append(scroll)
        return cell

    def _checkbox(self, result) -> Gtk.CheckButton:
        tip = (
            f"{result.name} is the chosen cleanup model"
            if result.locked
            else f"Use {result.name}"
        )
        check = Gtk.CheckButton(
            active=result.on, sensitive=not result.locked, tooltip_text=tip
        )
        check.connect(
            "toggled", lambda box: self._switch(result.name, box.get_active())
        )
        return check
