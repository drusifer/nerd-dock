"""Which models the owner has unchecked, such as one that is out of tokens."""

import logging
from pathlib import Path

logger = logging.getLogger("nerd_dock.model_switches")

UNREADABLE = (
    "Cannot read {path}, so no model is checked and checkbox changes are not saved. "
    "Fix or delete the file, then restart Nerd-Dock."
)
UNSAVED = "Could not save the model checkboxes to {path}. The change ends at Quit."


class ModelSwitches:
    """Every model is on until unchecked; the unchecked names are saved.

    If the saved names cannot be read, any model may have been unchecked, so none
    gets text unless the owner checks it again.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self.error: str | None = None  # shown until fixed
        self.unreadable = False
        self._off: set[str] = set()
        self._on: set[str] = set()  # checked this run, while the file is unreadable
        try:
            self._off = set(path.read_text(encoding="utf-8").splitlines())
        except FileNotFoundError:
            pass  # nothing was ever unchecked
        except (OSError, UnicodeError) as error:
            logger.error("Cannot read the model checkboxes: %s", type(error).__name__)
            self.unreadable = True
            self.error = UNREADABLE.format(path=path)

    def is_on(self, name: str) -> bool:
        if self.unreadable:
            return name in self._on
        return name not in self._off

    def set(self, name: str, on: bool) -> None:
        if self.unreadable:  # writing would replace choices nobody has seen
            (self._on.add if on else self._on.discard)(name)
            return
        (self._off.discard if on else self._off.add)(name)
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(
                "".join(f"{n}\n" for n in sorted(self._off)), encoding="utf-8"
            )
        except OSError as error:
            logger.error("Cannot save the model checkboxes: %s", type(error).__name__)
            self.error = UNSAVED.format(path=self._path)
        else:
            self.error = None
