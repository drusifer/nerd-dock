"""One API client, built on first use from the owner's key and closed on Quit."""

import contextlib
import importlib.util
import os
import threading

from nerd_dock.cleanup import CleanupError
from nerd_dock.stt_stream import load_api_key


class KeyedClient:
    """Subclasses name their package and key variable, and build the client."""

    package: str
    key_var: str

    def __init__(self, key_file: str, timeout: float) -> None:
        self.key_file = key_file
        self.timeout = timeout
        self._lock = threading.Lock()
        self._client = None
        self._cancelled = False

    def _create(self, key: str):
        raise NotImplementedError

    def _key(self) -> str | None:
        return os.environ.get(self.key_var) or load_api_key(self.key_file, self.key_var)

    @property
    def available(self) -> bool:
        return importlib.util.find_spec(self.package) is not None and bool(self._key())

    def prepare(self) -> None:
        """The first import is slow, so do it off the GTK thread."""
        threading.Thread(target=self._warm, daemon=True).start()

    def _warm(self) -> None:
        with contextlib.suppress(Exception):  # the first request reports the reason
            self._connect()

    def _connect(self):
        with self._lock:
            if self._cancelled:
                raise CleanupError("Cancelled.")
            if self._client is None:
                key = self._key()
                if not key:
                    raise CleanupError(f"No {self.key_var} in {self.key_file}.")
                self._client = self._create(key)
            return self._client

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            client, self._client = self._client, None
        if client is not None:
            client.close()
