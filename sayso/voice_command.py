"""Which command, if any, a dictation starts with, and the modes that follow."""

import re
from dataclasses import dataclass
from typing import Literal

Mode = Literal["cleanup", "prompt", "fix"]
CLEANUP: Mode = "cleanup"
PROMPT: Mode = "prompt"
FIX: Mode = "fix"

# One entry per mode: a mode added without them fails loudly.
# `fix` is a command but never reaches a model, so it has neither.
_LABELS: dict[Mode, str] = {CLEANUP: "Cleanup", PROMPT: "Prompt"}
# `prompt` never sends the field's text to a model.
_SENDS_CONTEXT: dict[Mode, bool] = {CLEANUP: True, PROMPT: False}

__all__ = [
    "CLEANUP",
    "FIX",
    "PROMPT",
    "Mode",
    "ParsedCommand",
    "label",
    "model_context",
    "parse_command",
    "trigger_state",
    "validate_mode",
]


@dataclass(frozen=True)
class ParsedCommand:
    """The mode a completed transcript asks for, and the words that follow."""

    mode: Mode
    text: str


# Anchored linear-time pattern: no nested quantifiers, so worst-case is O(n).
_EN_DASH = "\N{EN DASH}"
_COMMAND_RE = re.compile(
    r"^\s*(?:(?P<fix>fix)|prompt)(?:"
    r"\s*$"  # the bare word
    rf"|(?:[:,;—{_EN_DASH}]|\.(?=\s|$)|-(?=\s|$))\s*"  # immediate separator
    rf"|\s+(?:[:,;—{_EN_DASH}.-](?=\s|$)\s*)?"  # space + optional separator
    r")",
    re.IGNORECASE,
)


def validate_mode(mode: str) -> Mode:
    """Fail closed on any mode a model may not be given, `fix` included."""
    if mode in (CLEANUP, PROMPT):
        return mode
    raise ValueError(f"Unknown mode: {mode!r}")


def label(mode: Mode) -> str:
    """The mode's name in an error message."""
    return _LABELS[validate_mode(mode)]


def model_context(mode: Mode, context: str) -> str:
    """The context a model or judge may see in this mode."""
    return context if _SENDS_CONTEXT[validate_mode(mode)] else ""


def trigger_state(partial: str) -> bool:
    """Whether the words so far start with a command; later words may change it."""
    return _COMMAND_RE.match(partial) is not None


def parse_command(raw_text: str) -> ParsedCommand:
    """Detect a leading standalone command word and strip its separator."""
    match = _COMMAND_RE.match(raw_text)
    if match is None:
        return ParsedCommand(CLEANUP, raw_text)
    mode = FIX if match.group("fix") else PROMPT
    return ParsedCommand(mode, raw_text[match.end() :].strip())
