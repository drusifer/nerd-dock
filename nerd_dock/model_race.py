"""Ask several models for the same cleanup at once."""

import logging
import queue
import threading
import time
from dataclasses import dataclass, replace

from nerd_dock.cleanup import MAX_INPUT_CHARS, CleanupError
from nerd_dock.names import known_names
from nerd_dock.prompt_command import CLEANUP, PROMPT, Mode, validate_mode

logger = logging.getLogger("nerd_dock.model_race")

LIMIT = 40.0  # longer than any cleaner's own deadline
_NO_ANSWER = {
    CLEANUP: "No model returned a cleanup. Original text kept.",
    PROMPT: "No model returned an answer. Original text kept.",
}


def no_answer_error(mode: Mode) -> CleanupError:
    """Mode-appropriate error when no checked model returned a valid result."""
    return CleanupError(_NO_ANSWER[validate_mode(mode)])


@dataclass(frozen=True)
class Candidate:
    """One model's answer or failure, and whether it was the one used."""

    name: str
    seconds: float | None = None  # None until it answers
    cleaned: str = ""
    error: str | None = None
    score: float | None = None  # only ever a number Jev returned
    picked: bool = False
    note: str = ""
    pending: bool = False  # still working


class Race:
    """One passage sent to every model; answers are read as they arrive."""

    def __init__(self, cleaners, text: str, context: str, mode: Mode = CLEANUP) -> None:
        self.mode = validate_mode(mode)
        self.started = time.monotonic()
        self._results = [Candidate(c.name, pending=True) for c in cleaners]
        self._arrived: queue.Queue = queue.Queue()
        self._waiting = len(self._results)
        effective_context = "" if self.mode == PROMPT else context
        for index, cleaner in enumerate(cleaners):
            threading.Thread(
                target=self._ask,
                args=(index, cleaner, text, effective_context),
                daemon=True,
            ).start()

    def _ask(self, index: int, cleaner, text: str, context: str) -> None:
        try:
            result = Candidate(
                cleaner.name,
                cleaned=cleaner.clean(text, context, mode=self.mode).strip(),
            )
        except CleanupError as error:
            result = Candidate(cleaner.name, error=str(error))
        except Exception:
            result = Candidate(cleaner.name, error="Failed.")  # may quote text
        seconds = time.monotonic() - self.started
        logger.info(
            "Model finished name=%s elapsed_ms=%d failed=%s mode=%s",
            cleaner.name,
            seconds * 1000,
            bool(result.error),
            self.mode,
        )
        result = replace(result, seconds=seconds)
        self._results[index] = result
        self._arrived.put(result)

    def next(self, deadline: float) -> Candidate | None:
        """The next answer, or None when all are in or time is up."""
        if not self._waiting:
            return None
        try:
            result = self._arrived.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty:
            return None
        self._waiting -= 1
        return result

    def snapshot(self) -> tuple[Candidate, ...]:
        """Every model in order, including those still working."""
        return tuple(self._results)


class ModelGroup:
    """A cleaner made of the checked cleaners."""

    name: str

    def __init__(self, cleaners, switches, limit: float = LIMIT) -> None:
        self._cleaners = tuple(cleaners)
        self._switches = switches
        self.limit = limit
        self.verdict = ""  # what the window says about the latest choice

    def _usable(self) -> list:
        return [
            cleaner
            for cleaner in self._cleaners
            if self._switches.is_on(cleaner.name) and cleaner.available
        ]

    def _race(self, text: str, context: str, mode: Mode = CLEANUP) -> Race:
        validated = validate_mode(mode)
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        known_names()  # a bad list fails here, not as "no model returned"
        cleaners = self._usable()
        if not cleaners:
            if self._switches.unreadable:
                raise CleanupError(self._switches.error)
            raise CleanupError("Every model is unchecked or not set up.")
        effective_context = "" if validated == PROMPT else context
        return Race(cleaners, text, effective_context, validated)

    @property
    def available(self) -> bool:
        # Unreadable checkboxes are not a sign-in problem: clean() says why.
        return bool(self._usable()) or self._switches.unreadable

    def prepare(self) -> None:
        for cleaner in self._usable():
            cleaner.prepare()

    def cancel(self) -> None:
        """The models are cancelled by whoever owns them."""
