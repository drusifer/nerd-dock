"""Native IBus text entry, with visible engine-owned composition for cleanup.

Key values are only compared with Super and z coming up, to end hold to talk; no
other key is looked at, and none is logged or stored (SEC-001). Cleanup never
deletes application text: it commits either the corrected composition or its raw
words.
"""

import logging
import subprocess  # nosec B404
import sys
from collections.abc import Callable
from dataclasses import dataclass

import gi

gi.require_version("IBus", "1.0")
from gi.repository import GLib, IBus

logger = logging.getLogger("nerd_dock.ibus")

ENGINE_NAME = "nerd-dock"
COMPONENT_NAME = "io.github.drusifer.NerdDock"
FALLBACK_ENGINE = "xkb:us::eng"
MAX_PASSAGE_CHARS = 32768
MAX_CONTEXT_CHARS = 8000
SURROUNDING_CAPABILITY = 32  # IBus.Capabilite.SURROUNDING_TEXT
RELEASED = 1 << 30  # IBus.ModifierType.RELEASE_MASK
# The hold to talk keys. Either coming up means the key is no longer held.
SHORTCUT_KEYS = frozenset((IBus.KEY_Super_L, IBus.KEY_Super_R, IBus.KEY_z, IBus.KEY_Z))


@dataclass
class Passage:
    """One engine-owned composition, never a span deleted from a document."""

    engine: object | None
    sensitive: bool = False
    valid: bool = True
    original: str = ""
    preedit_active: bool = False
    released: bool = False  # the mic is off; final words may still be coming
    abandoned: bool = False  # the user moved on: add nothing more to the field
    reason: str = "preview_unavailable"
    context: str = ""  # text already in the field, reference for cleanup only


def _hide_preedit(engine) -> None:
    engine.update_preedit_text_with_mode(
        IBus.Text.new_from_string(""), 0, False, IBus.PreeditFocusMode.CLEAR
    )


def _finish_raw(token: Passage, reason: str = "cancelled") -> None:
    """Finalize raw composition exactly once, while its field is still current."""
    if token.valid:
        token.reason = reason
    if token.preedit_active and reason != "interaction":  # never log from a key press
        logger.info("Preview finalized reason=%s mic_off=%s", reason, token.released)
    token.valid = False
    if token.preedit_active and NerdDockEngine.current is token.engine:
        token.preedit_active = False
        _hide_preedit(token.engine)
        token.engine.commit_text(IBus.Text.new_from_string(token.original))


def _native_finished(engine, reason: str) -> None:
    """IBus/client already committed COMMIT-mode preedit on reset or focus-out."""
    token = getattr(engine, "_passage", None)
    if isinstance(token, Passage):
        if token.preedit_active:
            logger.info(
                "Preview ended by the app reason=%s mic_off=%s", reason, token.released
            )
        if token.valid:
            token.reason = reason
        if token.released and token.preedit_active:
            token.abandoned = True  # e.g. submitted or left after speaking
        token.valid = False
        token.preedit_active = False


