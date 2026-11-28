"""IBus input method that puts recognised words into the focused text field.

The engine passes every key through untouched. Key values are never read, logged or
stored (SEC-001).
"""

import logging
import subprocess  # nosec B404
import sys
from collections.abc import Callable

import gi

gi.require_version("IBus", "1.0")
from gi.repository import GLib, IBus

logger = logging.getLogger("nerd_dock.ibus")

ENGINE_NAME = "nerd-dock"
COMPONENT_NAME = "io.github.drusifer.NerdDock"
# Used when IBus has no engine, or only ours, to go back to.
FALLBACK_ENGINE = "xkb:us::eng"


class NerdDockEngine(IBus.Engine):
    """Commits text; handles no keys."""

    __gtype_name__ = "NerdDockEngine"
    current: "NerdDockEngine | None" = None  # the instance for the focused field

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        NerdDockEngine.current = self

    def do_focus_in(self) -> None:
        NerdDockEngine.current = self

    def do_process_key_event(self, _keyval: int, _keycode: int, _state: int) -> bool:
        return False  # not handled: the key reaches the app unchanged


class IBusTextEntry:
    """Activates the Nerd-Dock engine, commits words, restores the previous engine."""

    def __init__(self, bus=None) -> None:
        IBus.init()
        self._bus = bus or IBus.Bus()
        self._factory = None
        self._previous = FALLBACK_ENGINE
        self._active = False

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

    def commit(self, text: str) -> bool:
        """Enters text in the focused field. Main thread only."""
        engine = NerdDockEngine.current
        if engine and self._active:
            engine.commit_text(IBus.Text.new_from_string(text))
        return False  # run once when scheduled with idle_add

    def commit_from_thread(self, text: str) -> None:
        """Schedules commit on the GTK main thread."""
        GLib.idle_add(self.commit, text)

    def restore(self) -> None:
        """Goes back to the engine that was active before activate()."""
        if not self._active:
            return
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
