"""Claude CLI adapter tests: tool-less flags, prompt mode, and bounded stdout."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import json
import textwrap
import time
from unittest.mock import patch

import pytest

from nerd_dock import other_models
from nerd_dock.cleanup import CleanupError, instructions
from nerd_dock.other_models import ClaudeCleaner
from nerd_dock.prompt_command import PROMPT_INSTRUCTIONS
from nerd_dock.voice_command import CLEANUP, PROMPT


def fake_claude(tmp_path, body: str) -> str:
    script = tmp_path / "claude"
    source = (
        "#!/usr/bin/env python3\n"
        "import json, os, pathlib, sys, time\n" + textwrap.dedent(body)
    )
    script.write_text(source, encoding="utf-8")
    script.chmod(0o700)
    return str(script)


def test_claude_prompt_mode_passes_permission_prompts_none_and_excludes_context(
    tmp_path, monkeypatch
):
    names_file = tmp_path / "names.txt"
    monkeypatch.setattr("nerd_dock.names.NAMES_FILE", str(names_file))

    trace = tmp_path / "trace.json"
    cli = fake_claude(
        tmp_path,
        f"""
        data = sys.stdin.read()
        pathlib.Path({str(trace)!r}).write_text(
            json.dumps({{"argv": sys.argv[1:], "stdin": data}})
        )
        sys.stdout.write("42\\n")
        """,
    )
    with patch("nerd_dock.other_models._executable", return_value=cli):
        assert ClaudeCleaner().clean("what is 6*7", "field ctx", mode=PROMPT) == "42"

    record = json.loads(trace.read_text())
    argv = record["argv"]
    assert argv[argv.index("--permission-prompts") + 1] == "none"
    assert argv[argv.index("--tools") + 1] == ""
    assert argv[argv.index("--system-prompt") + 1] == PROMPT_INSTRUCTIONS
    assert "what is 6*7" not in " ".join(argv)
    assert record["stdin"] == "User prompt:\nwhat is 6*7"
    assert "field ctx" not in record["stdin"]

    with patch("nerd_dock.other_models._executable", return_value=cli):
        assert ClaudeCleaner().clean("hello", "field ctx", mode=CLEANUP) == "42"
    cleanup_record = json.loads(trace.read_text())
    assert cleanup_record["argv"][
        cleanup_record["argv"].index("--system-prompt") + 1
    ] == instructions(CLEANUP)
    assert "field ctx" in cleanup_record["stdin"]


def test_claude_prevalidates_mode_and_names_before_spawning(tmp_path, monkeypatch):
    bad_names = tmp_path / "names.txt"
    bad_names.mkdir()
    monkeypatch.setattr("nerd_dock.names.NAMES_FILE", str(bad_names))

    with (
        patch("nerd_dock.other_models._executable", return_value="/fake/claude"),
        patch("nerd_dock.other_models.subprocess.Popen") as popen,
    ):
        with pytest.raises(ValueError, match="Unknown mode"):
            ClaudeCleaner().clean("hello", mode="bad")
        with pytest.raises(CleanupError, match=r"names\.txt cannot be read"):
            ClaudeCleaner().clean("hello", mode=PROMPT)
    popen.assert_not_called()


def test_claude_stdout_overflow_kills_process_group_and_rejects(tmp_path, monkeypatch):
    monkeypatch.setattr(other_models, "MAX_CLI_BYTES", 4096)
    sentinel = tmp_path / "child-survived"
    child = (
        f"import time, pathlib; time.sleep(0.4); "
        f"pathlib.Path({str(sentinel)!r}).touch()"
    )
    cli = fake_claude(
        tmp_path,
        f"""
        import subprocess
        subprocess.Popen([sys.executable, "-c", {child!r}])
        sys.stdin.read()
        sys.stdout.write("x" * 10000)
        sys.stdout.flush()
        time.sleep(2)
        """,
    )
    with (
        patch("nerd_dock.other_models._executable", return_value=cli),
        pytest.raises(CleanupError, match="large"),
    ):
        ClaudeCleaner(timeout=2.0).clean("hello", mode=PROMPT)
    time.sleep(0.5)
    assert not sentinel.exists()


def test_claude_timeout_kills_process_group(tmp_path):
    cli = fake_claude(tmp_path, "time.sleep(5)")
    with (
        patch("nerd_dock.other_models._executable", return_value=cli),
        pytest.raises(CleanupError, match="Timed out"),
    ):
        ClaudeCleaner(timeout=0.15).clean("hello")
