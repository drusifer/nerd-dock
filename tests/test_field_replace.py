"""The BackSpace replacer and the engine hold: on as shipped, and inert when off.

The field, the IBus bus, the speech stream and the model are fakes, so no key
reaches a real application.
"""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import logging
from pathlib import Path
from unittest.mock import MagicMock, patch

import gi
import pytest

gi.require_version("IBus", "1.0")
from gi.repository import IBus

import nerd_dock
from nerd_dock import field_replace
from nerd_dock.box_memory import EXPIRY, Source
from nerd_dock.fix_match import Edit
from nerd_dock.ibus_engine import NerdDockEngine
from tests.test_fix_uat import PASSWORD, Desk

RELEASED = 1 << 30
OLD = "the smeshion ended. "
NEW = "the session ended. "
REMOVED = "smeshion ended. "  # back to the changed word; "the " stays
TYPED = "session ended. "
SAID = "fix smeshion to session "
SENT = "Fix sent to your box. Check it."
UNCERTAIN = "Your field may have changed. Check it: the old text may be gone."
NOT_REPLACED = "Not replaced. Delete the old text, then paste."
BACKSPACE_PAIR = [(IBus.KEY_BackSpace, 14, 0), (IBus.KEY_BackSpace, 14, RELEASED)]
EDIT = Edit(4, 12, "session")  # OLD: smeshion to session


class Box(Desk):
    """A desk that records the order of keys and text, with a hand-run timer."""

    def __init__(self, tmp_path, monkeypatch, preview: bool = True) -> None:
        super().__init__(tmp_path, preview=preview)
        self.timers: list = []
        monkeypatch.setattr(
            field_replace.GLib,
            "timeout_add",
            lambda _ms, done: self.timers.append(done),
        )
        self.now = [0.0]
        self.entry.memory._clock = lambda: self.now[0]
        self.applied = self.control.on_applied = MagicMock()
        self.failed = self.control.on_failed = MagicMock()

    @property
    def keys(self) -> list:
        return [c.args for c in self.field.forward_key_event.call_args_list]

    def tick(self) -> None:
        self.timers.pop()()
        self.dictation.sync()

    def dictate(self, words: str = OLD) -> None:
        self.say(words, words.strip())
        del self.entered[:]

    def fix(self, said: str = SAID, **kwargs) -> None:
        self.say(said, **kwargs)

    def start_fix(self, said: str = SAID, report: str | None = None) -> None:
        """Speak a `fix`, leaving any removal in its wait."""
        self.dictation.start()
        if report is not None:
            self.report(report)
        self.stream.receive(said)
        self.dictation.sync()
        if self.before_replacing:  # the box changes after it was read
            real = self.entry.memory.source

            def read(spoken: str = "", landed: str = ""):
                source = real(spoken, landed)
                self.before_replacing()
                return source

            self.entry.memory.source = read
        self.dictation.stop()
        self.dictation.sync()

    before_replacing = None

    def press(self, keyval: int, state: int = 0) -> None:
        NerdDockEngine.do_process_key_event(self.field, keyval, 0, state)


@pytest.fixture
def on(monkeypatch):
    """Switched on, with the hold that goes with it."""
    monkeypatch.setattr(field_replace, "ENABLED", True)
    monkeypatch.setattr(Box, "held", True)


@pytest.fixture
def box(tmp_path, monkeypatch, on):
    desk = Box(tmp_path, monkeypatch)
    desk.dictate()
    return desk


@pytest.fixture
def off(monkeypatch):
    """Switched off, as after a wrong removal or an expired acceptance."""
    monkeypatch.setattr(field_replace, "ENABLED", False)


def test_it_ships_on_and_only_one_module_can_remove_text():
    assert field_replace.ENABLED is True
    sources = {
        path.name: path.read_text()
        for path in Path(nerd_dock.__file__).parent.glob("*.py")
    }
    assert [n for n, s in sources.items() if ".forward_key_event(" in s] == [
        "field_replace.py"
    ]
    assert not [n for n, s in sources.items() if ".delete_surrounding_text(" in s]
    assert "ENABLED = True\n" in sources["field_replace.py"]
    assert "environ" not in sources["field_replace.py"]


@pytest.mark.parametrize("report", [OLD, None])
def test_off_never_deletes_and_never_holds_the_engine(
    tmp_path, monkeypatch, off, report
):
    desk = Box(tmp_path, monkeypatch)
    desk.dictate()  # Desk.say asserts that the input method was given back
    assert desk.engine_name == "xkb:us::eng"
    desk.fix(report=report)
    assert desk.engine_name == "xkb:us::eng"
    assert not desk.control.holding_engine
    assert not desk.timers
    assert desk.clipboard == [NEW]
    desk.assert_nothing_removed()


