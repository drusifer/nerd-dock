"""What is left from when SaySo was called Nerd-Dock.

Settings are copied to the new place; the old ones are never moved or deleted.
``sayso setup`` takes the old app off the desktop, so the two do not coexist.
No GTK imports.
"""

import logging
import os
import shutil
import tempfile
from pathlib import Path

logger = logging.getLogger("sayso.former_name")

OLD_APP_ID = "io.github.drusifer.NerdDock"
OLD_NAME = "nerd-dock"  # command, distribution and settings directory
NEW_NAME = "sayso"
OLD_SHORTCUT_PATH = (
    f"/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/{OLD_NAME}/"
)
OLD_FILES = (
    f"applications/{OLD_APP_ID}.desktop",
    f"icons/hicolor/scalable/apps/{OLD_APP_ID}.svg",
    f"dbus-1/services/{OLD_APP_ID}.service",
)


def config_roots() -> list[Path]:
    """Where settings live: ``~/.config``, and ``XDG_CONFIG_HOME`` if it differs."""
    default = Path.home() / ".config"
    xdg = Path(os.environ.get("XDG_CONFIG_HOME") or default)
    return list(dict.fromkeys((default, xdg)))


def copy_config(roots: list[Path] | None = None) -> None:
    """Gives SaySo the old settings, once: only while it has none of its own."""
    for root in config_roots() if roots is None else roots:
        old, new = root / OLD_NAME, root / NEW_NAME
        if os.path.lexists(new) or not old.is_dir():
            continue
        try:
            _copy_whole(old, new)
        except OSError as e:
            logger.warning("Settings not copied from %s: %s", old, e)
        else:
            logger.info("Settings copied from %s to %s", old, new)


def _copy_whole(old: Path, new: Path) -> None:
    """All or nothing: a half copy would never be completed.

    Built in a private directory, so no key file is readable by others on the way.
    Modes are kept.
    """
    staging = Path(tempfile.mkdtemp(dir=new.parent, prefix=f".{NEW_NAME}-"))
    try:
        shutil.copytree(old, staging, symlinks=True, dirs_exist_ok=True)
        staging.rename(new)
    finally:
        shutil.rmtree(staging, ignore_errors=True)  # gone already after the rename


def remove_files(data_home: Path) -> list[Path]:
    """Removes the old desktop entry, icon and D-Bus service; returns those found."""
    found = [data_home / name for name in OLD_FILES]
    found = [path for path in found if path.is_file() or path.is_symlink()]
    for path in found:
        path.unlink()
    return found
