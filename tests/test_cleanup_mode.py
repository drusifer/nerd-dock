"""Session-level cleanup: live words, final words, stale results and recovery."""

# Pytest assertions express test expectations; they are not runtime security checks.
# ruff: noqa: S101

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nerd_dock.cleanup_mode import CleanupMode


def mode(tmp_path):
    entry = MagicMock()
    entry.begin_passage.side_effect = lambda: SimpleNamespace(sensitive=False)
    entry.replace_passage.return_value = True
    cleaner = MagicMock(available=True)
    cleaner.clean.side_effect = lambda text, _context: text.strip().capitalize() + "."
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
    cleaner.clean.assert_called_once_with("hello world ", "")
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
