"""The only code that removes committed text. It is switched on.

`ENABLED` is a code constant on purpose: no setting, file or variable changes it.
It is True on the owner's recorded acceptance of the risk (SEC-011 in
`agents/switch/accepted-risks.json`, expires 2027-03-09). Set it to False on any
wrong removal, or on expiry without renewal. It also gates holding the input
method after a delivery (for the 30 seconds of `box_memory.EXPIRY`), so off means
nothing is removed and no extra keys are seen.

With a live preview the spoken words are not in the box and only the old text is
removed. In an app with no preview they are in the box as ordinary text, and one run
of BackSpaces removes them as well as the old text (`Source.tail`).

Nothing can confirm what an app did with the keys, so a replacement is never
reported as done, only as sent.
"""

import logging
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

import gi

gi.require_version("IBus", "1.0")
from gi.repository import GLib, IBus

from nerd_dock.box_memory import BoxMemory, Source
from nerd_dock.fix_match import Edit
from nerd_dock.ibus_engine import RELEASED, NerdDockEngine

logger = logging.getLogger("nerd_dock.field_replace")

ENABLED = True
MAX_TARGET_CHARS = 2000
WAIT_MS = 150  # keys and committed text travel separately: let the keys land
BACKSPACE_KEYCODE = 14  # evdev


class Replacement(Enum):
    UNTOUCHED = "untouched"  # no key was sent
    SENT = "sent"  # keys and retyped text sent
    UNCERTAIN = "uncertain"  # keys sent, then interrupted: nothing committed


@dataclass(eq=False)
class _Removal:
    """Keys are gone and the correction is waiting."""

    engine: object
    typed: str  # the changed words and everything after them
    kept: str  # the text before the match, which stays in the box
    done: Callable[[Replacement], None]
    interrupted: bool = False


def _one_backspace_each(text: str) -> bool:
    """False for anything that may take other than one BackSpace, or run something."""
    for char in text:
        category = unicodedata.category(char)
        if ord(char) > 0xFFFF or category[0] in "CM" or category in ("Zl", "Zp"):
            return False
    return True


class FieldReplacer:
    def __init__(self, entry, memory: BoxMemory) -> None:
        self._entry = entry
        self._memory = memory
        self._removal: _Removal | None = None
        NerdDockEngine.on_interaction = self.interrupt

    @property
    def busy(self) -> bool:
        return self._removal is not None

    @property
    def holds_engine(self) -> bool:
        """Stay the input method, to see what happens to the box after a delivery."""
        return (
            ENABLED
            and self._entry.private_field is not True
            and self._memory.delivered_recently()
        )

    def _words_refusal(self, token, source: Source) -> str:
        """Whether the spoken words are a live preview, or exactly what landed."""
        preview = token.valid and token.preedit_active
        landed = token.landed
        if preview and landed:
            return "mixed_words"
        if preview:
            return "no_words" if source.tail else ""
        if not (landed and source.tail and len(source.tail) == len(landed)):
            return "no_words"
        return ""

    def _refusal(self, token, source: Source, removed: str, typed: str) -> str:
        """Why no key may be sent now; "" if they may.

        Only the stretch from the match to the cursor is removed and retyped, so
        only that stretch is checked: what comes before it is never touched. With
        landed words that stretch ends with the spoken words (`source.tail`).
        """
        if not ENABLED:
            return "off"
        if not source.from_box:
            return "no_box_text"
        if not source.at_cursor:
            return "target_not_at_cursor"
        if reason := self._words_refusal(token, source):
            return reason
        if token.engine is None:
            return "no_engine"
        if token.sensitive or self._entry.private_field:
            return "private_field"
        if not (self._entry.focused(token.engine) and self._memory.still(source)):
            return "state_changed"
        if len(removed) + len(source.tail) > MAX_TARGET_CHARS:
            return "too_long"
        if not _one_backspace_each(removed + source.tail + typed):
            return "unsafe_characters"
        return ""

    def replace_box(
        self,
        token,
        source: Source,
        edit: Edit,
        done: Callable[[Replacement], None],
    ) -> None:
        """BackSpace back to the match, wait, retype. `done` runs exactly once.

        Landed spoken words are removed in the same run, before the old text.
        """
        removed = source.text[edit.start :]
        typed = edit.new + source.text[edit.end :]
        if reason := self._refusal(token, source, removed, typed):
            logger.info("Replacement refused reason=%s", reason)
            done(Replacement.UNTOUCHED)
            return
        engine = token.engine
        self._entry.discard_passage(token)  # the spoken words leave the box
        removal = self._removal = _Removal(
            engine, typed, source.text[: edit.start], done
        )
        self._memory.disturbed()  # SEC-013: forget the old text however this ends
        for _ in range(len(removed) + len(source.tail)):
            engine.forward_key_event(IBus.KEY_BackSpace, BACKSPACE_KEYCODE, 0)
            engine.forward_key_event(IBus.KEY_BackSpace, BACKSPACE_KEYCODE, RELEASED)
        GLib.timeout_add(WAIT_MS, lambda: self._finish(removal))

    def interrupt(self) -> None:
        """A key, focus change or disable. Only noted: it may come from a key press."""
        if self._removal:
            self._removal.interrupted = True

    def abort(self) -> None:
        """A new dictation or Quit: settle now, and commit nothing."""
        if self._removal:
            self._removal.interrupted = True
            self._finish(self._removal)

    def _finish(self, removal: _Removal) -> bool:
        if removal is not self._removal:
            return False  # already settled
        self._removal = None
        if removal.interrupted or not self._entry.focused(removal.engine):
            outcome = Replacement.UNCERTAIN
        else:
            self._entry.commit(removal.typed)
            self._memory.kept_before(removal.kept)  # the whole box is known again
            outcome = Replacement.SENT
        logger.info("Replacement outcome=%s", outcome.value)
        removal.done(outcome)
        return False  # run the timer once
