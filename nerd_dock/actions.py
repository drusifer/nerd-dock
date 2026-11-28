"""The ``toggle`` action: what Super+Z and the window button activate."""

from collections.abc import Callable

import gi

gi.require_version("Gio", "2.0")
from gi.repository import Gio


class DictationActions:
    """Adds ``toggle`` to an action map and reports changes in dictation."""

    def __init__(
        self,
        dictation,
        action_map: Gio.ActionMap,
        on_change: Callable[[bool | None, bool, str | None], None],
    ) -> None:
        self._dictation = dictation
        self._on_change = on_change
        self._shown: tuple[bool, str | None] | None = None
        action = Gio.SimpleAction.new("toggle", None)
        action.connect("activate", lambda _a, _p: self._toggle())
        action_map.add_action(action)
        self.refresh()

    def refresh(self) -> bool:
        """Calls on_change(was_on, is_on, error) on a change. True keeps a timer."""
        self._dictation.sync()
        current = (self._dictation.mic_on, self._dictation.last_error)
        if current != self._shown:
            was_on = self._shown[0] if self._shown else None
            self._shown = current
            self._on_change(was_on, *current)
        return True

    def _toggle(self) -> None:
        self._dictation.toggle()
        self.refresh()
