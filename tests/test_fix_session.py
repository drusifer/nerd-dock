"""A `fix` dictation from the last word to its one outcome: no model is asked."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import logging
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nerd_dock import field_replace, fix_delivery
from nerd_dock.box_memory import Source
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.fix_match import Edit
from nerd_dock.text_diff import changes
from nerd_dock.voice_command import CLEANUP, FIX

BOX = "  the smeshion ended. "
FIXED = "  the session ended. "
SAID = "Fix smeshion to session "
NOT_REPLACED = "Not replaced. Delete the old text, then paste."
NOT_READ = (
    "Couldn't safely read your box. This fixes my last dictation: check before pasting."
)


@pytest.fixture(autouse=True)
def _replacement_off(monkeypatch):
    """These expect delivery by paste: off must delete nothing and hold nothing."""
    monkeypatch.setattr(field_replace, "ENABLED", False)


class Run:
    """A controller with a real box memory and a mocked entry and model."""

    def __init__(self, tmp_path, answer="the session ended.") -> None:
        self.entry = MagicMock(private_field=False)
        self.entry.begin_passage.side_effect = lambda: SimpleNamespace(
            sensitive=False, context="field context", landed="", abandoned=False
        )
        self.entry.replace_passage.return_value = True
        self.cleaner = MagicMock(available=True, verdict="")
        self.cleaner.clean.return_value = answer
        self.jobs = []
        self.control = CleanupMode(
            self.cleaner, self.entry, tmp_path / "cleanup-mode", self.jobs.append
        )
        self.control.set_enabled(True)
        self.failed = self.control.on_failed = MagicMock()
        self.applied = self.control.on_applied = MagicMock()
        self.clipboard = []
        self.control.on_correction = self.clipboard.append
        self.memory = self.control.memory

    def say(self, words: str, failed: bool = False):
        session = self.control.begin()
        session.receive(words)
        self.control.finish(session, failed=failed)
        return session

    def answer(self) -> None:
        self.jobs.pop()()
        self.control.sync()


def test_a_correction_is_offered_by_paste_and_nothing_enters_the_field(tmp_path):
    run = Run(tmp_path)
    run.memory.reported(BOX)
    session = run.say(SAID)
    assert run.control.mode == FIX
    assert run.control.status == ""  # no waiting: nothing is asked of a model
    assert not run.jobs
    run.cleaner.clean.assert_not_called()
    run.entry.discard_passage.assert_called_once_with(session.token)
    run.entry.replace_passage.assert_not_called()
    run.entry.invalidate_passage.assert_not_called()
    run.entry.commit.assert_not_called()
    assert run.control.error == NOT_REPLACED
    assert run.control.transcript.text == FIXED
    assert run.control.result == FIXED
    assert run.control.diff == changes(BOX, FIXED)
    assert run.control.said == SAID.strip()
    assert run.clipboard == [FIXED]
    assert run.memory.remembered == FIXED
    run.failed.assert_called_once()
    run.applied.assert_not_called()


def test_it_also_applies_after_the_owner_moved_on(tmp_path):
    run = Run(tmp_path)
    run.memory.reported(BOX + SAID)
    session = run.control.begin()
    session.token.abandoned = True
    session.token.landed = SAID
    session.receive(SAID)
    run.control.finish(session)
    assert run.control.error == f"{NOT_REPLACED} Also delete the spoken words."
    assert run.clipboard == [FIXED]
    run.failed.assert_called_once()


def test_words_already_in_the_box_are_not_part_of_the_target(tmp_path):
    run = Run(tmp_path)
    session = run.control.begin()
    session.token.landed = SAID
    run.memory.reported(BOX + SAID)
    session.receive(SAID)
    run.control.finish(session)
    assert run.control.result == FIXED
    assert run.control.error.endswith("Also delete the spoken words.")


def test_without_a_readable_box_the_last_dictation_is_fixed(tmp_path):
    run = Run(tmp_path, answer="the smeshion ended.")
    run.say("the smeshion ended. ")
    run.answer()
    assert run.memory.remembered == "the smeshion ended. "
    run.say(SAID)
    assert run.control.error == NOT_READ
    assert run.clipboard == ["the session ended. "]
    run.failed.assert_called_once()
    run.say("fix ended to closed ")  # a second fix builds on the first
    assert run.clipboard[-1] == "the session closed. "
    assert run.memory.remembered == "the session closed. "
    run.cleaner.clean.assert_called_once()  # the first dictation only


def test_with_nothing_remembered_the_words_are_kept_as_dictated(tmp_path):
    run = Run(tmp_path)
    session = run.say("fix the failing test ")
    assert not run.jobs
    run.cleaner.clean.assert_not_called()
    run.entry.invalidate_passage.assert_called_with(session.token)
    assert run.control.status == "Nothing to fix"
    assert run.control.error is None
    assert run.memory.remembered == "fix the failing test "
    run.failed.assert_not_called()
    assert run.clipboard == []


def assert_words_kept(run: Run, session) -> None:
    run.entry.invalidate_passage.assert_called_with(session.token)
    run.entry.discard_passage.assert_not_called()
    run.entry.replace_passage.assert_not_called()
    run.cleaner.clean.assert_not_called()
    assert not run.jobs
    assert run.clipboard == []
    assert run.memory.remembered == "earlier "
    assert run.control.said == ""
    assert run.control.result == ""


@pytest.mark.parametrize(
    ("words", "box", "status"),
    [
        ("fix ", BOX, fix_delivery.BARE),
        ("fix the failing test ", BOX, fix_delivery.NO_REQUEST),
        ("fix smeshion ", BOX, fix_delivery.NO_REQUEST),
        ("fix smeshion to ", BOX, fix_delivery.NO_REQUEST),
        ("fix one two three four to five ", BOX, fix_delivery.OLD_TOO_LONG),
        ("fix zebra to horse ", BOX, fix_delivery.NO_MATCH),
        ("fix smeshion to Smeshion ", BOX, fix_delivery.CASE_ONLY),
        ("fix sesion to session ", FIXED, fix_delivery.NO_MATCH),  # already there
        ("fix teh to the ", BOX, fix_delivery.NO_MATCH),  # short words: exact only
    ],
)
def test_a_fix_that_changes_nothing_keeps_the_words_and_says_why(
    tmp_path, words, box, status
):
    run = Run(tmp_path)
    run.memory.remember("earlier ")
    run.memory.reported(box)
    session = run.say(words)
    assert run.control.status == status
    assert "Nothing changed" not in status
    assert status.endswith("Your words were kept.")
    assert run.control.error is None
    run.failed.assert_not_called()
    assert_words_kept(run, session)


def test_unconfirmed_words_are_not_fixed_and_an_oversized_box_is_not_searched(tmp_path):
    run = Run(tmp_path)
    run.memory.remember("earlier ")
    session = run.say(SAID, failed=True)
    assert "final words" in run.control.error
    assert_words_kept(run, session)
    run.memory.reported("smeshion " + "x" * 32000)
    session = run.say(SAID)
    assert run.control.status == fix_delivery.NO_MATCH
    assert_words_kept(run, session)


def test_a_private_field_reads_matches_and_remembers_nothing(tmp_path):
    run = Run(tmp_path)
    run.memory.remember("earlier ")
    run.memory.reported(BOX)
    run.entry.private_field = True
    run.say(SAID)
    run.cleaner.clean.assert_not_called()
    assert run.memory.remembered == "earlier "
    assert run.clipboard == []
    assert run.control.said == ""


def test_the_delivery_does_nothing_in_a_private_field_even_when_asked(tmp_path):
    entry, replacer, settled = MagicMock(), MagicMock(), []
    token = SimpleNamespace(landed="")
    fix_delivery.deliver(
        entry,
        token,
        Source(BOX, True, True),
        Edit(6, 14, "session"),
        True,
        replacer,
        settled.append,
    )
    entry.discard_passage.assert_called_once_with(token)
    replacer.replace_box.assert_not_called()
    assert settled == [fix_delivery.Outcome(error=fix_delivery.PRIVATE)]


def test_private_words_are_never_remembered_even_with_cleanup_off(tmp_path):
    run = Run(tmp_path)
    run.control.set_enabled(False)
    session = run.control.begin()
    run.entry.private_field = True
    session.receive("hunter2 ")
    run.control.drain(session)
    run.entry.private_field = False
    run.control.finish(session)
    assert run.memory.remembered == ""


def test_quit_forgets_what_was_said_and_remembered(tmp_path):
    run = Run(tmp_path)
    run.memory.reported(BOX)
    run.say(SAID)
    run.control.shutdown()
    assert run.control.said == ""
    assert run.control.result == ""
    assert run.memory.remembered == ""


@pytest.mark.parametrize(
    ("words", "failed", "remembered"),
    [
        ("plain words ", False, "plain words "),
        ("plain words ", True, "plain words "),
        ("", False, "earlier "),
    ],
)
def test_each_dictation_remembers_what_went_into_the_field(
    tmp_path, words, failed, remembered
):
    run = Run(tmp_path)
    run.memory.remember("earlier ")
    run.say(words, failed=failed)
    assert run.memory.remembered == remembered


def test_cleanup_off_still_remembers_and_fix_stays_ordinary_text(tmp_path):
    run = Run(tmp_path)
    run.control.set_enabled(False)
    run.say("fix this later ")
    assert run.memory.remembered == "fix this later "
    run.cleaner.clean.assert_not_called()


def test_an_applied_cleanup_is_what_is_remembered(tmp_path):
    run = Run(tmp_path, answer="Hello.")
    run.say("hello ")
    run.answer()
    assert run.memory.remembered == "Hello. "


def test_a_cleanup_pick_replaces_remembered_text_without_a_clipboard_write(tmp_path):
    run = Run(tmp_path, answer="Hello.")
    run.say("hello ")
    run.control.choose("Claude", "Hi.")
    assert run.memory.remembered == "Hi. "
    assert run.clipboard == []


def test_a_fix_never_reaches_a_model_even_with_models_to_compare(tmp_path):
    run = Run(tmp_path)
    run.control.comparison = MagicMock()
    run.memory.reported(BOX)
    run.say(SAID)
    run.say("fix zebra to horse ")
    run.control.comparison.start.assert_not_called()
    run.cleaner.clean.assert_not_called()
    assert not run.jobs


def test_picking_a_box_after_a_fix_changes_nothing(tmp_path):
    run = Run(tmp_path)
    run.memory.reported(BOX)
    run.say(SAID)
    status = run.control.status
    run.control.choose("Claude", FIXED)  # a click on the marked text
    assert run.control.status == status
    assert run.control.error == NOT_REPLACED
    assert run.clipboard == [FIXED]


def test_fix_logs_phases_without_any_text(tmp_path, caplog):
    caplog.set_level(logging.INFO, logger="nerd_dock")
    run = Run(tmp_path)
    run.memory.reported("the SECRET_TARGET.")
    run.say("fix SECRET_TARGET to SECRET_NEW ")
    assert "mode=fix" in caplog.text
    assert "SECRET" not in caplog.text
    assert run.control.mode != CLEANUP
