"""Race the checked models and use whichever good cleanup comes back first."""

import logging
from dataclasses import replace

from nerd_dock.model_race import Candidate, ModelGroup, Race, no_answer_error
from nerd_dock.prompt_command import CLEANUP, Mode, validate_mode

logger = logging.getLogger("nerd_dock.first_cleanup")

NAME = "First"


class FirstCleaner(ModelGroup):
    """Slower models keep running, so their answers can still be compared."""

    name = NAME

    def __init__(self, cleaners, switches, **options) -> None:
        super().__init__(cleaners, switches, **options)
        self._latest: tuple[str, Mode, Race, str] | None = None

    def candidates(self, text: str, mode: Mode = CLEANUP) -> tuple[Candidate, ...]:
        """The latest answers so far, only if they match this exact text and mode."""
        validated = validate_mode(mode)
        if self._latest is None:
            return ()
        latest_text, latest_mode, race, used = self._latest
        if (latest_text, latest_mode) != (text, validated):
            return ()
        return tuple(replace(c, picked=c.name == used) for c in race.snapshot())

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validated = validate_mode(mode)
        self.verdict = ""
        self._latest = None
        race = self._race(text, context, validated)
        self._latest = (text, validated, race, "")
        deadline = race.started + self.limit
        while answer := race.next(deadline):
            if not answer.error:
                self._latest = (text, validated, race, answer.name)
                self.verdict = f"{answer.name} was first back ({answer.seconds:.2f}s)."
                logger.info("First back name=%s mode=%s", answer.name, validated)
                return answer.cleaned
        raise no_answer_error(validated)

    def cancel(self) -> None:
        """Clear cached prompt/response state from memory on cancel/quit."""
        self._latest = None
        super().cancel()
