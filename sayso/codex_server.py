"""A warm, tool-less `codex app-server`, with a fresh conversation per passage.

Uses the owner's own Codex sign-in. Text goes through stdin; threads are ephemeral.
"""

import contextlib
import json
import os
import shutil
import signal
import subprocess  # nosec B404
import tempfile
import threading
import time
from pathlib import Path

from sayso import model_names
from sayso.acp_transport import AcpConnection, AcpError
from sayso.cleanup import (
    MAX_INPUT_CHARS,
    CleanupError,
    instructions,
    request_text,
    validated_text,
)
from sayso.voice_command import CLEANUP, Mode, validate_mode

EFFORT = "low"
TIMEOUT = 30.0
MAX_BYTES = 2_000_000
MAX_THREADS = 32
# Everything that could run, read, browse or call out.
DISABLED = (
    "shell_tool",
    "unified_exec",
    "apps",
    "plugins",
    "browser_use",
    "computer_use",
    "image_generation",
    "multi_agent",
    "hooks",
    "goals",
    "view_image",
    "sleep_tool",
    "remote_plugin",
    "browser_use_external",
    "in_app_browser",
    "in_app_local_automation",
    "skill_mcp_dependency_install",
    "tool_call_mcp_elicitation",
)
# Config overrides block inherited instructions, AGENTS.md, and history.
CONFIG_OVERRIDES = (
    'web_search="disabled"',
    'developer_instructions=""',
    "project_doc_max_bytes=0",
    'history.persistence="none"',
    "include_environment_context=false",
    "include_apps_instructions=false",
    "include_permissions_instructions=false",
    "include_collaboration_mode_instructions=false",
)
# Any other item means the model tried to do something besides answer.
TEXT_ITEMS = ("userMessage", "agentMessage", "reasoning")
FAILED = "Codex failed. Check its sign-in or usage limit."


def _configured_servers() -> list[str]:
    """Names of the owner's MCP servers, so each can be switched off."""
    import tomllib

    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    try:
        with open(home / "config.toml", "rb") as config:
            return list(tomllib.load(config).get("mcp_servers", {}))
    except FileNotFoundError:
        return []


def server_arguments() -> list[str]:
    arguments = ["app-server"]
    for override in CONFIG_OVERRIDES:
        arguments += ["-c", override]
    for name in _configured_servers():
        if not name.replace("-", "").replace("_", "").isalnum():
            raise CleanupError("A Codex tool server could not be switched off.")
        arguments += ["-c", f"mcp_servers.{name}.enabled=false"]
    for feature in DISABLED:
        arguments += ["--disable", feature]
    return arguments


def _executable() -> str | None:
    return shutil.which("codex") or shutil.which(
        str(Path.home() / ".local" / "bin" / "codex")
    )


class CodexCleaner:
    """One process and one request at a time; any failure starts a new process."""

    name = "Codex"

    def __init__(self, timeout: float = TIMEOUT) -> None:
        self.timeout = timeout
        self._lock = threading.Lock()  # guards the process handle and cancel
        self._io_lock = threading.Lock()
        self._cancelled = False
        self._process: subprocess.Popen | None = None
        self._connection: AcpConnection | None = None
        self._directory: tempfile.TemporaryDirectory | None = None
        self._threads = 0

    @property
    def available(self) -> bool:
        return _executable() is not None

    def prepare(self) -> None:
        """Nonblocking warm-up; no model call."""

        def warm() -> None:
            with self._io_lock:
                try:
                    self._start(time.monotonic() + self.timeout)
                except Exception:
                    self._reset()  # the next passage reports the reason

        threading.Thread(target=warm, daemon=True).start()

    def _start(self, deadline: float) -> None:
        if self._process is not None:
            return
        executable = _executable()
        if not executable:
            raise CleanupError("codex is not installed.")
        self._directory = tempfile.TemporaryDirectory(prefix="sayso-codex-")
        command = [executable, *server_arguments()]
        with self._lock:
            if self._cancelled:
                raise CleanupError("Cancelled.")
            self._process = subprocess.Popen(  # nosec B603
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                cwd=self._directory.name,
                start_new_session=True,
            )
        self._connection = AcpConnection(self._process, MAX_BYTES)
        client = {"name": "sayso", "version": "1"}
        self._connection.call("initialize", {"clientInfo": client}, deadline)
        self._connection.send_notification("initialized", deadline)

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validate_mode(mode)
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        prompt_body = request_text(text, context, mode)
        system_prompt = instructions(mode)
        deadline = time.monotonic() + self.timeout
        if not self._io_lock.acquire(timeout=max(0.0, deadline - time.monotonic())):
            raise CleanupError("Codex timed out.")
        try:
            if self._threads >= MAX_THREADS:
                self._reset()
            self._start(deadline)
            raw = self._ask(prompt_body, system_prompt, deadline)
            return validated_text(raw, mode)
        except (AcpError, OSError, KeyError, TypeError, ImportError, ValueError):
            self._reset()
            raise CleanupError(FAILED) from None
        except CleanupError:
            self._reset()
            raise
        finally:
            self._io_lock.release()

    def _ask(self, request: str, system_prompt: str, deadline: float) -> str:
        self._threads += 1
        thread = self._connection.call(
            "thread/start",
            {
                "cwd": self._directory.name,
                "model": model_names.current("Codex"),
                "ephemeral": True,
                "sandbox": "read-only",
                "approvalPolicy": "never",
                "approvalsReviewer": "user",
                "baseInstructions": system_prompt,
                "developerInstructions": "",
            },
            deadline,
        )
        thread_id = thread["thread"]["id"]
        messages: list[dict] = []
        self._connection.call(
            "turn/start",
            {
                "threadId": thread_id,
                "effort": EFFORT,
                "input": [{"type": "text", "text": request}],
            },
            deadline,
            messages.append,  # events can arrive before the response
        )
        return self._collect(thread_id, messages, deadline)

    def _collect(self, thread_id: str, messages: list[dict], deadline: float) -> str:
        answer = ""
        total_bytes = 0
        while True:
            message = messages.pop(0) if messages else self._connection.read(deadline)
            total_bytes += len(json.dumps(message, ensure_ascii=False).encode("utf-8"))
            if total_bytes > MAX_BYTES:
                raise CleanupError("Codex response was too large.")
            if "id" in message:
                raise CleanupError("Codex attempted an action.")
            params = message.get("params", {})
            if not isinstance(params, dict) or params.get("threadId") != thread_id:
                continue
            method = message.get("method")
            if method in ("item/started", "item/completed"):
                answer = self._read_item(method, params["item"], answer)
            elif method == "turn/completed":
                if params["turn"]["status"] != "completed":
                    raise CleanupError(FAILED)
                return answer

    @staticmethod
    def _read_item(method: str, item: dict, answer: str) -> str:
        if item["type"] not in TEXT_ITEMS:
            raise CleanupError("Codex attempted an action.")
        if method == "item/completed" and item["type"] == "agentMessage":
            return item["text"]
        return answer

    def _reset(self) -> None:
        with self._lock:
            process, self._process = self._process, None
        if process is not None:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            if self._connection is not None:
                self._connection.close()
        self._connection = None
        self._threads = 0
        if self._directory is not None:
            with contextlib.suppress(OSError):
                self._directory.cleanup()
            self._directory = None

    def cancel(self) -> None:
        """Quit: stop the server without waiting for a request in flight."""
        with self._lock:
            self._cancelled = True
            if self._process is not None:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(self._process.pid, signal.SIGKILL)
