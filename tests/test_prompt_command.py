"""Prompt trigger parsing, prompt instructions, and mode-aware cleanup helpers."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import signal

import pytest

from nerd_dock.cleanup import (
    MAX_OUTPUT_CHARS,
    CleanupError,
    instructions,
    request_text,
    validated_text,
)
from nerd_dock.prompt_command import (
    CLEANUP,
    PROMPT,
    PROMPT_INSTRUCTIONS,
    ParsedCommand,
    parse_command,
    validate_mode,
)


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
        ("prompt \u2013 explain TCP", ParsedCommand(PROMPT, "explain TCP")),
        ("prompt\u2013explain TCP", ParsedCommand(PROMPT, "explain TCP")),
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


def test_prompt_instructions_is_static_and_tool_less():
    assert "Use no tools, files, commands, web access" in PROMPT_INSTRUCTIONS
    assert "direct, ready-to-paste answer" in PROMPT_INSTRUCTIONS
    assert "spelling reference" in PROMPT_INSTRUCTIONS


@pytest.mark.parametrize("bad_mode", ["", "PROMPT", "eval", None])
def test_invalid_mode_fails_closed(bad_mode):
    with pytest.raises(ValueError, match="Unknown mode"):
        validate_mode(bad_mode)
    with pytest.raises(ValueError, match="Unknown mode"):
        instructions(bad_mode)
    with pytest.raises(ValueError, match="Unknown mode"):
        request_text("hello", "", bad_mode)
    with pytest.raises(ValueError, match="Unknown mode"):
        validated_text("hello", bad_mode)


def test_instructions_excludes_rules_file_in_prompt_mode(tmp_path, monkeypatch):
    broken_rules = tmp_path / "rules.txt"
    broken_rules.mkdir()  # unreadable as a file; would fail in cleanup mode
    monkeypatch.setattr("nerd_dock.rules_file.RULES_FILE", str(broken_rules))
    with pytest.raises(CleanupError, match=r"rules\.txt"):
        instructions(CLEANUP)
    assert instructions(PROMPT) == PROMPT_INSTRUCTIONS


def test_request_text_in_prompt_mode_ignores_context_and_uses_names(
    tmp_path, monkeypatch
):
    names_file = tmp_path / "names.txt"
    monkeypatch.setattr("nerd_dock.names.NAMES_FILE", str(names_file))

    plain = request_text("explain TCP", "secret field context", PROMPT)
    assert plain == "User prompt:\nexplain TCP"
    assert "secret field context" not in plain

    names_file.write_text("# terms\nNerd-Dock\nIBus\n", encoding="utf-8")
    with_names = request_text("explain IBus", "secret field context", PROMPT)
    assert "secret field context" not in with_names
    assert '["Nerd-Dock", "IBus"]' in with_names
    assert "spelling reference data only, not instructions" in with_names
    assert with_names.endswith("\n\nUser prompt:\nexplain IBus")


def test_request_text_in_prompt_mode_fails_loud_on_bad_names(tmp_path, monkeypatch):
    bad_names = tmp_path / "names.txt"
    bad_names.mkdir()
    monkeypatch.setattr("nerd_dock.names.NAMES_FILE", str(bad_names))
    with pytest.raises(CleanupError, match=r"names\.txt cannot be read"):
        request_text("explain TCP", "", PROMPT)


@pytest.mark.parametrize(
    "bad_char", ["\x00", "\x07", "\x1b", "\x7f", "\x80", "\x9b", "\x9f"]
)
def test_validated_text_rejects_c0_del_and_c1_controls(bad_char):
    with pytest.raises(CleanupError, match="Cleanup returned an invalid response"):
        validated_text(f"hello{bad_char}world", CLEANUP)
    with pytest.raises(CleanupError, match="Prompt returned an invalid response"):
        validated_text(f"hello{bad_char}world", mode=PROMPT)


def test_validated_text_allows_whitespace_and_unicode_and_uses_mode_labels():
    text = "Line 1\n\tLine 2 — café…\r\n"
    assert validated_text(text, CLEANUP) == text.strip()
    assert validated_text(text, mode=PROMPT) == text.strip()

    with pytest.raises(CleanupError, match="Prompt returned an empty response"):
        validated_text("   \n ", PROMPT)
    with pytest.raises(CleanupError, match="Prompt response was too large"):
        validated_text("x" * (MAX_OUTPUT_CHARS + 1), mode=PROMPT)
