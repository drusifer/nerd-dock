"""`fix OLD to NEW`: find the words OLD names in a text and say what replaces them.

Pure and deterministic: no I/O, no model. Speech recognition may not hear a word
the same way twice, so OLD is matched to the closest one to three consecutive
words, ignoring case, punctuation and where spaces fall.
"""

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from enum import Enum

MAX_TARGET_CHARS = 32_000  # the same bound as a dictation
MAX_OLD_WORDS = 3
THRESHOLD = 0.75  # exactly representable: no rounding question
MIN_NEAR_CHARS = 4  # shorter words must be heard exactly

_SEPARATORS = ("to", "with")
_TRAILING = ".,;:!?"
_PIECE = re.compile(r"\S+")  # str patterns count non-breaking spaces as space


class Unparsed(Enum):
    """Why a description is no `OLD to NEW` request."""

    NO_REQUEST = "no_request"  # no to/with after a word, or nothing to replace with
    OLD_TOO_LONG = "old_too_long"  # more than three words to find


@dataclass(frozen=True)
class Request:
    old: str
    new: str

    @property
    def same_words(self) -> bool:
        """OLD and NEW differ only in capitals, punctuation or spacing."""
        return _key(self.old) == _key(self.new)


@dataclass(frozen=True)
class Edit:
    """Replace `target[start:end]` with `new`."""

    start: int
    end: int
    new: str

    def apply(self, target: str) -> str:
        return target[: self.start] + self.new + target[self.end :]


def _core(piece: str) -> tuple[int, int] | None:
    """The part of a piece from its first to its last letter or digit."""
    spots = [i for i, char in enumerate(piece) if char.isalnum()]
    return (spots[0], spots[-1] + 1) if spots else None


def _key(text: str) -> str:
    return "".join(char for char in text.lower() if char.isalnum())


def parse_request(description: str) -> Request | Unparsed:
    """Split what follows `fix` at the first whole `to` or `with` after a word."""
    words = 0
    for piece in _PIECE.finditer(description):
        core = _core(piece.group())
        if core is None:
            continue
        if words and piece.group()[core[0] : core[1]].lower() in _SEPARATORS:
            old = description[: piece.start()].strip()
            new = description[piece.end() :].strip()
            if new and new[-1] in _TRAILING:
                new = new.rstrip(_TRAILING).rstrip()
            if not (old and any(char.isalnum() for char in new)):
                return Unparsed.NO_REQUEST
            return Unparsed.OLD_TOO_LONG if words > MAX_OLD_WORDS else Request(old, new)
        words += 1
    return Unparsed.NO_REQUEST


@dataclass(frozen=True)
class _Word:
    start: int
    end: int
    key: str


def _words(target: str) -> list[_Word]:
    found = []
    for piece in _PIECE.finditer(target):
        core = _core(piece.group())
        if core is not None:
            start, end = piece.start() + core[0], piece.start() + core[1]
            found.append(_Word(start, end, _key(target[start:end])))
    return found


def _exact_spans(words: list[_Word], key: str) -> set[tuple[int, int]]:
    """Runs (first word, word after the last) whose key is exactly `key`."""
    return {
        (i, j)
        for i in range(len(words))
        for j in range(i + 1, min(i + MAX_OLD_WORDS, len(words)) + 1)
        if "".join(word.key for word in words[i:j]) == key
    }


def _capitalised(first: str, new: str) -> str:
    return new[:1].upper() + new[1:] if first.isupper() and new[:1].islower() else new


def _best_span(words: list[_Word], old_key: str, skip: set) -> tuple[int, int] | None:
    """The (first word, word after the last) of the best confident run, if any."""
    matcher = SequenceMatcher(None, autojunk=False)
    matcher.set_seq2(old_key)
    best: tuple[float, int, int] | None = None
    span = None
    for i in range(len(words)):
        for j in range(i + 1, min(i + MAX_OLD_WORDS, len(words)) + 1):
            if any(i <= a and b <= j for a, b in skip):
                continue
            key = "".join(word.key for word in words[i:j])
            matcher.set_seq1(key)
            if (
                matcher.real_quick_ratio() < THRESHOLD
                or matcher.quick_ratio() < THRESHOLD
            ):
                continue
            score = matcher.ratio()
            near = key != old_key and min(len(key), len(old_key)) < MIN_NEAR_CHARS
            if score < THRESHOLD or near:
                continue
            rank = (score, words[j - 1].end, -(j - i))
            if best is None or rank > best:
                best, span = rank, (i, j)
    return span


def find_replace(target: str, old: str, new: str) -> Edit | None:
    """The edit that puts `new` where `old` most plausibly was, or None.

    Best score wins, then the run nearest the end, then the shorter run. When OLD
    and NEW are the same words, no run holding the exact words is a candidate,
    so the best of the others is replaced (a case-only change finds none).
    """
    old_key = _key(old)
    if not old_key or len(target) > MAX_TARGET_CHARS:
        return None
    words = _words(target)
    exact = _exact_spans(words, old_key) if old_key == _key(new) else set()
    span = _best_span(words, old_key, exact)
    if span is None:
        return None
    start, end = words[span[0]].start, words[span[1] - 1].end
    spliced = _capitalised(target[start], new)
    return None if target[start:end] == spliced else Edit(start, end, spliced)