class NerdDockEngine(IBus.Engine):
    """Pass keys through; keep optional live composition owned by this engine."""

    __gtype_name__ = "NerdDockEngine"
    current: "NerdDockEngine | None" = None
    on_shortcut_key_up: Callable[[], None] = staticmethod(lambda: None)

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._passage: Passage | None = None
        self._capabilities = 0
        self._sensitive = False
        NerdDockEngine.current = self

    def do_enable(self) -> None:
        self.get_surrounding_text()  # asks the client to start reporting it

    def do_focus_in(self) -> None:
        NerdDockEngine.current = self
        self.get_surrounding_text()

    def field_text(self) -> str:
        """What the app reports around the cursor; empty if it reports nothing."""
        if self._sensitive or not self._capabilities & SURROUNDING_CAPABILITY:
            return ""
        text, cursor, _anchor = self.get_surrounding_text()
        value = text.get_text() or ""
        start = max(0, min(cursor - MAX_CONTEXT_CHARS // 2, len(value)))
        return value[start : start + MAX_CONTEXT_CHARS]

    def do_focus_out(self) -> None:
        _native_finished(self, "focus_out")
        if NerdDockEngine.current is self:
            NerdDockEngine.current = None

    def do_reset(self) -> None:
        _native_finished(self, "reset")

    def do_disable(self) -> None:
        _native_finished(self, "disabled")

    def do_set_capabilities(self, caps: int) -> None:
        self._capabilities = caps
        if not caps & 1 and self._passage is not None:
            _finish_raw(self._passage)

    def do_set_content_type(self, purpose: int, hints: int) -> None:
        self._sensitive = purpose in (8, 9) or bool(hints & (2048 | 4096))
        token = getattr(self, "_passage", None)
        if self._sensitive and isinstance(token, Passage):
            token.sensitive = True
            _finish_raw(token, "private_field")

    def do_process_key_event(self, keyval: int, _keycode: int, state: int) -> bool:
        if state & RELEASED and keyval in SHORTCUT_KEYS:
            NerdDockEngine.on_shortcut_key_up()
        token = getattr(self, "_passage", None)
        # Otherwise read only press/release. Recording control keys must pass through.
        if isinstance(token, Passage) and token.released and not state & RELEASED:
            # Enter or typing after speaking: keep what is shown, add nothing later.
            if token.preedit_active:
                token.abandoned = True
                _finish_raw(token, "interaction")
        return False


class IBusTextEntry:
    """Activates the Nerd-Dock engine, commits words, restores the previous engine."""

    def __init__(self, bus=None) -> None:
        IBus.init()
        self._bus = bus or IBus.Bus()
        self._factory = None
        self._previous = FALLBACK_ENGINE
        self._active = False
        self._passage: Passage | None = None

    def activate(self, on_done: Callable[[str | None], None]) -> None:
        """Switches to our engine. Calls on_done(None), or on_done(reason)."""
        if not self._bus.is_connected():
            on_done("IBus is not running, so words cannot be entered.")
            return
        if not self._register():
            on_done("IBus refused the Nerd-Dock input method.")
            return
        current = self._bus.get_global_engine()
        if current and current.get_name() != ENGINE_NAME:
            self._previous = current.get_name()

        def switched(bus, result) -> None:
            try:
                ok = bus.set_global_engine_async_finish(result)
            except GLib.Error as e:
                logger.error("Cannot switch input method: %s", e.message)
                ok = False
            self._active = ok
            on_done(None if ok else "Cannot switch to the Nerd-Dock input method.")

        # Async: IBus calls back into this process to create the engine.
        self._bus.set_global_engine_async(ENGINE_NAME, -1, None, switched)

    @property
    def private_field(self) -> bool:
        """True while the cursor is in a password or similar field."""
        return bool(getattr(NerdDockEngine.current, "_sensitive", False))

    def commit(self, text: str) -> bool:
        """Enters text in the focused field. Main thread only."""
        engine = NerdDockEngine.current
        if engine and self._active:
            engine.commit_text(IBus.Text.new_from_string(text))
        return False  # run once when scheduled with idle_add

    def commit_from_thread(self, text: str) -> None:
        """Schedules commit on the GTK main thread."""
        GLib.idle_add(self.commit, text)

    def begin_passage(self) -> Passage:
        """Start visible native composition after activating our input method."""
        if self._passage is not None:
            self.invalidate_passage(self._passage)
        engine = NerdDockEngine.current
        sensitive = bool(getattr(engine, "_sensitive", False)) if engine else False
        token = Passage(engine=engine, sensitive=sensitive)
        if engine is not None and not sensitive:
            token.context = engine.field_text()  # before our preview appears
        self._passage = token
        token.valid = bool(
            engine is not None
            and self._active
            and engine._capabilities & 1  # IBus.Capabilite.PREEDIT_TEXT
            and not sensitive
        )
        if engine is not None:
            engine._passage = token
        return token

    def commit_passage(self, token: Passage, text: str) -> None:
        """Show raw words as live composition, or ordinary text if unsupported."""
        if token.abandoned:
            return  # late words must not land in a submitted, now empty, box
        engine = NerdDockEngine.current
        if engine is not None and getattr(engine, "_sensitive", False):
            token.sensitive = True
        if engine is not token.engine or token.sensitive:
            self.invalidate_passage(token)
        if not token.valid:
            self.commit(text)
            return
        if len(token.original) + len(text) > MAX_PASSAGE_CHARS:
            self.invalidate_passage(token)
            self.commit(text)
            return
        token.original += text
        token.preedit_active = True
        engine.update_preedit_text_with_mode(
            IBus.Text.new_from_string(token.original),
            len(token.original),
            True,
            IBus.PreeditFocusMode.COMMIT,
        )

    def invalidate_passage(self, token: Passage) -> None:
        """Keep the original composition as ordinary text; never duplicate it."""
        _finish_raw(token)

    def release_passage(self, token: Passage) -> None:
        """The mic is off; from now on, interaction means the user has moved on."""
        token.released = True

    def seal_passage(self, token: Passage) -> None:
        """After final words, normal typing finalizes raw composition."""
        token.released = True

    def replace_passage(self, token: Passage, original: str, cleaned: str) -> bool:
        """Commit corrected engine-owned composition; never delete document text."""
        if (
            token is not self._passage
            or not self._active
            or not token.valid
            or not token.preedit_active
            or token.sensitive
            or NerdDockEngine.current is not token.engine
            or not original
            or original != token.original
        ):
            self.invalidate_passage(token)
            return False
        token.valid = token.preedit_active = False
        _hide_preedit(token.engine)
        token.engine.commit_text(IBus.Text.new_from_string(cleaned))
        return True

    def restore(self) -> None:
        """Goes back to the engine that was active before activate()."""
        if not self._active:
            return
        if self._passage is not None:
            self.invalidate_passage(self._passage)
        self._active = False
        self._bus.set_global_engine_async(self._previous, -1, None, None)

    def close(self) -> None:
        """Restores the previous engine after this process has disconnected.

        IBus is left with no engine when the process that registered one exits, even
        if it switched back first, so a short-lived helper sets it again.
        """
        self.restore()
        if self._factory:
            subprocess.Popen(  # nosec B603
                [sys.executable, "-m", "nerd_dock.ibus_restore", self._previous],
                start_new_session=True,
            )

    def _register(self) -> bool:
        if self._factory:
            return True
        factory = IBus.Factory.new(self._bus.get_connection())
        factory.add_engine(ENGINE_NAME, NerdDockEngine.__gtype__)
        component = IBus.Component(
            name=COMPONENT_NAME,
            description="Nerd-Dock dictation",
            version="1",
            license="MIT",
            author="Nerd-Dock",
            homepage="",
            command_line="",
            textdomain="",
        )
        component.add_engine(
            IBus.EngineDesc(
                name=ENGINE_NAME,
                longname="Nerd-Dock",
                description="Voice dictation",
                language="en",
                license="MIT",
                author="Nerd-Dock",
                icon="audio-input-microphone",
                layout="default",
            )
        )
        if not self._bus.register_component(component):
            return False
        self._factory = factory
        return True
