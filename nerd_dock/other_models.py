"""A one-shot, tool-less Claude CLI call.

Uses the owner's own CLI sign-in. Text goes through stdin, never arguments.
"""

import contextlib
import os
import select
import shutil
import signal
import subprocess  # nosec B404
import tempfile
import threading
import time
from pathlib import Path

from nerd_dock.cleanup import (
    MAX_CLI_BYTES,
    MAX_INPUT_CHARS,
    CleanupError,
    instructions,
    request_text,
    validated_text,
)
from nerd_dock.prompt_command import CLEANUP, PROMPT, Mode, validate_mode

TIMEOUT = 30.0
# Fastest measured on this setup (2026-12-03): Sonnet beat Haiku.
CLAUDE_MODEL = "sonnet"


class _OutputOverflowError(Exception):
    """Child stdout exceeded the bounded byte cap."""


def _signal_group(process: subprocess.Popen) -> None:
    with contextlib.suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)


def _executable() -> str | None:
    return shutil.which("claude") or shutil.which(
        str(Path.home() / ".local" / "bin" / "claude")
    )


def _write_chunk(stdin, payload: bytes, offset: int) -> tuple[int, bool]:
    try:
        offset += os.write(stdin.fileno(), payload[offset : offset + 4096])
    except BlockingIOError:
        return offset, True
    except BrokenPipeError:
        stdin.close()
        return offset, False
    if offset >= len(payload):
        stdin.close()
        return offset, False
    return offset, True


def _read_chunk(stdout, output: bytearray, max_bytes: int) -> bool:
    try:
        chunk = os.read(stdout.fileno(), 65_536)
    except BlockingIOError:
        return True
    if not chunk:
        stdout.close()
        return False
    output.extend(chunk)
    if len(output) > max_bytes:
        raise _OutputOverflowError
    return True


def _communicate_bounded(
    process: subprocess.Popen,
    payload: bytes,
    deadline: float,
    max_bytes: int,
) -> bytes:
    stdin, stdout = process.stdin, process.stdout
    os.set_blocking(stdin.fileno(), False)
    os.set_blocking(stdout.fileno(), False)
    offset = 0
    output = bytearray()
    stdin_open = bool(payload)
    if not stdin_open:
        stdin.close()
    stdout_open = True
    while stdin_open or stdout_open:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired(process.args, 0)
        readable, writable, _ = select.select(
            [stdout] if stdout_open else [],
            [stdin] if stdin_open else [],
            [],
            remaining,
        )
        if writable:
            offset, stdin_open = _write_chunk(stdin, payload, offset)
        if readable:
            stdout_open = _read_chunk(stdout, output, max_bytes)
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise subprocess.TimeoutExpired(process.args, 0)
    process.wait(timeout=remaining)
    return bytes(output)


class ClaudeCleaner:
    """Run the CLI in an empty temporary directory, one process per passage."""

    name = "Claude"

    def __init__(self, timeout: float = TIMEOUT) -> None:
        self.timeout = timeout
        self._lock = threading.Lock()
        self._processes: set[subprocess.Popen] = set()
        self._cancelled = False

    @property
    def available(self) -> bool:
        return _executable() is not None

    def prepare(self) -> None:
        """Nothing stays warm: each passage starts its own process."""

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validate_mode(mode)
        executable = _executable()
        if not executable:
            raise CleanupError("claude is not installed.")
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        prompt_body = request_text(text, context, mode)
        arguments = self._arguments(mode)
        with tempfile.TemporaryDirectory(prefix="nerd-dock-compare-") as directory:
            output = self._run([executable, *arguments], prompt_body, directory, mode)
        return validated_text(output, mode)

    @staticmethod
    def _arguments(mode: Mode = CLEANUP) -> list[str]:
        return [
            "-p",
            "--safe-mode",
            "--permission-prompts",
            "none",
            "--tools",
            "",
            "--strict-mcp-config",
            "--setting-sources",
            "",
            "--no-session-persistence",
            "--disable-slash-commands",
            "--model",
            CLAUDE_MODEL,
            "--system-prompt",
            instructions(mode),
        ]

    def _run(self, command: list[str], prompt: str, directory: str, mode: Mode) -> str:
        label = "Prompt" if mode == PROMPT else "Cleanup"
        with self._lock:
            if self._cancelled:
                raise CleanupError("Cancelled.")
            process = subprocess.Popen(  # nosec B603
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                cwd=directory,
                start_new_session=True,
            )
            self._processes.add(process)
        try:
            raw = _communicate_bounded(
                process,
                prompt.encode("utf-8"),
                time.monotonic() + self.timeout,
                MAX_CLI_BYTES,
            )
        except _OutputOverflowError:
            _signal_group(process)
            process.wait()
            raise CleanupError(f"{label} response was too large.") from None
        except subprocess.TimeoutExpired:
            _signal_group(process)
            process.wait()
            raise CleanupError("Timed out.") from None
        finally:
            for stream in (process.stdin, process.stdout):
                if stream is not None:
                    with contextlib.suppress(OSError):
                        stream.close()
            with self._lock:
                self._processes.discard(process)
        if self._cancelled:
            raise CleanupError("Cancelled.")
        if process.returncode:
            raise CleanupError("Claude failed. Check its sign-in or usage limit.")
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            raise CleanupError(f"{label} returned an invalid response.") from None

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            for process in self._processes:
                _signal_group(process)
