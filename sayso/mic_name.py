"""The name of the system's default microphone, which capture uses. No GTK imports."""

import os
import shutil
import subprocess  # nosec B404
import threading


def _pactl(*arguments: str) -> str:
    executable = shutil.which("pactl")
    if not executable:
        return ""
    return subprocess.run(  # nosec B603
        [executable, *arguments],
        capture_output=True,
        text=True,
        timeout=3,
        check=True,
        env={**os.environ, "LC_ALL": "C"},  # untranslated field names
    ).stdout


def default_mic(pactl=_pactl) -> str:
    """The description shown in system settings; empty if it cannot be read."""
    try:
        wanted = pactl("get-default-source").strip()
        found = False
        for line in pactl("list", "sources").splitlines():
            key, _, value = line.strip().partition(": ")
            if key == "Name":
                found = value == wanted
            elif key == "Description" and found:
                return value
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return ""
    return ""


class MicName:
    """Looks the name up off the GTK thread; read .name whenever convenient."""

    def __init__(self, lookup=default_mic) -> None:
        self._lookup = lookup
        self._thread: threading.Thread | None = None
        self.name = ""

    def refresh(self) -> None:
        if self._thread and self._thread.is_alive():
            return

        def work() -> None:
            self.name = self._lookup()

        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()
