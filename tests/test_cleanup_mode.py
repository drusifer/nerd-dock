"""Session-level cleanup: live words, final words, stale results and recovery."""

# Pytest assertions express test expectations; they are not runtime security checks.
# ruff: noqa: S101

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.prompt_command import CLEANUP, PROMPT


def mode(tmp_path):
    entry = MagicMock()
    entry.begin_passage.side_effect = lambda: SimpleNamespace(
        sensitive=False, context=""
    )
    entry.replace_passage.return_value = True
    cleaner = MagicMock(available=True)
    cleaner.clean.side_effect = lambda text, _context, *, mode=CLEANUP: (
        text.strip().capitalize() + "."
    )
    jobs = []
    control = CleanupMode(cleaner, entry, tmp_path / "cleanup-mode", jobs.append)
    return control, cleaner, entry, jobs


def test_live_words_then_final_transcript_is_rewritten(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    applied = MagicMock()
    control.on_applied = applied
    session = control.begin()
    session.receive("hello ")
    control.drain(session)
    entry.commit_passage.assert_called_once_with(session.token, "hello ")
    cleaner.clean.assert_not_called()
    session.receive("world ")  # final word after mic off
    control.finish(session)
    assert control.processing
    assert len(jobs) == 1
    jobs.pop()()
    control.sync()
    cleaner.clean.assert_called_once_with("hello world ", "", mode=CLEANUP)
    entry.seal_passage.assert_called_once_with(session.token)
    entry.replace_passage.assert_called_once_with(
        session.token, "hello world ", "Hello world. "
    )
    assert not control.processing
    applied.assert_called_once()
    assert control.status == "Cleanup applied."
    assert control.diff[:2] == (("-", "h"), ("+", "H"))


def test_unchanged_result_is_reported_without_claiming_corrections(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "Hello."
    applied = control.on_applied = MagicMock()
    failed = control.on_failed = MagicMock()
    control.set_enabled(True)
    session = control.begin()
    session.receive("Hello. ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert control.status == "No edits needed."
    entry.invalidate_passage.assert_called_once_with(session.token)
    entry.replace_passage.assert_not_called()
    applied.assert_not_called()
    failed.assert_not_called()


def test_diagnostics_distinguish_stream_skip_model_and_delivery_without_text(
    tmp_path, caplog
):
    import logging

    caplog.set_level(logging.INFO, logger="nerd_dock.cleanup_mode")
    control, _cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    session = control.begin()
    session.receive("private dictated phrase ")
    control.finish(session, failed=True)
    assert "final words" in control.error
    assert "reason=stream_error" in caplog.text
    assert not jobs
    session = control.begin()
    session.receive("another private phrase ")
    control.finish(session)
    entry.replace_passage.return_value = False
    session.token.reason = "focus_out"
    jobs.pop()()
    control.sync()
    assert "phase=model_finished" in caplog.text
    assert "phase=recovery reason=focus_out" in caplog.text
    assert "private" not in caplog.text


def test_disabled_is_live_only_and_default_is_off(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    assert not control.enabled
    session = control.begin()
    session.receive("raw ")
    control.finish(session)
    entry.commit.assert_called_once_with("raw ")
    entry.begin_passage.assert_not_called()
    assert not jobs
    cleaner.clean.assert_not_called()


def test_preference_persists_independently_and_snapshots_session(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    session = control.begin()
    control.set_enabled(False)
    session.receive("hello ")
    control.finish(session)
    assert jobs  # session kept its on preference
    restored = CleanupMode(cleaner, entry, tmp_path / "cleanup-mode", jobs.append)
    assert not restored.enabled


def test_new_session_prevents_old_result_overwriting_live_words(tmp_path):
    control, _cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    first = control.begin()
    first.receive("old ")
    control.finish(first)
    second = control.begin()
    second.receive("new ")
    control.drain(second)
    jobs.pop()()
    control.sync()
    entry.replace_passage.assert_not_called()


def test_unsafe_replacement_keeps_cleaned_result_for_explicit_recovery(tmp_path):
    control, _cleaner, entry, jobs = mode(tmp_path)
    entry.replace_passage.return_value = False
    control.set_enabled(True)
    applied = MagicMock()
    control.on_applied = applied
    failed = control.on_failed = MagicMock()
    session = control.begin()
    session.receive("hello ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    failed.assert_called_once()
    assert control.result == "Hello."
    assert control.error
    applied.assert_not_called()
    entry.commit.assert_not_called()  # never inserts original twice


def test_empty_or_failed_stream_never_calls_model(tmp_path):
    control, cleaner, _entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    control.finish(control.begin())
    session = control.begin()
    session.receive("partial ")
    control.finish(session, failed=True)
    assert not jobs
    cleaner.clean.assert_not_called()


def test_quit_ignores_late_result(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    session = control.begin()
    session.receive("hello ")
    control.finish(session)
    control.shutdown()
    cleaner.cancel.assert_called_once()
    jobs.pop()()
    control.sync()
    entry.replace_passage.assert_not_called()
    assert not control.result


def test_cancel_failure_still_finalizes_preview_and_releases_word_producers(tmp_path):
    import pytest

    control, cleaner, entry, _jobs = mode(tmp_path)
    cleaner.cancel.side_effect = RuntimeError("cancellation failed")
    control.set_enabled(True)
    session = control.begin()
    session.receive("hello ")
    control.drain(session)
    with pytest.raises(RuntimeError):
        control.shutdown()
    assert session.closed
    assert not control.result
    entry.invalidate_passage.assert_called_with(session.token)


def test_busy_worker_keeps_only_latest_pending_request(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    for text in ("one ", "two ", "three "):
        session = control.begin()
        session.receive(text)
        control.finish(session)
    assert len(jobs) == 1
    jobs.pop()()
    control.sync()
    assert len(jobs) == 1
    jobs.pop()()
    control.sync()
    assert [call.args[0] for call in cleaner.clean.call_args_list] == ["one ", "three "]
    entry.replace_passage.assert_called_once()


def test_missing_cli_cannot_enable_cleanup(tmp_path):
    control, cleaner, _entry, _jobs = mode(tmp_path)
    cleaner.available = False
    control.set_enabled(True)
    assert not control.enabled
    assert "CLI" in control.error


def test_warmup_only_when_cleanup_is_enabled_and_on_saved_restart(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.prepare.assert_not_called()
    control.set_enabled(True)
    cleaner.prepare.assert_called_once()
    control.set_enabled(False)
    cleaner.prepare.assert_called_once()
    control.set_enabled(True)
    restored = CleanupMode(cleaner, entry, tmp_path / "cleanup-mode", jobs.append)
    assert restored.enabled
    assert cleaner.prepare.call_count == 3
    cleaner.clean.assert_not_called()


def test_sensitive_field_never_sends_transcript(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    entry.begin_passage.return_value = SimpleNamespace(sensitive=True)
    entry.begin_passage.side_effect = None
    control.set_enabled(True)
    session = control.begin()
    session.receive("secret ")
    control.finish(session)
    assert not jobs
    cleaner.clean.assert_not_called()


def test_save_failure_does_not_claim_preference_changed(tmp_path):
    from unittest.mock import patch

    control, _cleaner, _entry, _jobs = mode(tmp_path)
    with patch("pathlib.Path.write_text", side_effect=PermissionError):
        control.set_enabled(True)
    assert not control.enabled
    assert "saved" in control.error


def test_model_failure_keeps_live_words_and_sanitizes_unknown_error(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = ValueError("secret transcript or token")
    control.set_enabled(True)
    session = control.begin()
    session.receive("hello ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert "secret" not in control.error
    entry.replace_passage.assert_not_called()
    entry.invalidate_passage.assert_called_with(session.token)
    assert not control.result


def test_long_passage_stays_live_without_unbounded_cleanup_buffer(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    session = control.begin()
    session.receive("x" * 32001)
    control.finish(session)
    assert not jobs
    assert control.error
    cleaner.clean.assert_not_called()
    assert (
        sum(len(call.args[1]) for call in entry.commit_passage.call_args_list) == 32001
    )


@pytest.mark.parametrize("moved_before_finish", [True, False])
def test_moved_on_cleanup_goes_to_output_text_quietly(tmp_path, moved_before_finish):
    control, _cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    applied = control.on_applied = MagicMock()
    failed = control.on_failed = MagicMock()
    session = control.begin()
    session.receive("hello ")
    control.release(session)
    entry.release_passage.assert_called_once_with(session.token)
    session.token.abandoned = moved_before_finish
    control.finish(session)
    session.token.abandoned = True
    jobs.pop()()
    control.sync()
    assert control.transcript.text == "Hello. "
    assert "Output text" in control.status
    entry.replace_passage.assert_not_called()
    applied.assert_not_called()
    failed.assert_not_called()
    assert not control.error


def test_transcript_keeps_words_with_cleanup_off_and_nowhere_to_type(tmp_path):
    control, _cleaner, entry, _jobs = mode(tmp_path)
    entry.commit.return_value = False
    session = control.begin()
    session.receive("hello ")
    control.drain(session)
    assert control.transcript.text == "hello "
    entry.private_field = True
    session.receive("secret ")
    control.drain(session)
    assert control.transcript.text == "hello "


def test_transcript_takes_the_cleaned_text_even_if_the_field_cannot(tmp_path):
    control, _cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    entry.replace_passage.return_value = False
    session = control.begin()
    session.receive("hello ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert control.transcript.text == "Hello. "


def test_starting_a_dictation_clears_output_text(tmp_path):
    control, _cleaner, _entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    first = control.begin()
    first.receive("old words ")
    control.finish(first)
    jobs.pop()()
    control.sync()
    assert control.transcript.text == "Old words. "
    control.begin()  # Super+Z, before anything is said
    assert control.transcript.text == ""


def test_a_chosen_version_goes_to_output_text_and_later_answers_do_not_replace_it(
    tmp_path,
):
    control, _cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    session = control.begin()
    session.receive("hello ")
    control.finish(session)
    control.choose("Claude", "Hello there.")  # before the selected model answers
    jobs.pop()()
    control.sync()
    assert control.transcript.text == "Hello there. "
    assert control.chosen == "Claude"
    assert "Claude's" in control.status
    entry.replace_passage.assert_not_called()
    control.begin()
    assert control.chosen == ""


def test_prompt_command_strips_trigger_omits_context_and_inserts_plain_answer(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "  Red, green, blue.\n"
    control.set_enabled(True)
    applied = control.on_applied = MagicMock()
    session = control.begin()
    session.token.context = "untrusted text already in editor"
    session.receive("Prompt: list three colors ")
    control.finish(session)
    assert control.mode == PROMPT
    assert control.status == "Evaluating prompt…"
    jobs.pop()()
    control.sync()
    cleaner.clean.assert_called_once_with("list three colors", "", mode=PROMPT)
    entry.replace_passage.assert_called_once_with(
        session.token, "Prompt: list three colors ", "Red, green, blue."
    )
    assert control.status == "Answer inserted."
    assert control.diff == ()
    assert control.transcript.text == "Red, green, blue."
    assert control.result == ""
    applied.assert_called_once()


def test_prompt_mode_never_emits_no_edits_needed_even_on_identical_echo(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "Prompt: echo"
    applied = control.on_applied = MagicMock()
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: echo ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    entry.replace_passage.assert_called_once_with(
        session.token, "Prompt: echo ", "Prompt: echo"
    )
    assert control.status == "Answer inserted."
    assert "No edits" not in control.status
    applied.assert_called_once()


@pytest.mark.parametrize("answer", ["42", "Prompt: echo"])
def test_prompt_mode_moved_on_keeps_aside_quietly_without_no_edits_needed(
    tmp_path, answer
):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = f"  {answer}\n"
    applied = control.on_applied = MagicMock()
    failed = control.on_failed = MagicMock()
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: echo ")
    control.release(session)
    control.finish(session)
    session.token.abandoned = True
    jobs.pop()()
    control.sync()
    assert control.status == "You had moved on: the answer is in Output text."
    assert "No edits" not in control.status
    assert control.transcript.text == answer
    assert control.diff == ()
    assert control.error is None
    assert control.result == ""
    entry.replace_passage.assert_not_called()
    applied.assert_not_called()
    failed.assert_not_called()


def test_prompt_mode_moved_on_empty_answer_never_emits_no_edits_needed(tmp_path):
    control, cleaner, _entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = ""
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: echo ")
    control.finish(session)
    session.token.abandoned = True
    jobs.pop()()
    control.sync()
    assert "No edits" not in control.status
    assert control.status == ""


def test_prompt_mode_unavailable_delivery_offers_trimmed_answer_recovery(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "  Line 1\nLine 2  \n"
    entry.replace_passage.return_value = False
    applied = control.on_applied = MagicMock()
    failed = control.on_failed = MagicMock()
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: two lines ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert control.mode == PROMPT
    assert control.result == "Line 1\nLine 2"
    assert control.transcript.text == "Line 1\nLine 2"
    assert control.diff == ()
    assert control.error == "Original text kept. The answer is in Output text."
    entry.invalidate_passage.assert_called_with(session.token)
    failed.assert_called_once()
    applied.assert_not_called()


@pytest.mark.parametrize("spoken", ["prompt", "Prompt.", "Prompt,", "  prompt:  "])
def test_bare_prompt_skips_model_comparison_and_keeps_original_once(tmp_path, spoken):
    control, cleaner, entry, jobs = mode(tmp_path)
    control.comparison = MagicMock()
    failed = control.on_failed = MagicMock()
    control.set_enabled(True)
    session = control.begin()
    session.receive(spoken)
    control.finish(session)
    assert not jobs
    cleaner.clean.assert_not_called()
    control.comparison.start.assert_not_called()
    entry.invalidate_passage.assert_called_once_with(session.token)
    assert control.error == "No prompt text followed 'prompt'. Original text kept."
    failed.assert_called_once()


def test_prompt_trigger_ignored_when_cleanup_is_off(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    assert not control.enabled
    session = control.begin()
    session.receive("prompt explain TCP ")
    control.finish(session)
    entry.commit.assert_called_once_with("prompt explain TCP ")
    entry.begin_passage.assert_not_called()
    assert not jobs
    cleaner.clean.assert_not_called()


@pytest.mark.parametrize("spoken", ["prompt-based learning ", "promptly fix it "])
def test_non_trigger_words_stay_in_cleanup_mode(tmp_path, spoken):
    control, cleaner, _entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    session = control.begin()
    session.token.context = "surrounding editor text"
    session.receive(spoken)
    control.finish(session)
    jobs.pop()()
    control.sync()
    cleaner.clean.assert_called_once_with(
        spoken, "surrounding editor text", mode=CLEANUP
    )
    assert control.mode == CLEANUP
    assert control.status == "Cleanup applied."


def test_prompt_mode_unexpected_exception_uses_prompt_error_copy(tmp_path):
    control, cleaner, entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = RuntimeError("secret api key leaked")
    control.set_enabled(True)
    session = control.begin()
    session.receive("prompt say hi ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert (
        control.error == "Prompt failed. Check the model's sign-in; original text kept."
    )
    assert "secret" not in control.error
    entry.replace_passage.assert_not_called()


def test_prompt_mode_passes_identical_input_text_and_mode_to_comparison_and_choose(
    tmp_path,
):
    control, cleaner, _entry, jobs = mode(tmp_path)
    comparison = MagicMock()
    comparison.start.return_value = MagicMock()
    control.comparison = comparison
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "TCP is reliable."
    control.set_enabled(True)
    session = control.begin()
    session.token.context = "secret field text"
    session.receive("Prompt: explain TCP ")
    control.finish(session)
    comparison.start.assert_called_once_with("explain TCP", "", mode=PROMPT)
    jobs.pop()()
    control.sync()
    cleaner.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
    control.choose("Claude", "  TCP is a transport protocol.\n")
    assert (
        control.status
        == "Copied Claude's answer and put it in Output text. Paste to use it."
    )
    assert control.diff == ()
    assert control.transcript.text == "TCP is a transport protocol."


def test_queued_prompt_behind_busy_cleanup_updates_mode_and_status(tmp_path):
    control, cleaner, _entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    first = control.begin()
    first.receive("hello ")
    control.finish(first)
    assert control.mode == CLEANUP
    assert control.status == "Cleaning text…"
    second = control.begin()
    assert control.mode == CLEANUP
    second.receive("Prompt: hi ")
    control.finish(second)
    assert control.mode == PROMPT
    assert control.status == "Evaluating prompt…"
    assert len(jobs) == 1
    jobs.pop()()
    control.sync()
    assert len(jobs) == 1
    jobs.pop()()
    control.sync()
    assert cleaner.clean.call_args_list[-1].args == ("hi", "")
    assert cleaner.clean.call_args_list[-1].kwargs == {"mode": PROMPT}
    assert control.status == "Answer inserted."


def test_private_field_short_circuits_before_prompt_parsing_and_clears_transcript(
    tmp_path, caplog
):
    import logging

    caplog.set_level(logging.INFO, logger="nerd_dock.cleanup_mode")
    control, cleaner, entry, jobs = mode(tmp_path)
    control.set_enabled(True)
    # Case 1: sticky token.sensitive blocks drain even if live private_field turns False
    session = control.begin()
    session.token.sensitive = True
    entry.private_field = False
    session.receive("prompt my secret password ")
    control.drain(session)
    assert control.transcript.text == ""
    control.finish(session)
    assert not jobs
    cleaner.clean.assert_not_called()
    assert control.mode == CLEANUP
    assert control.transcript.text == ""
    assert "reason=sensitive mode=cleanup" in caplog.text
    assert "secret" not in caplog.text
    assert "mode=prompt" not in caplog.text

    # Case 2: live private_field at finish clears any already-drained transcript words
    session2 = control.begin()
    entry.private_field = False
    session2.receive("prompt partial secret ")
    control.drain(session2)
    assert control.transcript.text == "prompt partial secret "
    entry.private_field = True
    control.finish(session2)
    assert not jobs
    cleaner.clean.assert_not_called()
    assert control.transcript.text == ""
    assert "private field" in control.error


def test_overflow_and_stream_error_short_circuit_before_prompt_parsing(
    tmp_path, caplog
):
    import logging

    caplog.set_level(logging.INFO, logger="nerd_dock.cleanup_mode")
    control, cleaner, _entry, jobs = mode(tmp_path)
    failed = control.on_failed = MagicMock()
    control.set_enabled(True)
    s1 = control.begin()
    s1.receive("prompt " + "x" * 32000)
    control.finish(s1)
    assert "too long" in control.error
    assert "reason=overflow mode=cleanup" in caplog.text
    assert not jobs

    s2 = control.begin()
    s2.receive("prompt ")
    control.finish(s2, failed=True)
    assert "final words" in control.error
    assert "reason=stream_error mode=cleanup" in caplog.text
    assert failed.call_count == 1  # only overflow sounded; stream error already sounded
    cleaner.clean.assert_not_called()


def test_shutdown_drains_unread_results_and_resets_mode(tmp_path):
    control, cleaner, _entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "secret prompt answer"
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: reveal secret ")
    control.finish(session)
    assert control.mode == PROMPT
    jobs.pop()()  # worker puts result in _results before sync() runs
    assert not control._results.empty()
    control.shutdown()
    assert control._results.empty()
    assert control.mode == CLEANUP
    assert control.result == ""
    assert control.diff == ()
    assert control.transcript.text == ""


def test_prompt_mode_logs_metadata_only_with_mode_field(tmp_path, caplog):
    import logging

    caplog.set_level(logging.INFO, logger="nerd_dock.cleanup_mode")
    control, cleaner, _entry, jobs = mode(tmp_path)
    cleaner.clean.side_effect = None
    cleaner.clean.return_value = "TOP_SECRET_ANSWER_BODY"
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: TOP_SECRET_PROMPT_BODY ")
    control.finish(session)
    jobs.pop()()
    control.sync()
    assert "phase=started mode=prompt" in caplog.text
    assert "phase=model_finished mode=prompt" in caplog.text
    assert "phase=applied changed=True mode=prompt" in caplog.text
    assert "TOP_SECRET_PROMPT_BODY" not in caplog.text
    assert "TOP_SECRET_ANSWER_BODY" not in caplog.text


def test_best_cleaner_and_comparison_share_prompt_candidates_without_duplicates(
    tmp_path,
):
    from nerd_dock.best_cleanup import NAME, BestCleaner
    from nerd_dock.comparison import Comparison
    from nerd_dock.model_choice import ModelChoice
    from nerd_dock.model_switches import ModelSwitches
    from nerd_dock.text_diff import SAME

    def fake_model(name, answer):
        m = MagicMock(available=True)
        m.name = name
        m.clean.return_value = answer
        return m

    claude = fake_model("Claude", "Answer from Claude")
    codex = fake_model("Codex", "Answer from Codex")
    judge = MagicMock(available=True)
    judge.pick.return_value = (0, [0.8, 0.2])
    switches = ModelSwitches(tmp_path / "models-off")
    best = BestCleaner((claude, codex), judge, switches)
    choice = ModelChoice((claude, codex, best), tmp_path / "cleanup-model", NAME)
    comparison = Comparison(
        (claude, codex),
        tmp_path / "compare-mode",
        submit=lambda job: job(),
        primary=lambda: choice.selected,
        groups=(best,),
        switches=switches,
    )
    comparison.set_enabled(True)
    entry = MagicMock()
    entry.begin_passage.return_value = SimpleNamespace(
        sensitive=False, abandoned=False, context="untrusted field text"
    )
    entry.replace_passage.return_value = True
    control = CleanupMode(
        choice,
        entry,
        tmp_path / "cleanup-mode",
        submit=lambda job: job(),
        comparison=comparison,
    )
    control.set_enabled(True)
    session = control.begin()
    session.receive("Prompt: explain TCP ")
    control.finish(session)
    control.sync()
    claude.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
    codex.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
    assert control.status.startswith("Answer inserted. Jev picked Claude (80%)")
    results = {r.name: r for r in comparison.results}
    assert results["Claude"].diff == ((SAME, "Answer from Claude"),)
    assert results["Codex"].diff == ((SAME, "Answer from Codex"),)
    assert results["Claude"].picked is True
