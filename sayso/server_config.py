"""Which speech server SaySo talks to, and with which key.

Both come from ``CONFIG_FILE``. Setups from before it existed have only
``LEGACY_FILE`` (a key), which keeps meaning the server they were built for; without
that file there is no built-in server. The key travels in a request header, never in
the address, and no message here repeats either value.
"""

import os
from dataclasses import dataclass
from urllib.parse import urlsplit

from sayso.env_file import read_value

CONFIG_FILE = "~/.config/sayso/stt.env"
LEGACY_FILE = "~/.config/pi-patch/stt.env"
LEGACY_URL = "http://superman.pi-patch.lan:8001"
URL_VAR = "STT_SERVER_URL"
KEY_VAR = "STT_API_KEY"
SCHEMES = ("http://", "https://", "ws://", "wss://")


@dataclass(frozen=True)
class Server:
    url: str  # empty when there is none to use
    api_key: str | None
    problem: str | None  # why dictation cannot start, for the user


def load(config_file: str | None = None, legacy_file: str | None = None) -> Server:
    """Read anew for each dictation, so a corrected file needs no restart."""
    config_file = config_file or CONFIG_FILE
    legacy_file = legacy_file or LEGACY_FILE
    url = read_value(config_file, URL_VAR)
    key = read_value(config_file, KEY_VAR)
    if os.path.isfile(os.path.expanduser(legacy_file)):
        url = url or LEGACY_URL
        # The old key belongs to the old server: it is sent nowhere else.
        if not key and url.rstrip("/") == LEGACY_URL:
            key = read_value(legacy_file, KEY_VAR)
    missing = [name for name, value in ((URL_VAR, url), (KEY_VAR, key)) if not value]
    if url and not _usable(url):
        return Server(
            "",
            key,
            f"{URL_VAR} in {config_file} must be an http:// or https:// address "
            "without a user name or password.",
        )
    if missing:
        problem = f"Speech server not set up. Add {' and '.join(missing)} to "
        return Server(url or "", key, f"{problem}{config_file}.")
    return Server(url, key, None)


def _usable(url: str) -> bool:
    """A server address with a host and no credentials, which would be logged."""
    if not url.startswith(SCHEMES):
        return False
    try:
        parts = urlsplit(url)
        _ = parts.port  # raises on a port that is not a number
    except ValueError:
        return False
    return bool(parts.hostname) and "@" not in parts.netloc