def test_off_never_deletes_even_a_target_that_could_be_replaced(
    tmp_path, monkeypatch, off
):
    desk = Box(tmp_path, monkeypatch)
    desk.start_fix(report=OLD)
    assert desk.control.error == NOT_REPLACED
    assert not desk.timers
    desk.assert_nothing_removed()


def test_the_old_text_is_backspaced_then_the_correction_entered(box):
    box.start_fix()
    assert box.keys == BACKSPACE_PAIR * len(REMOVED)  # "the " is not touched
    assert box.entered == []  # not before the app has had the keys
    assert box.control.processing
    box.press(IBus.KEY_BackSpace)  # an echo of ours
    NerdDockEngine.do_reset(box.field)  # some apps reset on BackSpace
    box.tick()
    assert box.entered == [TYPED]  # only the changed word and what followed
    assert box.control.status == SENT
    assert box.control.error is None
    assert box.control.old_text == OLD
    assert box.control.result == NEW
    assert box.control.said == SAID.strip()
    assert box.control.transcript.text == NEW
    assert box.clipboard == []
    assert box.entry.memory.target() == NEW
    box.applied.assert_called_once()
    box.failed.assert_not_called()
    box.field.delete_surrounding_text.assert_not_called()


def test_an_app_report_is_replaced_too(box):
    box.entry.memory.disturbed()  # a hand edit
    edited = "hand edit: the smeshion ended. "
    box.start_fix(report=edited)
    assert box.keys == BACKSPACE_PAIR * len(REMOVED)  # the hand edit stays
    box.tick()
    assert box.control.status == SENT
    assert box.entered == [TYPED]
    assert box.entry.memory.target() == "hand edit: " + NEW


def assert_refused(box, error: str = NOT_REPLACED) -> None:
    assert box.keys == []
    assert not box.timers
    assert box.control.error.startswith(error)
    assert box.control.old_text == ""
    assert box.clipboard  # the correction is handed over to paste
    assert TYPED not in "".join(box.entered)  # no correction; spoken words may land
    box.applied.assert_not_called()
    box.field.delete_surrounding_text.assert_not_called()


def test_a_report_ending_with_an_earlier_identical_command_forwards_no_key(box):
    """SEC-012: the stripped words were older text, not the preview."""
    box.start_fix(report=OLD + SAID)
    assert_refused(box)


@pytest.mark.parametrize(
    "change",
    [
        lambda box: box.press(IBus.KEY_a),
        lambda box: NerdDockEngine.do_reset(box.field),
        lambda box: NerdDockEngine.do_focus_out(box.field),
        lambda box: box.report("the smesh"),  # a click moved the cursor
        lambda box: setattr(NerdDockEngine, "current", object()),
        lambda box: box.now.__setitem__(0, EXPIRY + 1),
    ],
    ids=["key", "reset", "focus_out", "cursor", "other_engine", "expired"],
)
def test_a_change_since_the_target_was_read_forwards_no_key(box, change):
    box.before_replacing = lambda: change(box)
    box.start_fix()
    assert_refused(box)


UNSAFE = [
    "one\ntwo ",
    "one\ttwo ",
    "bell\x07 ",
    "joined\N{ZERO WIDTH JOINER} ",
    "cafe\N{COMBINING ACUTE ACCENT} ",
    "line\N{LINE SEPARATOR}two ",
    "party \N{PARTY POPPER} ",
]
UNSAFE_IDS = ["newline", "tab", "control", "format", "mark", "separator", "emoji"]


@pytest.mark.parametrize("tail", UNSAFE, ids=UNSAFE_IDS)
def test_text_after_the_match_that_may_not_be_one_backspace_each_forwards_no_key(
    box, tail
):
    box.entry.memory.disturbed()
    box.entry.commit("the smeshion " + tail)
    del box.entered[:]
    box.start_fix()
    assert_refused(box)


@pytest.mark.parametrize("prefix", UNSAFE, ids=UNSAFE_IDS)
def test_text_before_the_match_is_neither_removed_nor_checked(box, prefix):
    box.entry.memory.disturbed()
    box.entry.commit(prefix + "the smeshion ended. ")
    del box.entered[:]
    box.start_fix()
    assert box.keys == BACKSPACE_PAIR * len(REMOVED)
    assert box.control.replacer.busy
    box.tick()
    assert box.entered == [TYPED]
    assert box.entry.memory.target() == prefix + NEW


