"""Run the checked models on a passage and let Jev pick the cleanup."""

import logging
import time
from dataclasses import replace

from nerd_dock.cleanup import MAX_INPUT_CHARS, CleanupError
from nerd_dock.model_race import LIMIT, Candidate, ModelGroup, Race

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
        self._latest: tuple[str, tuple] = ("", ())

    @property
    def available(self) -> bool:
        return self._judge.available and super().available

    def prepare(self) -> None:
        self._judge.prepare()
        super().prepare()

    def candidates(self, text: str) -> tuple[Candidate, ...]:
        """The latest answers, but only if they were for exactly this text."""
        latest_text, entries = self._latest
        return entries if latest_text == text else ()

    def clean(self, text: str, context: str = "") -> str:
        self.verdict = ""
        self._latest = ("", ())
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        entries = self._collect(self._race(text, context))
        self._latest = (text, entries)
        # Identical answers are one candidate, so they do not split the vote.
        answers = list(dict.fromkeys(e.cleaned for e in entries if not e.error))
        if not answers:
            raise CleanupError("No model returned a cleanup. Original text kept.")
        if len(answers) == 1:
            return self._unjudged(text, entries, answers[0])
        return self._judged(text, context, entries, answers)

    def _unjudged(self, text: str, entries: tuple, answer: str) -> str:
        """Nothing to choose between: use it, and say Jev was not asked."""
        names = ", ".join(e.name for e in entries if not e.error)
        self.verdict = f"Only one distinct answer ({names}); Jev was not asked."
        self._latest = (
            text,
            tuple(e if e.error else replace(e, note="Jev not asked") for e in entries),
        )
        return answer

    def _judged(self, text: str, context: str, entries: tuple, answers: list) -> str:
        started = time.monotonic()
        try:
            index, probabilities = self._judge.pick(text, context, answers)
        except CleanupError:
            self._latest = (
                text,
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
        self._latest = (text, entries)
        winners = ", ".join(e.name for e in entries if e.picked)
        score = f"{probabilities[index]:.0%}"
        self.verdict = f"Jev picked {winners} ({score}), adding {added:.2f}s."
        logger.info(
            "Jev picked=%s probability=%.2f candidates=%d elapsed_ms=%d",
            winners,
            probabilities[index],
            len(answers),
            added * 1000,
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
        """The models are cancelled by whoever owns them; only the judge is ours."""
        self._judge.cancel()
