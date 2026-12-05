"""Super+Z through the GlobalShortcuts portal, which reports press and release."""

import logging
from collections.abc import Callable

import gi

gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib

from nerd_dock import APP_ID

logger = logging.getLogger("nerd_dock.portal_shortcut")

BUS_NAME = "org.freedesktop.portal.Desktop"
PATH = "/org/freedesktop/portal/desktop"
SHORTCUTS = "org.freedesktop.portal.GlobalShortcuts"
TRIGGER = "LOGO+z"
# GNOME drops the custom shortcut on the same key a moment after we clear it.
SETTLE_MS = 500


def _connect() -> Gio.DBusConnection:
    """A connection of our own: Register must be the first portal call on it."""
    address = Gio.dbus_address_get_for_bus_sync(Gio.BusType.SESSION, None)
    flags = (
        Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
        | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION
    )
    bus = Gio.DBusConnection.new_for_address_sync(address, flags, None, None)
    bus.call_sync(
        BUS_NAME,
        PATH,
        "org.freedesktop.host.portal.Registry",
        "Register",
        GLib.Variant("(sa{sv})", (APP_ID, {})),
        None,
        Gio.DBusCallFlags.NONE,
        -1,
        None,
    )
    return bus


class PortalShortcut:
    """One portal session while bound. Key repeat is reported as one press."""

    def __init__(self, connect: Callable[[], object] = _connect) -> None:
        self._connect = connect
        self._bus = None
        self._session: str | None = None
        self._subscriptions: list[int] = []
        self._attempt = 0  # answers to an earlier or closed bind are ignored
        self._held = False
        self._callbacks: tuple = ()

    def bind(
        self,
        on_press: Callable[[], None],
        on_release: Callable[[], None],
        on_failed: Callable[[str], None],
    ) -> None:
        self.close()
        self._callbacks = (on_press, on_release, on_failed)
        GLib.timeout_add(SETTLE_MS, self._create_session, self._attempt)

    def close(self) -> None:
        """Releases the key."""
        self._attempt += 1
        self._held = False
        for number in self._subscriptions:
            self._bus.signal_unsubscribe(number)
        self._subscriptions = []
        if self._session:
            self._close_session(self._session)
            self._session = None

    def _close_session(self, session: str) -> None:
        """Waits, so the key is free before it is given back to GNOME."""
        try:
            self._bus.call_sync(
                BUS_NAME,
                session,
                "org.freedesktop.portal.Session",
                "Close",
                None,
                None,
                Gio.DBusCallFlags.NONE,
                1000,
                None,
            )
        except GLib.Error as error:
            logger.warning("The shortcut session was not closed: %s", error.message)

    def key_up(self) -> None:
        """Super or z came up while typing into a field.

        GNOME sends no Deactivated when Super is let go before z.
        """
        if self._held:
            logger.info("Hold shortcut released: seen by the input method")
            self._held = False
            self._callbacks[1]()

    def _create_session(self, attempt: int) -> bool:
        if attempt != self._attempt:
            return False
        try:
            self._bus = self._bus or self._connect()
            token = f"nerd_dock_{attempt}"
            options = {
                "handle_token": GLib.Variant("s", token),
                "session_handle_token": GLib.Variant("s", token),
            }
            self._request(
                "CreateSession", GLib.Variant("(a{sv})", (options,)), token, self._bind
            )
        except GLib.Error as error:
            self._fail(error.message)
        return False  # run once

    def _bind(self, results: dict) -> None:
        self._session = results["session_handle"]
        for member in ("Activated", "Deactivated"):
            self._subscribe(SHORTCUTS, member, PATH, self._key)
        self._subscribe(
            "org.freedesktop.portal.Session", "Closed", self._session, self._closed
        )
        self._watch_portal()
        shortcut = {
            "description": GLib.Variant("s", "Hold to dictate"),
            "preferred_trigger": GLib.Variant("s", TRIGGER),
        }
        token = f"nerd_dock_bind_{self._attempt}"
        options = {"handle_token": GLib.Variant("s", token)}
        arguments = GLib.Variant(
            "(oa(sa{sv})sa{sv})", (self._session, [("hold", shortcut)], "", options)
        )
        self._request("BindShortcuts", arguments, token, self._bound)

    def _watch_portal(self) -> None:
        """A portal that restarts sends no Closed, and no release either."""
        self._subscriptions.append(
            self._bus.signal_subscribe(
                "org.freedesktop.DBus",
                "org.freedesktop.DBus",
                "NameOwnerChanged",
                "/org/freedesktop/DBus",
                BUS_NAME,
                Gio.DBusSignalFlags.NONE,
                self._closed,
            )
        )

    def _bound(self, results: dict) -> None:
        if not results.get("shortcuts"):
            self._fail("GNOME did not assign the shortcut.")
        else:
            logger.info("Hold to talk bound through the portal")

    def _request(
        self, method: str, arguments: GLib.Variant, token: str, done: Callable
    ) -> None:
        """Calls a portal method; its answer arrives later as a Response signal."""
        sender = self._bus.get_unique_name()[1:].replace(".", "_")
        attempt = self._attempt

        def respond(*signal) -> None:
            code, results = signal[-1].unpack()
            if attempt != self._attempt:
                return
            if code:
                self._fail("The shortcut request was declined.")
            else:
                done(results)

        self._subscribe(
            "org.freedesktop.portal.Request",
            "Response",
            f"{PATH}/request/{sender}/{token}",
            respond,
        )
        self._call(method, arguments)

    def _subscribe(
        self, interface: str, member: str, path: str, callback: Callable
    ) -> None:
        self._subscriptions.append(
            self._bus.signal_subscribe(
                BUS_NAME,
                interface,
                member,
                path,
                None,
                Gio.DBusSignalFlags.NONE,
                callback,
            )
        )

    def _call(self, method: str, arguments: GLib.Variant) -> None:
        attempt = self._attempt

        def called(bus, result) -> None:
            try:
                bus.call_finish(result)
            except GLib.Error as error:
                if attempt == self._attempt:
                    self._fail(error.message)

        self._bus.call(
            BUS_NAME,
            PATH,
            SHORTCUTS,
            method,
            arguments,
            None,
            Gio.DBusCallFlags.NONE,
            -1,
            None,
            called,
        )

    def _key(self, *signal) -> None:
        member, session = signal[4], signal[-1].unpack()[0]
        pressed = member == "Activated"
        if session != self._session or pressed == self._held:
            return
        self._held = pressed
        logger.info("Hold shortcut %s", "pressed" if pressed else "released")
        self._callbacks[0 if pressed else 1]()

    def _closed(self, *_signal) -> None:
        self._session = None
        self._fail("GNOME closed the shortcut session.")

    def _fail(self, reason: str) -> None:
        on_release, on_failed = self._callbacks[1:]
        self.close()
        on_release()
        on_failed(reason)