def test_too_much_text_to_remove_forwards_no_key(box):
    box.entry.memory.disturbed()
    box.entry.commit("smeshion" + " x" * 997)  # 2002 characters to remove
    del box.entered[:]
    box.start_fix()
    assert_refused(box)


def test_a_long_box_whose_match_is_recent_is_still_replaced(box):
    box.entry.memory.disturbed()
    box.entry.commit("x " * 5000 + OLD)  # far over 2,000, but the match is near the end
    del box.entered[:]
    box.start_fix()
    assert box.keys == BACKSPACE_PAIR * len(REMOVED)
    box.tick()
    assert box.entered == [TYPED]


def test_an_unsafe_correction_forwards_no_key(box):
    box.start_fix("fix smeshion to session\N{PARTY POPPER} ")
    assert_refused(box)


def test_exactly_2000_characters_are_removed(box):
    box.entry.memory.disturbed()
    box.entry.commit("smeshion" + " x" * 996)  # 2000 characters, all removed
    del box.entered[:]
    box.start_fix("fix smeshion to y ")
    assert len(box.keys) == 4000
    box.tick()
    assert box.entered == ["y" + " x" * 996]


@pytest.fixture
def bare(tmp_path, monkeypatch, on):
    """An app with no inline preview: the spoken words land in the box as text."""
    desk = Box(tmp_path, monkeypatch, preview=False)
    desk.dictate()
    return desk


def landed_token(desk, said: str = SAID):
    """The passage of a `fix` already in the box, and what the box then holds."""
    token = desk.entry.begin_passage()
    desk.entry.commit_passage(token, said)
    return token, desk.entry.memory.source(said, said)


def test_landed_words_are_removed_with_the_old_tail_in_one_run(bare):
    bare.start_fix()
    assert bare.entered == [SAID]  # the app took the words as ordinary text
    assert bare.keys == BACKSPACE_PAIR * (len(SAID) + len(REMOVED))
    assert bare.control.replacer.busy
    bare.press(IBus.KEY_BackSpace)  # an echo of ours
    NerdDockEngine.do_reset(bare.field)  # some apps reset on BackSpace
    bare.tick()
    assert bare.entered == [SAID, TYPED]  # only the corrected tail is entered
    assert bare.control.status == SENT
    assert bare.control.error is None
    assert bare.control.old_text == OLD  # the earlier text, without the spoken words
    assert bare.control.result == NEW
    assert bare.clipboard == []
    assert bare.entry.memory.target() == NEW  # the box memory is the corrected text
    bare.applied.assert_called_once()
    bare.failed.assert_not_called()
    bare.field.delete_surrounding_text.assert_not_called()


def test_a_second_fix_builds_on_the_first_one_in_a_bare_app(bare):
    bare.start_fix()
    bare.tick()
    bare.start_fix("fix ended to finished ")
    assert bare.keys[-2 * len("ended. " + "fix ended to finished ") :] == (
        BACKSPACE_PAIR * len("ended. " + "fix ended to finished ")
    )
    bare.tick()
    assert bare.entry.memory.target() == "the session finished. "


def test_a_report_in_a_bare_app_is_replaced_too(bare):
    bare.entry.memory.disturbed()  # a hand edit
    bare.dictation.start()
    bare.stream.receive(SAID)
    bare.dictation.sync()
    bare.report("hand edit: " + OLD + SAID)  # the app reports after the words
    bare.dictation.stop()
    bare.dictation.sync()
    assert bare.keys == BACKSPACE_PAIR * (len(SAID) + len(REMOVED))
    bare.tick()
    assert bare.entered == [SAID, TYPED]
    assert bare.entry.memory.target() == "hand edit: " + NEW


def test_the_spoken_words_stay_when_a_bare_app_is_refused(tmp_path, monkeypatch, off):
    desk = Box(tmp_path, monkeypatch, preview=False)
    desk.dictate()
    desk.start_fix()
    assert desk.keys == []
    assert desk.entered == [SAID]
    assert desk.control.error.startswith("Couldn't safely read your box.")
    assert desk.control.error.endswith("Also delete the spoken words.")
    assert desk.clipboard == [NEW]
    desk.assert_nothing_removed()


