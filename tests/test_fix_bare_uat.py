"""Phase 5 acceptance: `fix` end to end in an app with no inline preview.

The fake app holds a real box: commits append to it and a forwarded BackSpace
removes its last character. Replacement is switched on for these tests only.
"""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

from unittest.mock import MagicMock

import gi
import pytest

gi.require_version("IBus", "1.0")
from gi.repository import IBus

from nerd_dock import field_replace
from nerd_dock.ibus_engine import TERMINAL_PURPOSE, NerdDockEngine
from tests.test_field_replace import RELEASED, SENT, Box
from tests.test_fix_uat import SURROUNDING

TYPED_BY_HAND = "Dear Bob. "
FIRST = ("The ", "smeshion ", "ended. ")
FIX = ("Fix ", "smeshion ", "to ", "session. ")
BEFORE = TYPED_BY_HAND + "".join(FIRST)
AFTER = TYPED_BY_HAND + "The session ended. "


@pytest.fixture(autouse=True)
def _switched_on(monkeypatch):
    monkeypatch.setattr(field_replace, "ENABLED", True)


class App(Box):
    """`silent` reports no text; `terminal` is ignored if it does; `reports` does."""

    def __init__(self, tmp_path, monkeypatch, kind: str) -> None:
        super().__init__(tmp_path, monkeypatch, preview=False)
        self.reports = kind != "silent"
        self.screen = TYPED_BY_HAND
        self.field._capabilities = SURROUNDING if self.reports else 0
        self.field.commit_text = self._insert
        self.field.forward_key_event = MagicMock(side_effect=self._key)
        if kind == "terminal":
            NerdDockEngine.do_set_content_type(self.field, TERMINAL_PURPOSE, 0)
        self.show()

    def _insert(self, text) -> None:
        assert self.engine_name == "nerd-dock"  # held, not restored
        self.screen += text.get_text()

    def _key(self, keyval: int, _code: int, state: int) -> None:
        assert self.engine_name == "nerd-dock"
        if keyval == IBus.KEY_BackSpace and not state & RELEASED:
            self.screen = self.screen[:-1]

    def show(self) -> None:
        if self.reports:
            self.report(self.screen)

    def talk(self, chunks, between=None) -> None:
        self.dictation.start()
        for number, chunk in enumerate(chunks):
            if number == 1 and between:
                between(self)
            self.stream.receive(chunk)
            self.dictation.sync()
            self.show()  # reports arrive after the commit
        self.dictation.stop()
        self.dictation.sync()
        while self.jobs:
            self.jobs.pop()()
            self.dictation.sync()


def typed_key(app: App) -> None:
    app.press(IBus.KEY_a)
    app.screen += "a "
    app.show()


def reset(app: App) -> None:
    NerdDockEngine.do_reset(app.field)


def focus_out(app: App) -> None:
    NerdDockEngine.do_focus_out(app.field)
    NerdDockEngine.do_focus_in(app.field)  # and back to the same box


EVENTS = [typed_key, reset, focus_out]


@pytest.mark.parametrize("kind", ["silent", "terminal", "reports"])
def test_only_the_wrong_word_changes_and_the_engine_is_never_restored(
    tmp_path, monkeypatch, kind
):
    app = App(tmp_path, monkeypatch, kind)
    app.talk(FIRST)
    assert app.screen == BEFORE
    app.talk(FIX)
    assert app.screen == TYPED_BY_HAND + "The "  # old tail and spoken words gone
    assert len(app.keys) == 2 * len("".join(FIX) + "smeshion ended. ")
    assert (app.restores, app.engine_name) == (0, "nerd-dock")
    app.tick()
    assert app.screen == AFTER
    assert app.control.status == SENT
    assert app.restores == 0


@pytest.mark.parametrize("kind", ["silent", "terminal"])
@pytest.mark.parametrize("event", EVENTS)
@pytest.mark.parametrize("when", ["between", "speaking"])
def test_without_a_report_a_disturbance_deletes_nothing(
    tmp_path, monkeypatch, kind, event, when
):
    app = App(tmp_path, monkeypatch, kind)
    app.talk(FIRST)
    if when == "between":
        event(app)
        app.talk(FIX)
    else:
        app.talk(FIX, between=event)
    assert app.keys == []
    assert not app.timers
    assert app.screen.startswith(BEFORE)


def test_a_key_while_speaking_deletes_nothing_in_a_reporting_app(tmp_path, monkeypatch):
    app = App(tmp_path, monkeypatch, "reports")
    app.talk(FIRST)
    app.talk(FIX, between=typed_key)
    assert app.keys == []
    assert app.screen == BEFORE + "Fix a smeshion to session. "


@pytest.mark.parametrize(
    ("event", "when", "expected"),
    [
        (typed_key, "between", AFTER + "a "),
        (reset, "between", AFTER),
        (reset, "speaking", AFTER),
        (focus_out, "between", AFTER),
    ],
)
def test_a_report_made_after_a_disturbance_proves_the_box_again(
    tmp_path, monkeypatch, event, when, expected
):
    """By design (ARCH section 4): a fresh report answers from the app's side."""
    app = App(tmp_path, monkeypatch, "reports")
    app.talk(FIRST)
    if when == "between":
        event(app)
        app.show()
        app.talk(FIX)
    else:
        app.talk(FIX, between=event)
    app.tick()
    assert app.screen == expected


@pytest.mark.parametrize("event", EVENTS)
def test_the_spoken_command_is_never_offered_back_as_a_correction(
    tmp_path, monkeypatch, event
):
    """ARCH 9b: a paste-only source never comes from searching for the words."""
    app = App(tmp_path, monkeypatch, "silent")
    app.talk(FIRST)
    app.talk(FIX, between=event)
    assert app.keys == []
    assert "session to session. " not in app.clipboard  # got: the command, "fixed"
