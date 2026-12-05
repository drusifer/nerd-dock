"""Sentence by sentence cleanup, with a fake model and manual workers."""

# ruff: noqa: S101

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nerd_dock.cleanup import CleanupError
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.sentence_cleanup import SentenceCleanup, SentenceMode

FIRST = "um we should move the meeting today. "
SECOND = "uh send the notes to the team please"


def model(text, _context):
    return "<" + text.strip() + ">"


def test_a_finished_sentence_is_sent_early_and_results_join_in_order():
    clean, jobs = MagicMock(side_effect=model), []
    passage = SentenceCleanup(clean, "Hi team,", jobs.append)
    passage.feed(FIRST)
    passage.feed(FIRST + SECOND)
    assert len(jobs) == 1
    jobs.pop()()
    assert passage.finish(FIRST + SECOND) == f"<{FIRST.strip()}> <{SECOND}>"
    assert clean.call_args_list[0].args == (FIRST, "Hi team,")
    assert clean.call_args_list[1].args == (SECOND, "Hi team, " + FIRST.strip())


def test_short_sentences_and_decimals_are_not_split():
    jobs = []
    passage = SentenceCleanup(model, "", jobs.append)
    passage.feed("Yes. ")
    passage.feed("Yes. It costs 3.5 ")
    assert not jobs
    passage.feed("Yes. It costs 3.5 million this year. ")
    assert len(jobs) == 1


def test_one_failed_sentence_fails_the_whole_passage():
    jobs = []
    clean = MagicMock(side_effect=[CleanupError("Timed out."), "Fine."])
    passage = SentenceCleanup(clean, "", jobs.append)
    passage.feed(FIRST)
    jobs.pop()()
    with pytest.raises(CleanupError, match="Timed out"):
        passage.finish(FIRST + SECOND)


def test_the_switch_is_off_by_default_and_saved(tmp_path):
    path = tmp_path / "sentence-mode"
    switch = SentenceMode(path)
    assert switch.start(model, "", print) is None
    switch.set_enabled(True)
    assert SentenceMode(path).enabled


def mode(tmp_path, **token):
    entry = MagicMock()
    entry.begin_passage.side_effect = lambda: SimpleNamespace(
        **{"sensitive": False, "abandoned": False, **token}
    )
    entry.replace_passage.return_value = True
    cleaner = MagicMock(available=True)
    cleaner.clean.side_effect = model
    switch = SentenceMode(tmp_path / "sentence-mode")
    switch.set_enabled(True)
    jobs = []
    control = CleanupMode(
        cleaner, entry, tmp_path / "cleanup-mode", jobs.append, sentences=switch
    )
    control.set_enabled(True)
    return control, cleaner, entry, jobs


def test_the_field_is_still_replaced_only_once_at_the_end(tmp_path):
    control, _cleaner, entry, jobs = mode(tmp_path)
    session = control.begin()
    session.receive(FIRST)
    control.drain(session)
    jobs.pop(0)()
    entry.replace_passage.assert_not_called()
    session.receive(SECOND + " ")
    control.finish(session)
    jobs.pop(0)()
    control.sync()
    entry.replace_passage.assert_called_once_with(
        session.token,
        FIRST + SECOND + " ",
        f"<{FIRST.strip()}> <{SECOND}> ",
    )


@pytest.mark.parametrize("reason", ["sensitive", "abandoned"])
def test_nothing_is_sent_from_a_private_or_left_field(tmp_path, reason):
    control, cleaner, _entry, jobs = mode(tmp_path, **{reason: True})
    session = control.begin()
    session.receive(FIRST)
    control.drain(session)
    assert not jobs
    cleaner.clean.assert_not_called()
