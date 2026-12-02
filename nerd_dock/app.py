"""The Nerd-Dock application: one instance, its window and its notifications."""

import logging
import signal

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib

from nerd_dock.actions import DictationActions
from nerd_dock.window import NerdDockWindow

logger = logging.getLogger("nerd_dock.app")

APP_ID = "io.github.drusifer.NerdDock"
POLL_MS = 250


def notice(
    was_on: bool | None, mic_on: bool, error: str | None, hold: bool = False
) -> str | None:
    """The notification for a change, or None when there is nothing to say.

    In hold mode every press changes the mic, so only errors are worth saying.
    """
    if was_on is None or was_on == mic_on or (hold and not error):
        return None
    if mic_on:
        return "Mic on"
    return error or "Mic off"


class NerdDockApp(Adw.Application):
    """Stays running until Quit, so Super+Z always reaches it."""

    def __init__(self, dictation, talk_mode) -> None:
        super().__init__(application_id=APP_ID)
        self._dictation = dictation
        self._talk_mode = talk_mode
        self._actions: DictationActions | None = None
        self._window: NerdDockWindow | None = None

    def do_startup(self) -> None:
        Adw.Application.do_startup(self)
        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda _a, _p: self.quit())
        self.add_action(quit_action)
        self._window = NerdDockWindow(self)
        self._dictation.on_error = self._failed
        self._actions = DictationActions(
            self._dictation, self._talk_mode, self, self._changed
        )
        self._talk_mode.on_change = self._mode_changed
        self._talk_mode.on_error = self._notify
        self._mode_changed()
        self._talk_mode.start()
        GLib.timeout_add(POLL_MS, self._actions.refresh)
        for number in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, number, self.quit)
        self.hold()
        logger.info("Ready. D-Bus actions on %s", APP_ID)

    def do_activate(self) -> None:
        self._window.present()

    def do_shutdown(self) -> None:
        self._talk_mode.shutdown()
        self._dictation.shutdown()
        Adw.Application.do_shutdown(self)

    def _changed(self, was_on: bool | None, mic_on: bool, error: str | None) -> None:
        self._window.show_state(mic_on, error)
        message = notice(was_on, mic_on, error, self._talk_mode.hold)
        if message:
            self._notify(message)

    def _mode_changed(self) -> None:
        self._actions.show_mode()
        self._window.show_mode(self._talk_mode.hold)

    def _failed(self, reason: str) -> None:
        self._notify(reason)
        if self._actions:
            self._actions.refresh()

    def _notify(self, message: str) -> None:
        notification = Gio.Notification.new("Nerd-Dock")
        notification.set_body(message)
        self.send_notification("dictation", notification)
