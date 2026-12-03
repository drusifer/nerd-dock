"""The desktop's own sounds, one per status, with bounded, asynchronous playback."""

import contextlib
import shutil
import subprocess  # nosec B404
import threading
from collections import deque
from pathlib import Path

READY = "ready"
CLOSED = "closed"
CLEANUP = "cleanup"
FAILED = "failed"


def _system(name: str) -> tuple[Path, ...]:
    """A system sound; inside a toolbox the host's copy is under /run/host."""
    return tuple(
        Path(root) / name
        for root in ("/usr/share/sounds", "/run/host/usr/share/sounds")
    )


# One sound per status, so it can be told by ear while looking at the text field.
CUE_PATHS = {
    READY: _system("freedesktop/stereo/network-connectivity-established.oga"),
    CLOSED: _system("freedesktop/stereo/network-connectivity-lost.oga"),
    CLEANUP: _system("freedesktop/stereo/audio-volume-change.oga"),
    FAILED: _system("freedesktop/stereo/window-attention.oga"),
}


def _first_file(paths: tuple[Path, ...]) -> str | None:
    try:
        return next((str(path) for path in paths if path.is_file()), None)
    except OSError:
        return None


def _stop(process: subprocess.Popen) -> None:
    """Playback has no interactive input; kill and reap it promptly on Quit."""
    if process.poll() is None:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
    with contextlib.suppress(subprocess.TimeoutExpired):
        process.wait(timeout=1)


class Sounds:
    """At most one worker/process and four pending coalesced event cues."""

    def __init__(self) -> None:
        # paplay only: aplay cannot decode the system's Ogg files.
        self._player = shutil.which("paplay")
        found = {cue: _first_file(paths) for cue, paths in CUE_PATHS.items()}
        self._paths = {cue: path for cue, path in found.items() if path}
        self._condition = threading.Condition()
        self._queue: deque[str] = deque(maxlen=4)
        self._current: str | None = None
        self._closed = False
        self._process: subprocess.Popen | None = None
        self._worker: threading.Thread | None = None
        if not self._player or not self._paths:
            self._player = None
            return
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def play(self, cue: str) -> None:
        """Enqueue an event without waiting for audio; never play per-word sounds."""
        if cue not in self._paths:
            return
        with self._condition:
            if self._closed or not self._player:
                return
            if cue == self._current or cue in self._queue:
                return
            self._queue.append(cue)
            self._condition.notify()

    def _run(self) -> None:
        while (cue := self._next_cue()) is not None:
            if not self._play(cue):
                return

    def _next_cue(self) -> str | None:
        with self._condition:
            self._condition.wait_for(lambda: self._closed or self._queue)
            if self._closed:
                return None
            self._current = self._queue.popleft()
            return self._current

    def _register(self, process: subprocess.Popen) -> bool:
        """Close can win while Popen is outside the lock; reap that late child."""
        with self._condition:
            if not self._closed:
                self._process = process
                return True
        _stop(process)
        return False

    def _disable(self) -> None:
        with self._condition:
            self._player = self._current = None
            self._queue.clear()

    def _play(self, cue: str) -> bool:
        process = self._spawn(cue)
        if process is None:
            self._disable()
            return False
        if not self._register(process):
            return False
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            _stop(process)
        with self._condition:
            self._process = None
            self._current = None
        if process.returncode:
            self._disable()
            return False
        return not self._closed

    def _spawn(self, cue: str) -> subprocess.Popen | None:
        # Normal stream volume, respecting the user's sink.
        command = [self._player, "--volume=65536", self._paths[cue]]
        try:
            return subprocess.Popen(  # nosec B603
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            return None

    def close(self) -> None:
        """Discard queued cues and stop owned playback, even during rapid toggles."""
        with self._condition:
            if self._closed:
                return
            self._closed = True
            self._queue.clear()
            process = self._process
            self._condition.notify_all()
        if process is not None:
            _stop(process)
        if self._worker is not None:
            # A stalled process spawn must not stall GTK's Quit path. Its worker
            # observes _closed and reaps the child immediately after Popen returns.
            self._worker.join(timeout=0.1)
