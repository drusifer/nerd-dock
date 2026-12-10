"""``sayso setup``: what a desktop needs that installing a package cannot do.

Writes the desktop entry, icon and D-Bus service for the installed executable and
binds Super+Z. Safe to run again. No GTK imports.
"""

import os
import shutil
import subprocess  # nosec B404
import sys
from collections.abc import Callable
from importlib import resources
from pathlib import Path

from sayso import APP_ID, former_name, shortcut

DATA = resources.files("sayso") / "data"
# Data file, and where it goes under the user's data directory.
FILES = (
    (f"{APP_ID}.desktop", "applications"),
    (f"{APP_ID}.svg", "icons/hicolor/scalable/apps"),
    (f"{APP_ID}.service", "dbus-1/services"),
)
PLACEHOLDER = "@EXEC@"
UNQUOTABLE = '"\\$`%\n'  # cannot be written plainly in an Exec line


def installed_executable(argv0: str | None = None) -> str | None:
    """The ``sayso`` command being run, else the one on PATH.

    Symlinks are kept: pipx's link survives an upgrade.
    """
    argv0 = sys.argv[0] if argv0 is None else argv0
    if os.path.basename(argv0) == "sayso" and os.path.isfile(argv0):
        return os.path.abspath(argv0)
    return shutil.which("sayso")


def _exec_word(path: str) -> str | None:
    if any(c in UNQUOTABLE for c in path):
        return None
    return f'"{path}"' if any(c in " '<>~|&;*?#()" for c in path) else path


def _reload_dbus() -> None:
    """Makes the session bus see the new service now, not at the next login."""
    command = [
        "gdbus",
        "call",
        "--session",
        "--dest",
        "org.freedesktop.DBus",
        "--object-path",
        "/org/freedesktop/DBus",
        "--method",
        "org.freedesktop.DBus.ReloadConfig",
    ]
    try:
        subprocess.run(command, check=True, capture_output=True)  # nosec
    except (OSError, subprocess.CalledProcessError):
        print("D-Bus was not reloaded: log out and in once.")


def _install_files(data_home: Path, command: str) -> None:
    for name, folder in FILES:
        target = data_home / folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        text = (DATA / name).read_text(encoding="utf-8")
        target.write_text(text.replace(PLACEHOLDER, command), encoding="utf-8")
        print(f"Wrote {target}")


def _remove_former(data_home: Path) -> None:
    removed = former_name.remove_files(data_home)
    for path in removed:
        print(f"Removed {path} (Nerd-Dock, this app's old name)")
    if removed:
        print(
            "Quit Nerd-Dock if it is running, and remove its package with "
            f"'pipx uninstall {former_name.OLD_NAME}'."
        )


def run(
    data_home: Path | None = None,
    executable: str | None = None,
    gsettings: Callable[..., str] = shortcut.run_gsettings,
    reload: Callable[[], None] = _reload_dbus,
) -> int:
    """Installs the desktop parts, saying what changed. Returns the exit status."""
    executable = executable or installed_executable()
    command = _exec_word(executable) if executable else None
    if not command:
        print(
            "No usable sayso executable. Install with "
            "'pipx install sayso --system-site-packages' and run 'sayso setup'."
        )
        return 1
    data_home = data_home or Path(
        os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    )
    try:
        _install_files(data_home, command)
        _remove_former(data_home)
    except OSError as e:
        print(f"Not installed: {e}")
        return 1
    reload()
    print("Binding Super+Z: any other custom shortcut on Super+Z is removed.")
    try:
        shortcut.install(gsettings)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"Super+Z was not bound ({e}). It needs a GNOME session.")
        return 1
    return 0
