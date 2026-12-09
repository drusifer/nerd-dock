"""The Nerd-Dock application: one instance, its window and its notifications."""

import logging
import signal

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib

from nerd_dock import APP_ID
from nerd_dock.actions import DictationActions
from nerd_dock.mic_name import MicName
from nerd_dock.voice_command import CLEANUP
from nerd_dock.window import NerdDockWindow

logger = logging.getLogger("nerd_dock.app")

POLL_MS = 250
METER_MS = 80  # one audio frame
MIC_NAME_SECONDS = 2  # notices a laptop switching microphones


def notice(
    was_on: bool | None,
    mic_on: bool,
    error: str | None,
    hold: bool = False,
    had_error: bool = False,
) -> str | None:
    """The notification for a change, or None when there is nothing to say.

    A new error is always said, also while the mic stays on. In hold mode every
    press changes the mic, so only errors are worth saying.
    """
    if error:
        return None if had_error else error
    if was_on is None or was_on == mic_on or hold:
        return None
    return "Mic on" if mic_on else "Mic off"


class NerdDockApp(Adw.Application):
    """Stays running until Quit, so Super+Z always reaches it."""

    def __init__(self, dictation, talk_mode, cleanup=None) -> None:
        super().__init__(application_id=APP_ID)
        self._dictation = dictation
        self._talk_mode = talk_mode
        self._cleanup = cleanup
        self._cleanup_action = None
        self._cleanup_error: str | None = None
        self._settings_error: str | None = None
        self._actions: DictationActions | None = None
        self._mic = MicName()
        self._window: NerdDockWindow | None = None
        self._sources: list[int] = []
        self._shutting_down = False
        self._held = False
        self._had_error = False

    def do_startup(self) -> None:
        Adw.Application.do_startup(self)
        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda _a, _p: self.quit())
        self.add_action(quit_action)
        if self._cleanup:
            self._cleanup_action = Gio.SimpleAction.new_stateful(
                "cleanup", None, GLib.Variant.new_boolean(self._cleanup.enabled)
            )
            self._cleanup_action.connect("change-state", self._set_cleanup)
            self.add_action(self._cleanup_action)
        if self._cleanup and self._cleanup.comparison:
            compare = Gio.SimpleAction.new_stateful(
                "compare",
                None,
                GLib.Variant.new_boolean(self._cleanup.comparison.enabled),
            )
            compare.connect("change-state", self._set_compare)
            self.add_action(compare)
            switch = Gio.SimpleAction.new("model-on", GLib.VariantType.new("(sb)"))
            switch.connect("activate", self._switch_model)
            self.add_action(switch)
        self._window = NerdDockWindow(self)
        self._add_model_choice()
        self._window.on_choose = self._choose_text
        if self._cleanup:
            self._cleanup.on_correction = self._copy_correction
        # Size the window before it opens: a resize just after opening can be lost.
        if comparison := getattr(self._cleanup, "comparison", None):
            self._window.show_comparison(comparison.results, comparison.enabled)
        self._dictation.on_error = self._failed
        self._actions = DictationActions(
            self._dictation, self._talk_mode, self, self._changed
        )
        self._talk_mode.on_change = self._mode_changed
        self._talk_mode.on_error = self._notify
        self._mode_changed()
        self._talk_mode.start()
        self._sources.append(GLib.timeout_add(POLL_MS, self._refresh))
        self._sources.append(GLib.timeout_add(METER_MS, self._refresh_level))
        self._mic.refresh()
        self._sources.append(
            GLib.timeout_add_seconds(MIC_NAME_SECONDS, self._refresh_mic)
        )
        for number in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            self._sources.append(
                GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, number, self.quit)
            )
        self.hold()
        self._held = True
        logger.info("Ready. D-Bus actions on %s", APP_ID)

    def _set_cleanup(self, _action, value) -> None:
        self._cleanup.set_enabled(value.get_boolean())
        self._refresh()

    def _choose_text(self, name: str, text: str) -> None:
        self._cleanup.choose(name, text)
        self._refresh()

    def _copy_correction(self, text: str) -> None:
        if self._window is not None:
            self._window.get_clipboard().set(text)

    def _add_model_choice(self) -> None:
        models = getattr(self._cleanup, "models", ())
        if not models:
            return
        action = Gio.SimpleAction.new_stateful(
            "cleanup-model",
            GLib.VariantType.new("s"),
            GLib.Variant.new_string(self._cleanup.model),
        )
        action.connect("activate", self._set_model)
        self.add_action(action)
        self._window.show_models(models, self._cleanup.model)

    def _set_model(self, action, value) -> None:
        self._cleanup.set_model(value.get_string())
        action.set_state(value)
        self._refresh()

    def _set_compare(self, action, value) -> None:
        self._cleanup.comparison.set_enabled(value.get_boolean())
        action.set_state(value)

    def _switch_model(self, _action, value) -> None:
        self._cleanup.comparison.set_model_on(*value.unpack())
        self._refresh()

    def _refresh(self) -> bool:
        if self._shutting_down:
            return False
        self._actions.refresh()
        if self._cleanup:
            self._cleanup_action.set_state(
                GLib.Variant.new_boolean(self._cleanup.enabled)
            )
            warning = getattr(self._cleanup, "settings_error", None)
            self._window.show_cleanup(
                self._cleanup.enabled,
                self._cleanup.processing,
                self._cleanup.error,
                self._cleanup.result,
                self._cleanup.diff,
                self._cleanup.status,
                warning=warning,
                mode=getattr(self._cleanup, "mode", CLEANUP),
                said=getattr(self._cleanup, "said", ""),
                old_text=getattr(self._cleanup, "old_text", ""),
                unsent=getattr(self._cleanup, "unsent", ""),
            )
            self._window.show_transcript(
                self._cleanup.transcript.text,
                italic=getattr(self._cleanup, "command_heard", False),
            )
            if warning and warning != self._settings_error:
                self._notify(warning, identifier="settings")
            self._settings_error = warning
            if self._cleanup.error and self._cleanup.error != self._cleanup_error:
                self._notify(self._cleanup.error, identifier="cleanup")
            self._cleanup_error = self._cleanup.error
            if comparison := getattr(self._cleanup, "comparison", None):
                self._window.show_comparison(comparison.results, comparison.enabled)
                self._window.show_chosen(self._cleanup.chosen)
        return True

    def _refresh_mic(self) -> bool:
        if self._shutting_down:
            return False
        self._mic.refresh()
        return True

    def _refresh_level(self) -> bool:
        if self._shutting_down:
            return False
        self._window.show_level(
            self._dictation.level if self._dictation.mic_on else None
        )
        self._window.show_mic(self._mic.name)
        return True

    def do_activate(self) -> None:
        self._window.present()

    def do_shutdown(self) -> None:
        """Release every resource even when a portal or input method fails."""
        if self._shutting_down:
            return
        self._shutting_down = True
        try:
            self._remove_sources()
            self._release_resources()
            self._warn_at_quit()
        finally:
            try:
                if self._window is not None:
                    self._window.destroy()
                    self._window = None
                if self._held:
                    self._held = False
                    self.release()
            finally:
                Adw.Application.do_shutdown(self)

    def _remove_sources(self) -> None:
        context = GLib.MainContext.default()
        for identifier in self._sources:
            source = context.find_source_by_id(identifier)
            if source is not None:
                source.destroy()
        self._sources.clear()

    def _release_resources(self) -> None:
        for name, resource in (
            ("dictation", self._dictation),
            ("shortcut", self._talk_mode),
        ):
            try:
                resource.shutdown()
            except Exception:
                # Cleanup errors can carry private text or process diagnostics.
                logger.error("Could not release %s during shutdown", name)

    def _warn_at_quit(self) -> None:
        """Quit cut off a replacement: with the window gone, still say so."""
        warning = getattr(self._cleanup, "quit_warning", "")
        if isinstance(warning, str) and warning:
            self._send(warning, "cleanup", Gio.NotificationPriority.HIGH)

    def _changed(
        self, was_on: bool | None, mic_on: bool, error: str | None, connected: bool
    ) -> None:
        self._window.show_state(mic_on, error, connected)
        message = notice(was_on, mic_on, error, self._talk_mode.hold, self._had_error)
        self._had_error = bool(error)
        if not error:
            self.withdraw_notification("problem")
        if message and error:
            self._notify_problem(message)
        elif message:
            self._notify(message)

    def _mode_changed(self) -> None:
        if self._shutting_down:
            return
        self._actions.show_mode()
        self._window.show_mode(self._talk_mode.hold)

    def _failed(self, reason: str) -> None:
        if self._shutting_down:
            return
        self._notify_problem(reason)
        if self._actions:
            self._actions.refresh()

    def _notify_problem(self, message: str) -> None:
        self._notify(message, "problem", Gio.NotificationPriority.HIGH)

    def _notify(
        self,
        message: str,
        identifier: str = "dictation",
        priority: Gio.NotificationPriority = Gio.NotificationPriority.NORMAL,
    ) -> None:
        if self._shutting_down:
            return
        self._send(message, identifier, priority)

    def _send(
        self, message: str, identifier: str, priority: Gio.NotificationPriority
    ) -> None:
        notification = Gio.Notification.new("Nerd-Dock")
        notification.set_body(message)
        notification.set_priority(priority)
        self.send_notification(identifier, notification)
