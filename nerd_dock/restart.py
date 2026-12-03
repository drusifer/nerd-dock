"""Release the old single-instance app before installing and launching new code."""

import sys
import time

from gi.repository import Gio, GLib

from nerd_dock import APP_ID

APP_PATH = "/" + APP_ID.replace(".", "/")


def _owned(bus) -> bool:
    result = bus.call_sync(
        "org.freedesktop.DBus",
        "/org/freedesktop/DBus",
        "org.freedesktop.DBus",
        "NameHasOwner",
        GLib.Variant("(s)", (APP_ID,)),
        None,
        Gio.DBusCallFlags.NONE,
        1000,
        None,
    )
    return result.unpack()[0]


def stop_running(bus=None, timeout: float = 5.0) -> None:
    """Ask the existing owner to Quit, without D-Bus activating an absent app."""
    bus = bus or Gio.bus_get_sync(Gio.BusType.SESSION, None)
    if not _owned(bus):
        return
    try:
        bus.call_sync(
            APP_ID,
            APP_PATH,
            "org.gtk.Actions",
            "Activate",
            GLib.Variant("(sava{sv})", ("quit", [], {})),
            None,
            Gio.DBusCallFlags.NO_AUTO_START,
            1000,
            None,
        )
    except GLib.Error:
        if not _owned(bus):
            return  # The old owner exited between the check and Quit.
        raise
    deadline = time.monotonic() + timeout
    while _owned(bus):
        if time.monotonic() >= deadline:
            raise TimeoutError("Nerd-Dock did not finish shutting down.")
        time.sleep(0.05)


def main() -> int:
    try:
        stop_running()
    except (GLib.Error, TimeoutError):
        print(
            "Nerd-Dock could not shut down. Quit it before running make run again.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
