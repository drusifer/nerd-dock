"""Bounded JSON-RPC transport with no filesystem, terminal or permission grants."""

import json
import os
import select
import time
from collections.abc import Callable


class AcpError(Exception):
    """A sanitized protocol failure; never include a received payload."""


def remaining(deadline: float) -> float:
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise AcpError("Cleanup timed out; your original text was kept.")
    return seconds


class AcpConnection:
    """One serialized ACP stream; calls must share a single worker lock."""

    def __init__(self, process, maximum_bytes: int) -> None:
        self.process = process
        self.maximum_bytes = maximum_bytes
        self._buffer = bytearray()
        self._identifier = 0
        os.set_blocking(process.stdin.fileno(), False)
        os.set_blocking(process.stdout.fileno(), False)

    def _send(self, message: dict, deadline: float) -> None:
        payload = json.dumps(message, ensure_ascii=False).encode("utf-8") + b"\n"
        offset = 0
        while offset < len(payload):
            if not select.select([], [self.process.stdin], [], remaining(deadline))[1]:
                continue
            try:
                offset += os.write(
                    self.process.stdin.fileno(), payload[offset : offset + 4096]
                )
            except BlockingIOError:
                continue
            except OSError:
                raise AcpError(
                    "Cleanup connection closed; original text kept."
                ) from None

    def _line(self, deadline: float) -> bytes:
        while b"\n" not in self._buffer:
            if not select.select([self.process.stdout], [], [], remaining(deadline))[0]:
                continue
            chunk = os.read(self.process.stdout.fileno(), 65_536)
            if not chunk:
                raise AcpError("Cleanup connection closed; original text kept.")
            self._buffer.extend(chunk)
            if len(self._buffer) > self.maximum_bytes:
                raise AcpError("Cleanup response was too large.")
        line, _, rest = self._buffer.partition(b"\n")
        self._buffer = bytearray(rest)
        return bytes(line)

    def send_notification(self, method: str, deadline: float) -> None:
        self._send({"jsonrpc": "2.0", "method": method}, deadline)

    def read(self, deadline: float) -> dict:
        """The next message, for servers that report completion by notification."""
        try:
            message = json.loads(self._line(deadline))
        except (ValueError, UnicodeError):
            raise AcpError("Cleanup returned an invalid response.") from None
        if not isinstance(message, dict):
            raise AcpError("Cleanup returned an invalid response.")
        if "method" in message and "id" in message:
            self._deny(message, deadline)
        return message

    def _deny(self, message: dict, deadline: float) -> None:
        if message["method"] == "session/request_permission":
            response = {"result": {"outcome": {"outcome": "cancelled"}}}
        else:
            response = {"error": {"code": -32601, "message": "Unavailable"}}
        self._send({"jsonrpc": "2.0", "id": message["id"], **response}, deadline)

    def call(
        self,
        method: str,
        params: dict,
        deadline: float,
        notify: Callable[[dict], None] = lambda _message: None,
    ) -> dict:
        self._identifier += 1
        identifier = self._identifier
        self._send(
            {"jsonrpc": "2.0", "id": identifier, "method": method, "params": params},
            deadline,
        )
        size = 0
        while True:
            raw = self._line(deadline)
            size += len(raw)
            if size > self.maximum_bytes:
                raise AcpError("Cleanup response was too large.")
            try:
                message = json.loads(raw)
            except (ValueError, UnicodeError):
                raise AcpError("Cleanup returned an invalid response.") from None
            if not isinstance(message, dict):
                raise AcpError("Cleanup returned an invalid response.")
            if "method" in message:
                notify(message)
                if "id" in message:
                    self._deny(message, deadline)
            elif type(message.get("id")) is int and message["id"] == identifier:
                return self._response(message)

    @staticmethod
    def _response(message: dict) -> dict:
        if "error" in message:
            raise AcpError("Cleanup failed; check agy sign-in and model access.")
        result = message.get("result")
        if not isinstance(result, dict):
            raise AcpError("Cleanup returned an invalid response.")
        return result

    def close(self) -> None:
        self.process.stdin.close()
        self.process.stdout.close()