@pytest.mark.parametrize(
    "change",
    [
        lambda box: box.press(IBus.KEY_a),
        lambda box: NerdDockEngine.do_reset(box.field),
        lambda box: NerdDockEngine.do_focus_out(box.field),
        lambda box: box.report("the smesh"),  # a click moved the cursor
        lambda box: setattr(NerdDockEngine, "current", object()),
        lambda box: box.now.__setitem__(0, EXPIRY + 1),
    ],
    ids=["key", "reset", "focus_out", "cursor", "other_engine", "expired"],
)
def test_a_change_before_the_removal_forwards_no_key_in_a_bare_app(bare, change):
    bare.before_replacing = lambda: change(bare)
    bare.start_fix()
    assert bare.keys == []
    assert not bare.timers
    assert bare.entered == [SAID]
    assert bare.control.error.endswith("Also delete the spoken words.")
    bare.field.delete_surrounding_text.assert_not_called()


@pytest.mark.parametrize("between", ["key", "reset", "focus_out"])
def test_a_change_between_two_spoken_chunks_forwards_no_key(bare, between):
    bare.dictation.start()
    bare.stream.receive("fix smeshion ")
    bare.dictation.sync()
    {
        "key": lambda: bare.press(IBus.KEY_a),
        "reset": lambda: NerdDockEngine.do_reset(bare.field),
        "focus_out": lambda: NerdDockEngine.do_focus_out(bare.field),
    }[between]()
    bare.stream.receive("to session ")
    bare.dictation.sync()
    bare.dictation.stop()
    bare.dictation.sync()
    assert bare.keys == []
    assert not bare.timers
    bare.field.delete_surrounding_text.assert_not_called()


def test_older_identical_words_are_not_cut_in_a_bare_app(bare):
    """SEC-012: the exact end of the box is removed, never a search for the words."""
    bare.entry.memory.disturbed()
    bare.entry.commit(SAID + OLD)
    del bare.entered[:]
    bare.start_fix()
    assert bare.keys == BACKSPACE_PAIR * (len(SAID) + len(REMOVED))
    bare.tick()
    assert bare.entry.memory.target() == SAID + NEW  # the older words are untouched


def test_a_removal_interrupted_after_the_first_key_is_uncertain_in_a_bare_app(bare):
    bare.start_fix()
    bare.press(IBus.KEY_a)
    bare.tick()
    assert bare.entered == [SAID]  # nothing is committed
    assert bare.control.error == UNCERTAIN
    assert bare.control.old_text == OLD
    assert bare.control.unsent == NEW
    bare.failed.assert_called_once()
    bare.applied.assert_not_called()
    assert bare.entry.memory.target() is None  # SEC-013: forgotten before the keys


def refuse_directly(desk, token, source, caplog) -> str:
    caplog.set_level(logging.INFO, logger="nerd_dock.field_replace")
    results: list = []
    desk.control.replacer.replace_box(token, source, EDIT, results.append)
    assert results == [field_replace.Replacement.UNTOUCHED]
    assert desk.keys == []
    assert not desk.timers
    assert "smeshion" not in caplog.text
    assert "session" not in caplog.text
    return caplog.records[-1].getMessage()


def reason_of(desk, token, source, caplog) -> str:
    return refuse_directly(desk, token, source, caplog).rsplit("reason=", 1)[1]


def test_no_words_forwards_no_key_and_says_so(bare, caplog):
    token, source = landed_token(bare)
    token.landed = ""  # neither a live preview nor words that landed
    assert reason_of(bare, token, source, caplog) == "no_words"


def test_a_tail_of_another_length_is_no_words(bare, caplog):
    token, source = landed_token(bare)
    token.landed = SAID + "more "
    assert reason_of(bare, token, source, caplog) == "no_words"


def test_a_preview_and_landed_words_together_are_mixed_words(bare, caplog):
    token, source = landed_token(bare)
    token.valid = token.preedit_active = True
    assert reason_of(bare, token, source, caplog) == "mixed_words"


def test_a_passage_without_an_engine_is_no_engine(bare, caplog):
    token, source = landed_token(bare)
    token.engine = None
    assert reason_of(bare, token, source, caplog) == "no_engine"


def test_text_that_was_not_read_from_the_box_is_no_box_text(bare, caplog):
    token, _ = landed_token(bare)
    assert reason_of(bare, token, Source(OLD, False), caplog) == "no_box_text"


def test_a_source_that_may_not_end_at_the_cursor_is_refused(bare, caplog):
    token, source = landed_token(bare)
    source = Source(source.text, True, False, source.mark, source.tail)
    assert reason_of(bare, token, source, caplog) == "target_not_at_cursor"


