"""Show what other models would have cleaned up. Nothing here touches the field."""

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from nerd_dock.cleanup import CleanupError
from nerd_dock.text_diff import SAME, Segments, changes

logger = logging.getLogger("nerd_dock.comparison")


@dataclass(frozen=True)
class Result:
    name: str
    summary: str
    diff: Segments = ()


def _result(name: str, seconds: float, text: str, cleaned: str, error: str | None):
    """Every model is timed and diffed against the same dictation."""
    if error:
        return Result(name, f"{seconds:.1f}s {error}")
    diff = changes(text, cleaned)
    if diff:
        return Result(name, f"{seconds:.1f}s", diff)
    return Result(name, f"{seconds:.1f}s No changes", ((SAME, text.strip()),))


def _background(job: Callable[[], None]) -> None:
    threading.Thread(target=job, daemon=True).start()


class Comparison:
    """A saved, default-off switch; results are kept in memory only."""

    def __init__(
        self,
        cleaners,
        path: Path,
        submit: Callable = _background,
        primary: Callable[[], str] = lambda: "Gemini",
    ) -> None:
        self._primary = primary  # name of the model doing the real cleanup
        self._cleaners = cleaners
        self._path = path
        self._submit = submit
        self._lock = threading.Lock()
        self._generation = 0
        self._results: tuple[Result, ...] = ()
        try:
            self.enabled = path.read_text().strip() == "on"
        except (OSError, UnicodeError):
            self.enabled = False
        self._prepare()

    def _prepare(self) -> None:
        """Warm the others only while comparing is on."""
        if self.enabled:
            for cleaner in self._others():
                cleaner.prepare()

    def _others(self) -> list:
        primary = self._primary()
        return [cleaner for cleaner in self._cleaners if cleaner.name != primary]

    @property
    def results(self) -> tuple[Result, ...]:
        with self._lock:
            return self._results

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if not enabled:
            self.clear()
        self._prepare()
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("on\n" if enabled else "off\n")
        except OSError:
            logger.warning("The comparison preference could not be saved.")

    def clear(self) -> None:
        with self._lock:
            self._generation += 1
            self._results = ()

    def start(self, text: str, context: str) -> Callable | None:
        """Starts the others. Returns how the primary model reports, or None if off.

        The primary does the real cleanup, so it is not called a second time here.
        """
        self.clear()
        if not self.enabled:
            return None
        primary, others = self._primary(), self._others()
        names = (primary, *(cleaner.name for cleaner in others))
        with self._lock:
            generation = self._generation
            self._results = tuple(Result(name, "Working…") for name in names)
        for index, cleaner in enumerate(others, start=1):
            self._submit(self._job(generation, index, cleaner, text, context))

        def report(seconds: float, cleaned: str, error: str | None) -> None:
            result = _result(primary, seconds, text, cleaned, error)
            self._store(generation, 0, result)

        return report

    def _store(self, generation: int, index: int, result: Result) -> None:
        with self._lock:
            if generation == self._generation:
                results = list(self._results)
                results[index] = result
                self._results = tuple(results)

    def _job(self, generation, index, cleaner, text, context) -> Callable[[], None]:
        def work() -> None:
            started = time.monotonic()
            cleaned, failure = "", None
            try:
                cleaned = cleaner.clean(text, context)
            except CleanupError as error:
                failure = str(error)
            except Exception:
                failure = "Failed."  # diagnostics may contain the text
            elapsed = time.monotonic() - started
            result = _result(cleaner.name, elapsed, text, cleaned, failure)
            self._store(generation, index, result)

        return work

    def cancel(self) -> None:
        self.clear()
        for cleaner in self._cleaners:
            cleaner.cancel()
