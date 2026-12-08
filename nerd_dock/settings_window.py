"""Edit what cleanup is told: its instructions and the owner's names and terms."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

from nerd_dock import names, rules_file
from nerd_dock.cleanup_error import CleanupError
from nerd_dock.rubric import RULES
from nerd_dock.text_box import text_box

RULES_NOTE = (
    "Used by every cleanup model and by Jev. Once you save a change, your copy "
    "replaces the built-in instructions until you restore them."
)
NAMES_NOTE = "Words that get misheard, one per line. Lines starting # are ignored."


def _text(view: Gtk.TextView) -> str:
    return view.get_buffer().get_text(*view.get_buffer().get_bounds(), False)


def _label(text: str, style: str) -> Gtk.Label:
    return Gtk.Label(label=text, xalign=0, wrap=True, css_classes=[style])


class SettingsWindow(Adw.Window):
    """Nothing is written until Save. A file that cannot be read is never replaced."""

    def __init__(self, parent: Gtk.Window) -> None:
        super().__init__(
            title="Settings",
            transient_for=parent,
            destroy_with_parent=True,
            default_width=780,  # fits the built-in lines unbroken
            default_height=760,
        )
        self.rules, rules_scroll = text_box(300)
        self.names, names_scroll = text_box(140)
        self.message = Gtk.Label(xalign=0, wrap=True, css_classes=["error"])
        problems = [
            self._load(self.rules, rules_file.current_rules),
            self._load(self.names, names.read_names_text),
        ]
        self.message.set_label("\n".join(filter(None, problems)))
        restore = Gtk.Button(
            label="Restore built-in instructions", halign=Gtk.Align.START
        )
        restore.connect("clicked", lambda _b: self._restore())
        content = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8,
            margin_top=16,
            margin_bottom=16,
            margin_start=16,
            margin_end=16,
        )
        for widget in (
            _label("Cleanup instructions", "heading"),
            _label(RULES_NOTE, "dim-label"),
            rules_scroll,
            restore,
            _label("Names and terms", "heading"),
            _label(NAMES_NOTE, "dim-label"),
            names_scroll,
            self.message,
        ):
            content.append(widget)
        header = Adw.HeaderBar()
        save = Gtk.Button(label="Save", css_classes=["suggested-action"])
        save.connect("clicked", lambda _b: self.save())
        header.pack_end(save)
        view = Adw.ToolbarView()
        view.add_top_bar(header)
        view.set_content(content)
        self.set_content(view)

    @staticmethod
    def _load(view: Gtk.TextView, read) -> str:
        """Shows the file; if it cannot be read, locks the editor and says why."""
        try:
            view.get_buffer().set_text(read())
        except CleanupError as error:
            view.set_editable(False)
            view.set_sensitive(False)
            return str(error).removesuffix(" Original text kept.")
        return ""

    def _restore(self) -> None:
        """Also repairs a copy that cannot be read; applies on Save."""
        self.rules.set_editable(True)
        self.rules.set_sensitive(True)
        self.rules.get_buffer().set_text(RULES)

    def save(self) -> None:
        try:
            if self.rules.get_editable():
                rules_file.save_rules(_text(self.rules))
            if self.names.get_editable():
                names.save_names_text(_text(self.names))
        except ValueError as error:
            self.message.set_label(str(error))
        except OSError as error:
            self.message.set_label(f"Could not save ({type(error).__name__}).")
        else:
            self.close()
