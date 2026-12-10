"""The D-Bus actions: ``toggle`` (Super+Z and the window button) and
``hold-to-talk`` (the window switch).
"""

from collections.abc import Callable

import gi

gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib


class DictationActions:
    """Adds the actions to an action map and reports changes in dictation."""

    def __init__(
        self,
        dictation,
        talk_mode,
        action_map: Gio.ActionMap,
        on_change: Callable[[bool | None, bool, str | None, bool], None],
    ) -> None:
        self._dictation = dictation
        self._talk_mode = talk_mode
        self._on_change = on_change
        self._shown: tuple[bool, str | None, bool] | None = None
        self._toggle_action = Gio.SimpleAction.new("toggle", None)
        self._toggle_action.connect("activate", lambda _a, _p: self._toggle())
        action_map.add_action(self._toggle_action)
        self._hold_action = Gio.SimpleAction.new_stateful(
            "hold-to-talk", None, GLib.Variant.new_boolean(talk_mode.hold)
        )
        self._hold_action.connect(
            "change-state", lambda _a, v: talk_mode.set_hold(v.get_boolean())
        )
        action_map.add_action(self._hold_action)
        self.show_mode()
        self.refresh()

    def show_mode(self) -> None:
        """Matches the actions to the mode and the microphone.

        In hold mode ``toggle`` can only turn the mic off, so the mic never opens
        without the key, and a missed release can still be undone.
        """
        hold = self._talk_mode.hold
        self._hold_action.set_state(GLib.Variant.new_boolean(hold))
        self._toggle_action.set_enabled(not hold or self._dictation.mic_on)

    def refresh(self) -> bool:
        """Calls on_change(was_on, is_on, error, connected) on a change.

        True keeps a timer.
        """
        self._dictation.sync()
        current = (
            self._dictation.mic_on,
            self._dictation.last_error,
            self._dictation.connected,
        )
        if current != self._shown:
            was_on = self._shown[0] if self._shown else None
            self._shown = current
            self.show_mode()
            self._on_change(was_on, *current)
        return True

    def _toggle(self) -> None:
        if self._talk_mode.hold:
            self._dictation.stop()
        else:
            self._dictation.toggle()
        self.refresh()
