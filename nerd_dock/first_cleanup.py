"""Race the checked models and use whichever good cleanup comes back first."""

import logging
from dataclasses import replace

from nerd_dock.cleanup import MAX_INPUT_CHARS, CleanupError
from nerd_dock.model_race import Candidate, ModelGroup

logger = logging.getLogger("nerd_dock.first_cleanup")

NAME = "First"


class FirstCleaner(ModelGroup):
    """Slower models keep running, so their answers can still be compared."""

    name = NAME

    def __init__(self, cleaners, switches, **options) -> None:
        super().__init__(cleaners, switches, **options)
        self._latest: tuple = ("", None, "")  # text, race, name of the one used

    def candidates(self, text: str) -> tuple[Candidate, ...]:
        """The latest answers so far, but only if they are for exactly this text."""
        latest_text, race, used = self._latest
        if race is None or latest_text != text:
            return ()
        return tuple(replace(c, picked=c.name == used) for c in race.snapshot())

    def clean(self, text: str, context: str = "") -> str:
        self.verdict = ""
        self._latest = ("", None, "")
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        race = self._race(text, context)
        self._latest = (text, race, "")
        deadline = race.started + self.limit
        while answer := race.next(deadline):
            if not answer.error:
                self._latest = (text, race, answer.name)
                self.verdict = f"{answer.name} was first back ({answer.seconds:.2f}s)."
                logger.info("First back name=%s", answer.name)
                return answer.cleaned
        raise CleanupError("No model returned a cleanup. Original text kept.")
