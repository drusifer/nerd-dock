"""A one-shot, tool-less Claude CLI call.

Uses the owner's own CLI sign-in. Text goes through stdin, never arguments.
"""

import contextlib
import os
import shutil
import signal
import subprocess  # nosec B404
import tempfile
import threading
from pathlib import Path

from nerd_dock.cleanup import (
    MAX_INPUT_CHARS,
    CleanupError,
    instructions,
    request_text,
    validated_text,
)

TIMEOUT = 30.0
# Fastest measured on this setup (2026-12-03): Sonnet beat Haiku.
CLAUDE_MODEL = "sonnet"


def _signal_group(process: subprocess.Popen) -> None:
    with contextlib.suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)


def _executable() -> str | None:
    return shutil.which("claude") or shutil.which(
        str(Path.home() / ".local" / "bin" / "claude")
    )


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

    def clean(self, text: str, context: str = "") -> str:
        executable = _executable()
        if not executable:
            raise CleanupError("claude is not installed.")
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        with tempfile.TemporaryDirectory(prefix="nerd-dock-compare-") as directory:
            output = self._run(
                [executable, *self._arguments()],
                request_text(text, context),
                directory,
            )
        return validated_text(output)

    @staticmethod
    def _arguments() -> list[str]:
        return [
            "-p",
            "--safe-mode",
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
            instructions(),
        ]

    def _run(self, command: list[str], prompt: str, directory: str) -> str:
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
                encoding="utf-8",
            )
            self._processes.add(process)
        try:
            output, _ = process.communicate(prompt, timeout=self.timeout)
        except subprocess.TimeoutExpired:
            _signal_group(process)
            process.wait()
            raise CleanupError("Timed out.") from None
        finally:
            with self._lock:
                self._processes.discard(process)
        if process.returncode:
            raise CleanupError("Claude failed. Check its sign-in or usage limit.")
        return output

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            for process in self._processes:
                _signal_group(process)
