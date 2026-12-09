"""What Nerd-Dock knows about the text in the owner's box, and its last dictation.

Memory only: nothing here is written down or logged. Pure logic, no IBus.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass, field

EXPIRY = 30.0  # typed text older than this proves nothing about the box


@dataclass(frozen=True)
class Source:
    """What a `fix` corrects: "" when there is nothing."""

    text: str
    from_box: bool  # False: remembered text, only ever offered to paste
    at_cursor: bool = False  # nothing was cut from it, so it ends at the cursor
    mark: object = field(default=None, compare=False)  # see BoxMemory.still()
    tail: str = ""  # the spoken words the app entered as text, after `text`


NOTHING = Source("", False)


def _plain(text: str) -> str:
    return text.replace("\N{NO-BREAK SPACE}", " ")  # same length, so slices line up


def _without(text: str, spoken: str) -> str | None:
    """`text` without the spoken command at its end; None if it is buried in it."""
    words = _plain(spoken)
    if not words.strip():
        return text
    plain = _plain(text)
    for tail in (words, words.rstrip()):
        if plain.endswith(tail):
            return text[: -len(tail)]
    return None if words.strip() in plain else text


def _longer_if_agreed(report: str, typed: str) -> str | None:
    if not report:
        return None  # an emptied box; every string "ends with" the empty one
    if _plain(report).endswith(_plain(typed)):
        return report
    return typed if _plain(typed).endswith(_plain(report)) else None


class BoxMemory:
    """Typed text and the app's report for one field, plus remembered text."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self.remembered = ""  # the last dictation, not tied to any field
        self._delivered_at: float | None = None
        self.disturbed()

    def disturbed(self) -> None:
        """A key, focus change or reset: the box may no longer hold what it did."""
        self._mark = object()  # not a count: nothing about key presses is kept
        self._field: object = None
        self._typed = ""
        self._typed_at = 0.0
        self._report: str | None = None
        self._selected = False

    def committed(self, field: object, text: str) -> None:
        """Nerd-Dock entered `text`; any earlier report is now out of date."""
        if field is not self._field or not self._intact():
            self._typed = ""
        self._field = field
        self._typed += text
        self._typed_at = self._delivered_at = self._clock()
        self._report = None
        self._selected = False  # entered text takes a selection's place

    def kept_before(self, prefix: str) -> None:
        """An edit entered the end of the box: the text before it is still there."""
        if self._field is not None:
            self._typed = prefix + self._typed

    def reported(self, before_cursor: str | None, selected: bool = False) -> None:
        """The app's text before the cursor; None if it cannot be used."""
        self._report = before_cursor
        self._selected = selected  # BackSpace would remove the selection

    def _intact(self) -> bool:
        return self._clock() - self._typed_at <= EXPIRY

    def target(self, spoken: str = "") -> str | None:
        """The text before the cursor, leaving out the command just spoken."""
        typed = _without(self._typed if self._intact() else "", spoken)
        if self._report is None:
            return typed or None
        report = _without(self._report, spoken)
        if report is None or not typed:
            return report if typed is not None else None
        return _longer_if_agreed(report, typed)

    def source(self, spoken: str = "", landed: str = "") -> Source:
        """The box's text if it can be read, otherwise the last dictation.

        `landed` is the spoken words the app entered as ordinary text.
        """
        if landed:
            return self._landed_source(landed)
        target = self.target(spoken)
        if target and target.strip():
            # SEC-012: cutting the command may have cut older, identical text.
            at_cursor = target == self.target("")
            return Source(target, True, at_cursor, self._mark)
        return self._remembered()

    def _remembered(self) -> Source:
        return Source(self.remembered, False) if self.remembered.strip() else NOTHING

    def _landed_source(self, landed: str) -> Source:
        """The text before the landed words; those words are the tail."""
        whole = self.target("")
        if whole is None:
            return self._remembered()
        count = len(landed)
        # An exact suffix, never a search: older identical text stays (SEC-012).
        text, tail = whole[:-count], whole[-count:]
        # No such suffix: something moved after the words began, so `whole` may
        # hold part of the command and is not offered as the text to correct.
        if not (_plain(whole).endswith(_plain(landed)) and text.strip()):
            return self._remembered()
        return Source(text, True, True, self._mark, tail)

    def still(self, source: Source) -> bool:
        """The box still ends with `source`, untouched, and nothing is selected."""
        # Nothing is cut here: the preview is no part of a report (SEC-012).
        unchanged = source.mark is self._mark and not self._selected
        return unchanged and self.target() == source.text + source.tail

    def delivered_recently(self) -> bool:
        at = self._delivered_at
        return at is not None and self._clock() - at <= EXPIRY

    def remember(self, text: str) -> None:
        self.remembered = text

    def clear(self) -> None:
        """Quit: forget everything."""
        self.disturbed()
        self.remembered = ""
        self._delivered_at = None
