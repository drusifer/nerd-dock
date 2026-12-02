"""How Super+Z behaves: toggle the mic, or hold to talk. The choice is saved.

Toggle uses the installed GNOME shortcut, which also starts Nerd-Dock. Hold needs
the release, so it takes that key and binds it through the desktop portal. That key
then cannot start Nerd-Dock, so hold mode also starts it at login.
"""

import logging
import subprocess  # nosec B404
from collections.abc import Callable
from pathlib import Path

import gi

gi.require_version("GLib", "2.0")
from gi.repository import GLib

from nerd_dock import shortcut

logger = logging.getLogger("nerd_dock.talk_mode")

CONFIG = Path(GLib.get_user_config_dir())
MODE_FILE = CONFIG / "nerd-dock" / "talk-mode"
AUTOSTART_FILE = CONFIG / "autostart" / "io.github.drusifer.NerdDock.desktop"
# D-Bus activation starts it as the shortcut would: no window.
AUTOSTART = """[Desktop Entry]
Type=Application
Name=Nerd-Dock (hold to talk)
Exec=gdbus call --session --dest org.freedesktop.DBus {path} {method} {name} 0
NoDisplay=true
""".format(
    path="--object-path /org/freedesktop/DBus",
    method="--method org.freedesktop.DBus.StartServiceByName",
    name="io.github.drusifer.NerdDock",
)


class TalkMode:
    """Owns Super+Z for the chosen mode and gives it back on shutdown."""

    def __init__(
        self,
        dictation,
        portal,
        set_toggle_key: Callable[[bool], None] = shortcut.set_enabled,
        path: Path = MODE_FILE,
        autostart: Path = AUTOSTART_FILE,
    ) -> None:
        self._dictation = dictation
        self._portal = portal
        self._set_toggle_key = set_toggle_key
        self._path = path
        self._autostart = autostart
        self.hold = self._saved_hold()
        self.on_change: Callable[[], None] = lambda: None
        self.on_error: Callable[[str], None] = lambda _reason: None

    def start(self) -> None:
        """Takes the key for the saved mode. Also repairs it after a crash."""
        self._sync_autostart(self.hold)
        self._apply()

    def set_hold(self, hold: bool) -> None:
        if hold == self.hold:
            return
        self._switch(hold)
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("hold\n" if hold else "toggle\n")
        except OSError:
            logger.exception("The talk mode was not saved")
        self._sync_autostart(hold)

    def shutdown(self) -> None:
        """Leaves Super+Z able to start Nerd-Dock again."""
        if self.hold:
            self._portal.close()
            self._give_toggle_key(True)

    def _saved_hold(self) -> bool:
        try:
            return self._path.read_text().strip() == "hold"
        except (OSError, UnicodeError):
            return False  # nothing saved yet, or unreadable

    def _sync_autostart(self, hold: bool) -> None:
        """Follows the chosen mode, not a temporary fallback to toggle."""
        try:
            if hold:
                self._autostart.parent.mkdir(parents=True, exist_ok=True)
                self._autostart.write_text(AUTOSTART)
            else:
                self._autostart.unlink(missing_ok=True)
        except OSError:
            logger.exception("Start at login was not changed")

    def _switch(self, hold: bool) -> None:
        self._dictation.stop()
        self.hold = hold
        self.on_change()
        self._apply()

    def _apply(self) -> None:
        if not self.hold:
            self._portal.close()
            self._give_toggle_key(True)
        elif self._give_toggle_key(False):
            self._portal.bind(
                self._dictation.start, self._dictation.stop, self._refused
            )
        else:
            self._refused("Super+Z could not be taken from the GNOME shortcut.")

    def _give_toggle_key(self, enabled: bool) -> bool:
        try:
            self._set_toggle_key(enabled)
        except (OSError, subprocess.CalledProcessError):
            logger.exception("Could not change the GNOME shortcut")
            return False
        return True

    def _refused(self, reason: str) -> None:
        """Falls back to toggle for this run; the saved choice is kept."""
        logger.error("Hold to talk not available: %s", reason)
        self.on_error(f"Hold to talk is not available. {reason}")
        self._switch(False)
