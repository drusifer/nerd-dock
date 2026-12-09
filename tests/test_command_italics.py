"""NDOCK-18: `prompt` and `fix` words look different in Output text as they stream."""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

from unittest.mock import MagicMock

import gi
import pytest

gi.require_version("Adw", "1")
gi.require_version("Gtk", "4.0")
from gi.repository import Adw, Gdk, Gtk, Pango

from nerd_dock.app import NerdDockApp
from nerd_dock.transcript_view import TranscriptView
from nerd_dock.voice_command import trigger_state
from tests.test_fix_uat import Desk


@pytest.mark.parametrize(
    "partial", ["fix", "Fix ", "fix smeshion", "prompt", "Prompt: say hi", " fix. "]
)
def test_a_leading_trigger_is_heard(partial):
    assert trigger_state(partial) is True


@pytest.mark.parametrize(
    "partial",
    ["", "pro", "fixed it", "fix.py is broken", "please fix it", "prompts are"],
)
def test_anything_else_is_not(partial):
    assert trigger_state(partial) is False


def stream(desk: Desk, words: str) -> None:
    desk.stream.receive(words)
    desk.dictation.sync()


def close(desk: Desk) -> None:
    desk.dictation.stop()
    desk.dictation.sync()


def answer(desk: Desk) -> None:
    desk.jobs.pop()()
    desk.dictation.sync()


@pytest.fixture
def desk(tmp_path):
    desk = Desk(tmp_path)
    desk.cleaner.clean.return_value = "an answer"
    desk.dictation.start()
    return desk


def test_italic_from_the_trigger_until_the_answer_replaces_it(desk):
    assert not desk.control.command_heard
    stream(desk, "prompt ")
    assert desk.control.command_heard
    stream(desk, "say hi")
    close(desk)
    assert desk.control.command_heard  # still the streamed words
    answer(desk)
    assert desk.control.transcript.text == "an answer"
    assert not desk.control.command_heard


def test_italics_go_once_the_word_turns_out_to_be_something_else(desk):
    stream(desk, "fix")
    assert desk.control.command_heard
    stream(desk, "ed the roof")
    assert not desk.control.command_heard


@pytest.mark.parametrize("words", ["hello there ", "I will fix it "])
def test_ordinary_dictation_stays_plain(desk, words):
    stream(desk, words)
    assert not desk.control.command_heard


def test_cleanup_off_stays_plain(tmp_path):
    desk = Desk(tmp_path)
    desk.control.set_enabled(False)
    desk.dictation.start()
    stream(desk, "prompt say hi")
    assert not desk.control.command_heard


@pytest.mark.parametrize("words", ["prompt ", "fix "])
def test_kept_words_with_no_request_go_plain(desk, words):
    stream(desk, words)
    close(desk)
    assert desk.control.transcript.text == words
    assert not desk.control.command_heard


def test_kept_words_after_a_failed_answer_go_plain(desk):
    desk.cleaner.clean.return_value = ""
    stream(desk, "prompt say hi")
    close(desk)
    answer(desk)
    assert desk.control.transcript.text == "prompt say hi"
    assert not desk.control.command_heard


def test_fix_with_nothing_to_fix_goes_plain_at_once(desk):
    stream(desk, "fix the roof")
    close(desk)
    assert not desk.jobs  # kept as said: a fix asks no model
    assert not desk.control.command_heard


def test_a_chosen_version_is_plain(desk):
    stream(desk, "prompt say hi")
    close(desk)
    desk.control.choose("Claude", "prompt written by a model")
    assert not desk.control.command_heard


def test_the_next_dictation_starts_plain(desk):
    stream(desk, "prompt say hi")
    close(desk)
    desk.dictation.start()  # while the first answer is still due
    desk.dictation.sync()
    assert not desk.control.command_heard
    stream(desk, "hello")
    assert not desk.control.command_heard


def italic_text(view: TranscriptView) -> str:
    buffer = view.view.get_buffer()
    chars = []
    for offset in range(buffer.get_char_count()):
        tags = buffer.get_iter_at_offset(offset).get_tags()
        if any(t.get_property("style") == Pango.Style.ITALIC for t in tags):
            chars.append(buffer.get_text(*buffer.get_bounds(), False)[offset])
    return "".join(chars)


def test_the_view_styles_all_of_it_and_copies_plain_text():
    if not Gtk.init_check() or Gdk.Display.get_default() is None:
        pytest.skip("needs a display")
    Adw.init()
    copied: list[str] = []
    view = TranscriptView(copied.append)
    view.show_text("fix ", italic=True)
    view.show_text("fix this", italic=True)  # appended words too
    assert italic_text(view) == "fix this"
    view.copy_button.emit("clicked")
    assert copied == ["fix this"]
    view.show_text("fix this")  # same words, no longer a command
    assert italic_text(view) == ""
    view.show_text("fix", italic=True)
    view.show_text("the result")
    assert italic_text(view) == ""


def test_the_app_passes_the_style_to_the_window(desk):
    stream(desk, "prompt say hi")
    app = NerdDockApp(desk.dictation, MagicMock(hold=False), desk.control)
    app._window = app._actions = app._cleanup_action = MagicMock()
    app._refresh()
    app._window.show_transcript.assert_called_once_with("prompt say hi", italic=True)