def test_a_private_passage_is_refused_by_name(bare, caplog):
    token, source = landed_token(bare)
    token.sensitive = True
    assert reason_of(bare, token, source, caplog) == "private_field"


def test_a_key_since_the_read_is_state_changed(bare, caplog):
    token, source = landed_token(bare)
    bare.press(IBus.KEY_a)
    assert reason_of(bare, token, source, caplog) == "state_changed"


def test_off_is_the_reason_while_off(bare, monkeypatch, caplog):
    token, source = landed_token(bare)
    monkeypatch.setattr(field_replace, "ENABLED", False)
    assert reason_of(bare, token, source, caplog) == "off"


def test_the_tail_counts_toward_the_limit(bare):
    bare.entry.memory.disturbed()
    bare.entry.commit("smeshion" + " x" * 990)  # 1988 to remove, 2012 with the tail
    del bare.entered[:]
    bare.start_fix()
    assert bare.keys == []
    assert bare.control.error.endswith("Also delete the spoken words.")


def test_an_unsafe_correction_forwards_no_key_in_a_bare_app(bare):
    bare.start_fix("fix smeshion to session\N{PARTY POPPER} ")
    assert bare.keys == []
    assert bare.control.error.endswith("Also delete the spoken words.")


def test_remembered_text_is_never_a_deletion_target(box):
    box.entry.memory.disturbed()
    box.start_fix()
    assert_refused(box, "Couldn't safely read your box.")


def test_a_private_field_forwards_no_key(box):
    box.before_replacing = lambda: NerdDockEngine.do_set_content_type(
        box.field, PASSWORD, 0
    )
    box.start_fix()
    assert box.keys == []
    assert box.clipboard == []


def test_the_replacer_itself_refuses_a_private_field(box):
    token = box.entry.begin_passage()
    box.entry.commit_passage(token, SAID)
    source = box.entry.memory.source(SAID)
    token.sensitive = True
    results: list = []
    box.control.replacer.replace_box(token, source, EDIT, results.append)
    assert results == [field_replace.Replacement.UNTOUCHED]
    assert box.keys == []


@pytest.mark.parametrize(
    "said",
    ["fix zebra to horse ", "fix ", "fix smeshion to Smeshion ", "fix the test "],
)
def test_no_correction_forwards_no_key(box, said):
    box.fix(said)
    assert box.keys == []
    assert box.entered == [said]


def assert_uncertain(box) -> None:
    assert box.entered == []
    assert box.control.error == UNCERTAIN
    assert box.control.old_text == OLD
    assert box.control.unsent == NEW
    assert box.clipboard == []
    box.failed.assert_called_once()
    box.applied.assert_not_called()


@pytest.mark.parametrize(
    "interrupt",
    [
        lambda box: box.press(IBus.KEY_a),
        lambda box: box.press(IBus.KEY_Return),
        lambda box: NerdDockEngine.do_focus_out(box.field),
        lambda box: NerdDockEngine.do_disable(box.field),
        lambda box: NerdDockEngine.do_set_content_type(box.field, PASSWORD, 0),
        lambda box: setattr(NerdDockEngine, "current", object()),
    ],
    ids=["key", "enter", "focus_out", "disable", "private", "other_engine"],
)
def test_an_interruption_after_the_keys_is_uncertain_and_commits_nothing(
    box, interrupt
):
    box.start_fix()
    interrupt(box)
    box.tick()
    assert_uncertain(box)


def test_modifiers_and_the_talk_shortcut_do_not_interrupt(box):
    box.start_fix()
    box.press(IBus.KEY_Shift_L)
    box.press(IBus.KEY_z, int(IBus.ModifierType.SUPER_MASK))
    box.tick()
    assert box.entered == [TYPED]


def test_a_new_dictation_during_the_wait_is_uncertain_at_once(box):
    box.start_fix()
    box.dictation.start()
    assert_uncertain(box)
    box.timers.pop()()  # the late timer does nothing
    assert box.entered == []
    box.failed.assert_called_once()
    box.dictation.stop()


def test_the_next_dictation_after_that_clears_the_recovery_texts(box):
    box.start_fix()
    box.press(IBus.KEY_a)
    box.tick()
    box.dictation.start()
    assert (box.control.old_text, box.control.unsent) == ("", "")
    box.dictation.stop()


