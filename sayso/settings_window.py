"""Edit the speech server, the models, and what cleanup is told."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

from sayso import env_file, model_names, names, rules_file, server_config
from sayso.cleanup_error import CleanupError
from sayso.fields import Fields
from sayso.rubric import RULES
from sayso.text_box import text_box

SERVER_NOTE = (
    "Where your speech is turned into text. A new server needs its own API key. "
    "Used from the next time you talk."
)
MODELS_NOTE = (
    "Which AI model each service uses. To go back to the default, empty the box and "
    "Save. In Gemini's name, the ending (such as -low) sets how hard it thinks."
)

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
        self.message = Gtk.Label(
            xalign=0,
            wrap=True,
            css_classes=["error"],
            margin_start=16,
            margin_end=16,
        )
        server = server_config.load()
        self.server = Fields()
        self.server.add(server_config.URL_VAR, "Address", server.url)
        self.server.add(
            server_config.KEY_VAR, "API key", server.api_key or "", secret=True
        )
        self.models = Fields()
        for provider in model_names.DEFAULTS:
            self.models.add(provider, provider, model_names.current(provider))
        problems = [
            # server.problem says why an address is not shown, without repeating it.
            self._lock_unreadable(self.server, server_config.CONFIG_FILE)
            or server.problem,
            self._lock_unreadable(self.models, model_names.MODELS_FILE),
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
            _label("Speech server", "heading"),
            _label(SERVER_NOTE, "dim-label"),
            self.server,
            _label("Models", "heading"),
            _label(MODELS_NOTE, "dim-label"),
            self.models,
            _label("Cleanup instructions", "heading"),
            _label(RULES_NOTE, "dim-label"),
            rules_scroll,
            restore,
            _label("Names and terms", "heading"),
            _label(NAMES_NOTE, "dim-label"),
            names_scroll,
        ):
            content.append(widget)
        header = Adw.HeaderBar()
        save = Gtk.Button(label="Save", css_classes=["suggested-action"])
        save.connect("clicked", lambda _b: self.save())
        header.pack_end(save)
        view = Adw.ToolbarView()
        view.add_top_bar(header)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(content)
        view.set_content(scroll)
        view.add_bottom_bar(self.message)  # in view however far it is scrolled
        self.set_content(view)

    @staticmethod
    def _lock_unreadable(fields: Fields, path: str) -> str:
        try:
            env_file.read_text(path)
        except ValueError as error:
            fields.set_sensitive(False)
            return str(error)
        return ""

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

    def _edits(self) -> list[tuple]:
        """(check, save, value) for each setting that may be written."""
        edits = [
            (server_config.check, server_config.save, self.server.changes()),
            (model_names.check, model_names.save, self.models.changes()),
        ]
        if self.rules.get_editable():
            text = _text(self.rules)
            edits.append((rules_file.check_rules, rules_file.save_rules, text))
        if self.names.get_editable():
            text = _text(self.names)
            edits.append((names.check_names, names.save_names_text, text))
        return edits

    def save(self) -> None:
        try:
            edits = self._edits()
            # All checked first: a refused save leaves every file as it was.
            for check, _save, value in edits:
                check(value)
            for _check, save, value in edits:
                save(value)
        except ValueError as error:
            self.message.set_label(str(error))
        except OSError as error:
            self.message.set_label(f"Could not save ({type(error).__name__}).")
        else:
            self.close()
