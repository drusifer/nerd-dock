"""Downloaded click assets with bounded, asynchronous playback."""

import contextlib
import shutil
import subprocess  # nosec B404
import threading
from collections import deque
from pathlib import Path

READY = "ready"
CLOSED = "closed"
CLEANUP = "cleanup"
SOUND_DIRECTORY = Path(__file__).parent / "assets" / "sounds"
# Kenney Interface Sounds (CC0): one existing click per event, no synthesis.
CUE_FILES = {
    READY: "click_001.wav",
    CLOSED: "click_002.wav",
    CLEANUP: "click_003.wav",
}


def _stop(process: subprocess.Popen) -> None:
    """Playback has no interactive input; kill and reap it promptly on Quit."""
    if process.poll() is None:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
    with contextlib.suppress(subprocess.TimeoutExpired):
        process.wait(timeout=1)


class Sounds:
    """At most one worker/process and three pending coalesced event cues."""

    def __init__(self) -> None:
        pulse = shutil.which("paplay")
        self._player = pulse or shutil.which("aplay")
        self._pulse = bool(pulse)
        self._condition = threading.Condition()
        self._queue: deque[str] = deque(maxlen=3)
        self._current: str | None = None
        self._closed = False
        self._process: subprocess.Popen | None = None
        self._paths = {
            cue: str(SOUND_DIRECTORY / filename) for cue, filename in CUE_FILES.items()
        }
        self._worker: threading.Thread | None = None
        if not self._player:
            return
        try:
            if not all(Path(path).is_file() for path in self._paths.values()):
                self._player = None
                return
        except OSError:
            self._player = None
            return
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def play(self, cue: str) -> None:
        """Enqueue an event without waiting for audio; never play per-word sounds."""
        if cue not in CUE_FILES:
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
        command = [self._player]
        # Play the downloaded asset at normal volume, respecting the user's sink.
        command.append("--volume=65536" if self._pulse else "-q")
        command.append(self._paths[cue])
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
