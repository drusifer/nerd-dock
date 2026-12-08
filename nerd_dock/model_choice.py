"""Which model does the real cleanup: a saved choice that acts as the cleaner."""

import logging
from pathlib import Path

from nerd_dock.prompt_command import CLEANUP, Mode, validate_mode

logger = logging.getLogger("nerd_dock.model_choice")

DEFAULT = "Codex"


class ModelChoice:
    """Forwards to the selected cleaner; each has name, available and clean()."""

    def __init__(self, cleaners, path: Path, default: str = DEFAULT) -> None:
        self.cleaners = {cleaner.name: cleaner for cleaner in cleaners}
        self._path = path
        try:
            saved = path.read_text().strip()
        except (OSError, UnicodeError):
            saved = ""
        self.selected = saved if saved in self.cleaners else default

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self.cleaners)

    def select(self, name: str) -> None:
        if name not in self.cleaners:
            return
        self.selected = name
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(name + "\n")
        except OSError:
            logger.warning("The cleanup model preference could not be saved.")

    @property
    def available(self) -> bool:
        return self.cleaners[self.selected].available

    @property
    def verdict(self) -> str:
        """Why this text was chosen, for a cleaner that chooses among several."""
        return getattr(self.cleaners[self.selected], "verdict", "")

    def prepare(self) -> None:
        self.cleaners[self.selected].prepare()

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validated = validate_mode(mode)
        return self.cleaners[self.selected].clean(text, context, mode=validated)

    def cancel(self) -> None:
        for cleaner in self.cleaners.values():
            cleaner.cancel()