def test_quit_during_the_wait_commits_nothing_and_warns(box):
    box.start_fix()
    box.dictation.shutdown()
    assert box.control.quit_warning == UNCERTAIN
    assert box.engine_name == "xkb:us::eng"
    assert (box.control.old_text, box.control.unsent) == ("", "")
    box.timers.pop()()
    assert box.entered == []
    assert box.clipboard == []


def test_a_pick_while_the_keys_are_going_is_ignored(box):
    box.start_fix()
    box.control.choose("Claude", "something else")
    box.tick()
    assert box.control.status == SENT
    assert box.entered == [TYPED]


def test_removal_logs_phases_without_any_text_and_nothing_from_a_key(box, caplog):
    caplog.set_level(logging.DEBUG, logger="nerd_dock")
    box.start_fix()
    caplog.clear()
    box.press(IBus.KEY_q)
    assert caplog.records == []  # C1
    box.tick()
    assert "smeshion" not in caplog.text
    assert "session" not in caplog.text


def test_the_engine_is_held_for_30_seconds_then_given_back(box):
    assert EXPIRY == 30.0
    assert box.engine_name == "nerd-dock"
    assert box.control.holding_engine
    switches = box.entry._bus.set_global_engine_async.call_count
    box.press(IBus.KEY_a)
    box.now[0] = EXPIRY - 1
    box.dictation.start()  # already ours: no switch, so nothing is forgotten
    assert box.entry._bus.set_global_engine_async.call_count == switches
    box.dictation.stop()
    box.dictation.sync()
    assert box.engine_name == "nerd-dock"
    box.now[0] = EXPIRY + 1
    box.dictation.sync()
    assert box.engine_name == "xkb:us::eng"
    assert box.entry.memory.target() is None


@pytest.mark.parametrize(
    "end",
    [
        lambda box: box.control.set_enabled(False),
        lambda box: NerdDockEngine.do_set_content_type(box.field, PASSWORD, 0),
        lambda box: box.dictation.shutdown(),
    ],
    ids=["cleanup_off", "private_field", "quit"],
)
def test_the_hold_ends_at_once(box, end):
    end(box)
    box.dictation.sync()
    assert box.engine_name == "xkb:us::eng"


def test_nothing_delivered_means_no_hold(tmp_path, monkeypatch, on):
    desk = Box(tmp_path, monkeypatch)
    desk.dictation.start()
    desk.dictation.stop()
    desk.dictation.sync()
    assert desk.engine_name == "xkb:us::eng"


def test_two_dictations_are_one_target(box):
    box.dictate("It was long. ")
    box.start_fix()
    assert box.keys == BACKSPACE_PAIR * len(REMOVED + "It was long. ")
    box.control.replacer.abort()


def test_a_late_report_ending_with_the_command_forwards_no_key(box):
    """SEC-012 and 17.2: a report arriving after the read is refused at replacement."""
    box.before_replacing = lambda: box.report(OLD + SAID)
    box.start_fix()
    assert_refused(box)


@pytest.mark.parametrize("when", ["before_the_dictation", "after_the_read"])
def test_a_reported_selection_forwards_no_key(box, when):
    """17.4: BackSpace would remove the selection, wherever it is."""

    def select() -> None:
        with patch.object(IBus.Engine, "do_set_surrounding_text"):
            text = MagicMock(get_text=lambda: OLD)
            NerdDockEngine.do_set_surrounding_text(box.field, text, 7, 4)

    if when == "after_the_read":
        box.before_replacing = select
    else:
        select()
    box.start_fix()
    assert_refused(box)


def test_typed_text_ending_with_the_same_command_forwards_no_key(box):
    """SEC-012: words kept by an earlier `fix` are older text, not the preview."""
    box.entry.commit(SAID)
    del box.entered[:]
    box.start_fix()
    assert_refused(box)


def test_one_backspace_per_code_point_outside_ascii(box):
    old = "smeshion na\xefve\N{NO-BREAK SPACE}\N{EM DASH} 漢字 "
    box.entry.memory.disturbed()
    box.entry.commit(old)
    box.start_fix()
    assert box.keys == BACKSPACE_PAIR * len(old)
    box.control.replacer.abort()


def test_a_fix_after_an_aborted_removal_forwards_no_key(box):
    """SEC-013: the keys went, so that text is no longer in the box to delete."""
    box.start_fix()
    box.dictation.start()  # aborts the wait; the app echoed none of the keys
    box.dictation.stop()
    box.dictation.sync()
    sent = box.keys
    assert box.entry.memory.target() is None
    box.start_fix()
    assert box.keys == sent
    assert not box.control.replacer.busy
