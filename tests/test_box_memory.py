"""The target table, report freshness and remembered text, without IBus."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

import pytest

from nerd_dock.box_memory import EXPIRY, BoxMemory, Source

FIELD = object()


def memory(typed=None, report=None, now=None):
    clock = now or [0.0]
    box = BoxMemory(clock=lambda: clock[0])
    if typed is not None:
        box.committed(FIELD, typed)
    if report is not None:
        box.reported(report)
    return box


@pytest.mark.parametrize(
    ("typed", "report", "target"),
    [
        # both: the longer if one ends with the other, otherwise none
        ("world ", "hello world ", "hello world "),
        ("hello world ", "world ", "hello world "),
        ("hello world", "hello\N{NO-BREAK SPACE}world", "hello\N{NO-BREAK SPACE}world"),
        ("hello world ", "something else", None),
        ("hello ", "", None),  # C4: an emptied box is not "ends with"
        # one of them
        ("typed ", None, "typed "),
        (None, "reported", "reported"),
        (None, "", ""),
        (None, None, None),
    ],
)
def test_target_table(typed, report, target):
    assert memory(typed, report).target() == target


def test_a_report_is_fresh_only_after_the_last_delivery_key_and_focus_change():
    box = memory(report="old")
    box.committed(FIELD, "new ")
    assert box.target() == "new "  # the delivery made the report stale
    box.reported("old new ")
    box.disturbed()
    assert box.target() is None  # a key: not intact, and the report is stale
    box.reported("edited by hand")
    assert box.target() == "edited by hand"
    box.reported(None)  # something is selected
    assert box.target() is None


def test_commits_after_a_disturbance_start_typed_text_again():
    box = memory("before ")
    box.disturbed()
    box.committed(FIELD, "after ")
    assert box.target() == "after "


def test_after_an_edit_the_text_before_it_is_typed_text_again():
    box = memory(report="hello old tail ")
    box.disturbed()  # the replacer forgets the old text before it sends keys
    box.committed(FIELD, "new tail ")
    box.kept_before("hello ")
    assert box.target() == "hello new tail "
    box.committed(FIELD, "more ")  # a later delivery adds to the whole text
    assert box.target() == "hello new tail more "


def test_nothing_is_kept_before_an_edit_that_was_not_entered():
    box = memory(report="hello old tail ")
    box.disturbed()
    box.kept_before("hello ")
    assert box.target() is None


def test_typed_text_belongs_to_one_field():
    box = memory("one ")
    box.committed(object(), "two ")
    assert box.target() == "two "


def test_typed_text_expires():
    now = [0.0]
    box = memory("hello ", now=now)
    now[0] = EXPIRY + 1
    assert box.target() is None


@pytest.mark.parametrize(
    ("typed", "report", "spoken", "target"),
    [
        (None, "Dear Sam, fix x ", "fix x ", "Dear Sam, "),
        (None, "Dear Sam, fix x", "fix x ", "Dear Sam, "),
        ("a fix x ", None, "fix x ", "a "),
        ("fix x ", "Dear Sam, fix x ", "fix x ", "Dear Sam, "),
        (None, "Dear fix x Sam", "fix x ", None),  # buried: the box is unreadable
        (None, "Dear Sam, ", "fix x ", "Dear Sam, "),
    ],
)
def test_the_spoken_command_is_never_part_of_the_target(typed, report, spoken, target):
    assert memory(typed, report).target(spoken) == target


def test_source_is_the_target_then_remembered_text_then_nothing():
    box = memory(report="in the box")
    assert box.source() == Source("in the box", True, at_cursor=True)
    box.remember("last dictation ")
    box.reported("   ")
    assert box.source() == Source("last dictation ", False)
    box.clear()
    assert box.source() == Source("", False)


def test_remembered_text_survives_leaving_the_field_but_not_quit():
    box = memory("typed ")
    box.remember("typed ")
    box.disturbed()
    assert box.remembered == "typed "
    box.clear()
    assert box.remembered == ""
    assert box.target() is None


@pytest.mark.parametrize(
    ("typed", "report", "at_cursor"),
    [
        (None, "Dear Sam, ", True),
        ("Dear Sam, ", None, True),
        (None, "Dear Sam, fix x ", False),  # SEC-012: older text may have been cut
        ("a fix x ", None, False),
    ],
)
def test_a_target_ends_at_the_cursor_only_if_nothing_was_cut(typed, report, at_cursor):
    assert memory(typed, report).source("fix x ").at_cursor is at_cursor


def test_remembered_text_is_never_at_the_cursor():
    box = memory()
    box.remember("last ")
    assert box.source().at_cursor is False


def test_a_source_stands_until_the_box_is_disturbed_or_changes():
    box = memory(report="in the box")
    source = box.source()
    assert box.still(source)
    box.reported("in the bo")  # a click moved the cursor
    assert not box.still(source)
    box.reported("in the box")
    assert box.still(source)
    box.disturbed()
    box.reported("in the box")
    assert not box.still(source)  # a key, even if the text reads the same


def test_a_delivery_is_recent_for_the_expiry_time_and_until_quit():
    now = [0.0]
    box = memory(now=now)
    assert not box.delivered_recently()
    box.committed(FIELD, "x")
    box.disturbed()  # a key does not shorten the time the input method is held
    assert box.delivered_recently()
    now[0] = EXPIRY + 1
    assert not box.delivered_recently()
    box.committed(FIELD, "y")
    box.clear()
    assert not box.delivered_recently()


def test_typed_text_and_the_hold_last_thirty_seconds():
    assert EXPIRY == 30.0


SPOKEN = "fix x to y "


@pytest.mark.parametrize(
    ("typed", "report", "text"),
    [
        ("Dear Sam, " + SPOKEN, None, "Dear Sam, "),
        (None, "Dear Sam, " + SPOKEN, "Dear Sam, "),
        (SPOKEN, "Dear Sam, " + SPOKEN, "Dear Sam, "),
        ("Dear Sam, fix\N{NO-BREAK SPACE}x to y ", None, "Dear Sam, "),
        (SPOKEN + SPOKEN, None, SPOKEN),  # exactly one copy: SEC-012
    ],
)
def test_landed_words_are_taken_off_the_end_of_the_text_before_the_cursor(
    typed, report, text
):
    source = memory(typed, report).source(SPOKEN, SPOKEN)
    assert (source.text, source.from_box, source.at_cursor) == (text, True, True)
    assert len(source.tail) == len(SPOKEN)
    assert source.text + source.tail == memory(typed, report).target()


def test_the_tail_is_the_boxs_own_characters():
    box = memory("Dear Sam, fix\N{NO-BREAK SPACE}x to y ")
    assert box.source(SPOKEN, SPOKEN).tail == "fix\N{NO-BREAK SPACE}x to y "


@pytest.mark.parametrize(
    ("typed", "report"),
    [
        ("to y ", None),  # a key came between two chunks, so only the second is typed
        ("Dear Sam, fix x to y more ", None),  # something came after the words
        (None, "Dear Sam, fix x "),  # a report that ends before the words
        ("Dear Sam, ", None),  # the words are not in the box at all
        (SPOKEN, "Dear Sam, fix x to y more "),
    ],
)
def test_without_the_landed_words_at_its_end_the_box_is_not_used(typed, report):
    box = memory(typed, report)
    box.remember("last dictation ")
    assert box.source(SPOKEN, SPOKEN) == Source("last dictation ", False)


def test_landed_words_with_nothing_before_them_leave_only_remembered_text():
    box = memory(SPOKEN)
    box.remember("last dictation ")
    assert box.source(SPOKEN, SPOKEN) == Source("last dictation ", False)
    assert memory(SPOKEN).source(SPOKEN, SPOKEN).text == ""


def test_a_landed_source_stands_until_the_box_is_disturbed_or_changes():
    box = memory(report="Dear Sam, " + SPOKEN)
    source = box.source(SPOKEN, SPOKEN)
    assert box.still(source)
    box.reported("Dear Sam, fix x")  # a click moved the cursor
    assert not box.still(source)
    box.reported("Dear Sam, " + SPOKEN)
    assert box.still(source)
    box.disturbed()
    box.reported("Dear Sam, " + SPOKEN)
    assert not box.still(source)


def test_a_landed_source_is_not_still_once_a_key_came_after_it():
    box = memory("Dear Sam, " + SPOKEN)
    source = box.source(SPOKEN, SPOKEN)
    box.disturbed()
    box.committed(FIELD, "Dear Sam, " + SPOKEN)
    assert not box.still(source)
