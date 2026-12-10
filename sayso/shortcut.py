"""Binds Super+Z to SaySo's toggle action in GNOME. Run by ``sayso setup``.

Usage: ``python3 -m sayso.shortcut``. Safe to run repeatedly. Any other custom
shortcut holding the key is removed; its values are printed first.
"""

import ast
import os
import subprocess  # nosec B404
from collections.abc import Callable

from sayso.former_name import OLD_SHORTCUT_PATH

LIST_SCHEMA = "org.gnome.settings-daemon.plugins.media-keys"
ITEM_SCHEMA = f"{LIST_SCHEMA}.custom-keybinding"
OUR_PATH = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/sayso/"
BINDING = "<Super>z"
COMMAND = "gapplication action io.github.drusifer.SaySo toggle"


def run_gsettings(*args: str) -> str:
    """Runs gsettings on the host, even from inside a toolbox."""
    in_toolbox = os.path.exists("/run/.containerenv")
    command = ["flatpak-spawn", "--host"] if in_toolbox else []
    command += ["gsettings", *args]
    done = subprocess.run(command, check=True, capture_output=True, text=True)  # nosec
    return done.stdout.strip()


def _value(text: str):
    return ast.literal_eval(text.removeprefix("@as "))


def _remove_if_holding_key(path: str, gsettings: Callable[..., str]) -> bool:
    item = f"{ITEM_SCHEMA}:{path}"
    if _value(gsettings("get", item, "binding")) != BINDING:
        return False
    name = _value(gsettings("get", item, "name"))
    command = _value(gsettings("get", item, "command"))
    print(f"Removing the shortcut on Super+Z: name={name!r} command={command!r}")
    gsettings("reset-recursively", item)
    return True


def set_enabled(enabled: bool, gsettings: Callable[..., str] = run_gsettings) -> None:
    """Gives Super+Z to, or takes it from, the installed toggle shortcut.

    Hold-to-talk takes it, because this kind of shortcut never reports a release.
    A shortcut the user has moved to another key is left alone.
    """
    if OUR_PATH not in _value(gsettings("get", LIST_SCHEMA, "custom-keybindings")):
        return
    ours = f"{ITEM_SCHEMA}:{OUR_PATH}"
    old, new = ("", BINDING) if enabled else (BINDING, "")
    if _value(gsettings("get", ours, "binding")) == old:
        gsettings("set", ours, "binding", repr(new))


def install(gsettings: Callable[..., str] = run_gsettings) -> None:
    paths = _value(gsettings("get", LIST_SCHEMA, "custom-keybindings"))
    if OLD_SHORTCUT_PATH in paths:
        # Removed whatever its key: its command is gone, and hold mode unbinds it.
        print("Removing the old Nerd-Dock shortcut")
        gsettings("reset-recursively", f"{ITEM_SCHEMA}:{OLD_SHORTCUT_PATH}")
    kept = [
        p
        for p in paths
        if p == OUR_PATH
        or (p != OLD_SHORTCUT_PATH and not _remove_if_holding_key(p, gsettings))
    ]
    ours = f"{ITEM_SCHEMA}:{OUR_PATH}"
    for key, value in (("name", "SaySo"), ("command", COMMAND)):
        gsettings("set", ours, key, repr(value))
    gsettings("set", ours, "binding", repr(BINDING))
    wanted = kept if OUR_PATH in kept else [*kept, OUR_PATH]
    if wanted != paths:
        gsettings("set", LIST_SCHEMA, "custom-keybindings", repr(wanted))
    print(f"Super+Z now runs: {COMMAND}")


if __name__ == "__main__":
    install()
