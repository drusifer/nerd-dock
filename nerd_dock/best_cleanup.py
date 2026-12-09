"""Run the checked models on a passage and let Jev pick the cleanup."""

import logging
import time
from dataclasses import replace

from nerd_dock.cleanup import CleanupError
from nerd_dock.model_race import LIMIT, Candidate, ModelGroup, Race, no_answer_error
from nerd_dock.voice_command import CLEANUP, Mode, model_context, validate_mode

logger = logging.getLogger("nerd_dock.best_cleanup")

NAME = "Best (Jev)"
PATIENCE = 15.0  # then judge what has arrived


class BestCleaner(ModelGroup):
    """Without a judgment, nothing is chosen for Jev."""

    name = NAME

    def __init__(
        self,
        cleaners,
        judge,
        switches,
        patience: float = PATIENCE,
        limit: float = LIMIT,
    ) -> None:
        super().__init__(cleaners, switches, limit)
        self._judge = judge
        self.patience = patience
        self._latest: tuple[str, Mode, tuple[Candidate, ...]] | None = None

    @property
    def available(self) -> bool:
        return self._judge.available and super().available

    def prepare(self) -> None:
        self._judge.prepare()
        super().prepare()

    def candidates(self, text: str, mode: Mode = CLEANUP) -> tuple[Candidate, ...]:
        """The latest answers, only if they match this exact text and mode."""
        validated = validate_mode(mode)
        if self._latest is None:
            return ()
        latest_text, latest_mode, entries = self._latest
        return entries if (latest_text, latest_mode) == (text, validated) else ()

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validated = validate_mode(mode)
        self.verdict = ""
        self._latest = None
        effective_context = model_context(validated, context)
        entries = self._collect(self._race(text, effective_context, validated))
        self._latest = (text, validated, entries)
        # Identical answers are one candidate, so they do not split the vote.
        answers = list(dict.fromkeys(e.cleaned for e in entries if not e.error))
        if not answers:
            raise no_answer_error(validated)
        if len(answers) == 1:
            return self._unjudged(text, validated, entries, answers[0])
        return self._judged(text, effective_context, validated, entries, answers)

    def _unjudged(self, text: str, mode: Mode, entries: tuple, answer: str) -> str:
        """Nothing to choose between: use it, and say Jev was not asked."""
        names = ", ".join(e.name for e in entries if not e.error)
        self.verdict = f"Only one distinct answer ({names}); Jev was not asked."
        self._latest = (
            text,
            mode,
            tuple(e if e.error else replace(e, note="Jev not asked") for e in entries),
        )
        return answer

    def _judged(
        self, text: str, context: str, mode: Mode, entries: tuple, answers: list
    ) -> str:
        started = time.monotonic()
        try:
            index, probabilities = self._judge.pick(text, context, answers, mode=mode)
        except CleanupError:
            self._latest = (
                text,
                mode,
                tuple(e if e.error else replace(e, note="not scored") for e in entries),
            )
            raise
        added = time.monotonic() - started
        scores = dict(zip(answers, probabilities, strict=True))
        chosen = answers[index]
        entries = tuple(
            e
            if e.error
            else replace(e, score=scores[e.cleaned], picked=e.cleaned == chosen)
            for e in entries
        )
        self._latest = (text, mode, entries)
        winners = ", ".join(e.name for e in entries if e.picked)
        score = f"{probabilities[index]:.0%}"
        self.verdict = f"Jev picked {winners} ({score}), adding {added:.2f}s."
        logger.info(
            "Jev picked=%s probability=%.2f candidates=%d elapsed_ms=%d mode=%s",
            winners,
            probabilities[index],
            len(answers),
            added * 1000,
            mode,
        )
        return chosen

    def _collect(self, race: Race) -> tuple:
        """Wait for all; a slow model is left behind once another has answered."""
        answered = False
        while answer := race.next(
            race.started + (self.patience if answered else self.limit)
        ):
            answered = answered or not answer.error
        return tuple(
            replace(c, pending=False, error="Too slow to be judged.")
            if c.pending
            else c
            for c in race.snapshot()
        )

    def cancel(self) -> None:
        """Clear cached answers and cancel the judge; cleaners are owned elsewhere."""
        self._latest = None
        self._judge.cancel()
