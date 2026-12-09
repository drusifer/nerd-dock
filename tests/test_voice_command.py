"""Which command a completed dictation starts with."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import signal

import pytest

from nerd_dock.voice_command import (
    CLEANUP,
    FIX,
    PROMPT,
    ParsedCommand,
    label,
    model_context,
    parse_command,
    validate_mode,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("fix smeshion to session", ParsedCommand(FIX, "smeshion to session")),
        ("  Fix, smeshion to session. ", ParsedCommand(FIX, "smeshion to session.")),
        ("FIX: the date", ParsedCommand(FIX, "the date")),
        ("Fix. The date.", ParsedCommand(FIX, "The date.")),
        ("fix \N{EN DASH} the date", ParsedCommand(FIX, "the date")),
        ("fix", ParsedCommand(FIX, "")),
        ("Fix.", ParsedCommand(FIX, "")),
        ("fixed it", ParsedCommand(CLEANUP, "fixed it")),
        ("fixes are in", ParsedCommand(CLEANUP, "fixes are in")),
        ("fixing the build", ParsedCommand(CLEANUP, "fixing the build")),
        ("fix-up commit", ParsedCommand(CLEANUP, "fix-up commit")),
        ("fix.py is broken", ParsedCommand(CLEANUP, "fix.py is broken")),
        ("please fix it", ParsedCommand(CLEANUP, "please fix it")),
    ],
)
def test_parse_fix_truth_table(raw, expected):
    assert parse_command(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("prompt explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("Prompt, explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("Prompt: explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("Prompt. Explain TCP.", ParsedCommand(PROMPT, "Explain TCP.")),
        ("Prompt; explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("prompt - explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("prompt — explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("prompt—explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("prompt \N{EN DASH} explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("prompt\N{EN DASH}explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("  PROMPT\nwrite a haiku", ParsedCommand(PROMPT, "write a haiku")),
        ("prompt -5 + 10", ParsedCommand(PROMPT, "-5 + 10")),
        ('prompt: "hello"', ParsedCommand(PROMPT, '"hello"')),
        ("prompt", ParsedCommand(PROMPT, "")),
        ("Prompt.", ParsedCommand(PROMPT, "")),
        ("Prompt,", ParsedCommand(PROMPT, "")),
        ("  prompt:  ", ParsedCommand(PROMPT, "")),
        ("prompt - ", ParsedCommand(PROMPT, "")),
        ("prompt-based learning", ParsedCommand(CLEANUP, "prompt-based learning")),
        ("prompt-engineering tips", ParsedCommand(CLEANUP, "prompt-engineering tips")),
        ("prompt.py is broken", ParsedCommand(CLEANUP, "prompt.py is broken")),
        ("prompt_text = 1", ParsedCommand(CLEANUP, "prompt_text = 1")),
        ("promptly fix the bug", ParsedCommand(CLEANUP, "promptly fix the bug")),
        ("prompting the model", ParsedCommand(CLEANUP, "prompting the model")),
        ("prompted me to ask", ParsedCommand(CLEANUP, "prompted me to ask")),
        ("prompts are useful", ParsedCommand(CLEANUP, "prompts are useful")),
        (
            "write a prompt for release notes",
            ParsedCommand(CLEANUP, "write a prompt for release notes"),
        ),
        ("ordinary text  ", ParsedCommand(CLEANUP, "ordinary text  ")),
        ("", ParsedCommand(CLEANUP, "")),
    ],
)
def test_parse_command_truth_table(raw, expected):
    assert parse_command(raw) == expected


def test_fix_is_a_command_but_never_a_model_mode():
    assert validate_mode(CLEANUP) == CLEANUP
    assert validate_mode(PROMPT) == PROMPT
    for call in (validate_mode, label, lambda mode: model_context(mode, "text")):
        with pytest.raises(ValueError, match="Unknown mode"):
            call(FIX)


def test_parse_command_linear_time_on_50k_char_non_triggers():
    def _timeout(_signum, _frame):
        raise TimeoutError("parse_command exceeded linear-time budget")

    cases = [
        " " * 50_000 + "hello world",
        " " * 50_000 + "prompt-based learning",
        "prompt-" + "a" * 50_000,
        "prompt." + "a" * 50_000,
        "prompt" + " " * 50_000 + "explain TCP",
    ]
    previous = signal.signal(signal.SIGALRM, _timeout)
    try:
        signal.alarm(1)
        for sample in cases:
            parsed = parse_command(sample)
            if sample.startswith("prompt "):
                assert parsed == ParsedCommand(PROMPT, "explain TCP")
            else:
                assert parsed == ParsedCommand(CLEANUP, sample)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
