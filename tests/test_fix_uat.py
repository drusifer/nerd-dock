"""Sprint 5 phase 1 acceptance, replacement off: dictation, cleanup and text entry.

Only the field, the IBus bus, the speech stream and the model are fakes.
"""

# pytest assertions express test expectations, not application validation.
# ruff: noqa: S101

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import gi
import pytest

gi.require_version("IBus", "1.0")
from gi.repository import IBus

from nerd_dock import field_replace
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.dictation import Dictation
from nerd_dock.fix_delivery import NO_MATCH, NO_REQUEST
from nerd_dock.ibus_engine import IBusTextEntry, NerdDockEngine
from nerd_dock.stt_stream import STATE_RECORDING, STATE_STOPPED
from nerd_dock.voice_command import CLEANUP, PROMPT

NOT_REPLACED = "Not replaced. Delete the old text, then paste."
PREEDIT, SURROUNDING = 1, 32
PASSWORD = 8


class Stream:
    last_error = None
    state = STATE_STOPPED

    def __init__(self, receive) -> None:
        self.receive = receive

    def start(self) -> bool:
        self.state = STATE_RECORDING
        return True

    def stop(self) -> None:
        self.state = STATE_STOPPED


class Desk:
    """One focused field; `entered` is everything committed into it."""

    held = False  # True: the input method is expected to stay ours after delivery

    def __init__(self, tmp_path, preview: bool = True) -> None:
        self.entered: list[str] = []
        self.field = SimpleNamespace(
            _passage=None,
            _capabilities=SURROUNDING | (PREEDIT if preview else 0),
            _sensitive=False,
            _terminal=False,
            field_text=lambda: "",
            get_surrounding_text=MagicMock(),
            commit_text=lambda text: self.entered.append(text.get_text()),
            delete_surrounding_text=MagicMock(),
            forward_key_event=MagicMock(),
            update_preedit_text_with_mode=MagicMock(),
        )
        self.restores = 0
        bus = MagicMock()
        self.engine_name = "xkb:us::eng"
        bus.get_global_engine.return_value.get_name.side_effect = lambda: (
            self.engine_name
        )
        bus.set_global_engine_async.side_effect = self._switch(bus)
        bus.set_global_engine_async_finish.return_value = True
        self.entry = IBusTextEntry(bus)
        self.entry._factory = object()  # already registered
        NerdDockEngine.current = self.field
        self.cleaner = MagicMock(available=True, verdict="")
        self.jobs: list = []
        self.control = CleanupMode(
            self.cleaner,
            self.entry,
            tmp_path / "cleanup-mode",
            self.jobs.append,
            memory=self.entry.memory,
        )
        self.control.set_enabled(True)
        self.clipboard: list[str] = []
        self.control.on_correction = self.clipboard.append
        self.stream: Stream | None = None
        self.dictation = Dictation(self._new_stream, self.entry, self.control)

    def _switch(self, bus):
        def switch(name, _timeout, _cancel, done) -> None:
            self.engine_name = name
            if done:
                done(bus, None)
                return
            self.restores += 1
            NerdDockEngine.do_disable(self.field)

        return switch

    def _new_stream(self, receive) -> Stream:
        self.stream = Stream(receive)
        return self.stream

    def report(self, text: str) -> None:
        with patch.object(IBus.Engine, "do_set_surrounding_text"):
            NerdDockEngine.do_set_surrounding_text(
                self.field,
                SimpleNamespace(get_text=lambda: text),
                len(text),
                len(text),
            )

    def say(self, words: str, answer: str = "", report: str | None = None) -> None:
        """Open the mic, speak, close it, and let the model answer (`fix` has none)."""
        self.cleaner.clean.return_value = answer
        self.dictation.start()
        if report is not None:
            self.report(report)
        self.stream.receive(words)
        self.dictation.sync()
        self.dictation.stop()
        restores = self.restores
        self.dictation.sync()
        if self.jobs:
            # The engine stays ours, so the preview is not entered while we wait.
            assert self.restores == restores
            self.jobs.pop()()
        self.dictation.sync()
        assert (self.restores > restores) is not self.held

    def assert_nothing_removed(self) -> None:
        self.field.delete_surrounding_text.assert_not_called()
        self.field.forward_key_event.assert_not_called()


@pytest.fixture(autouse=True)
def _replacement_off(monkeypatch):
    """These expect delivery by paste: off must delete nothing and hold nothing."""
    monkeypatch.setattr(field_replace, "ENABLED", False)


@pytest.fixture(autouse=True)
def _forget_engine():
    yield
    NerdDockEngine.current = None


def test_the_engine_vfunc_that_feeds_reports_exists_in_the_installed_ibus():
    assert hasattr(IBus.Engine, "do_set_surrounding_text")


@pytest.mark.parametrize("report", ["the smeshion ended. ", None])
def test_fix_as_a_separate_dictation_after_the_engine_was_restored(tmp_path, report):
    desk = Desk(tmp_path)
    desk.say("the smeshion ended. ", "the smeshion ended.")
    assert desk.entered == ["the smeshion ended. "]
    desk.say("fix smeshion to session ", report=report)
    desk.cleaner.clean.assert_called_once()  # the first dictation; never the fix
    assert desk.entered == ["the smeshion ended. "]  # no command, no correction
    assert desk.clipboard == ["the session ended. "]
    expected = NOT_REPLACED if report else "Couldn't safely read your box."
    assert desk.control.error.startswith(expected)
    desk.assert_nothing_removed()


@pytest.mark.parametrize("preview", [True, False])
@pytest.mark.parametrize("report", ["Please look at CI. ", None])
@pytest.mark.parametrize(
    ("words", "status"),
    [
        ("Fix the failing test ", NO_REQUEST),
        ("Fix zebra to horse ", NO_MATCH),
    ],
)
def test_a_fix_with_no_match_enters_the_words_exactly_once(
    tmp_path, preview, report, words, status
):
    desk = Desk(tmp_path, preview=preview)
    desk.say("Please look at CI. ", "Please look at CI.")
    del desk.entered[:]
    desk.say(words, report=report)
    desk.cleaner.clean.assert_called_once()
    assert desk.entered == [words]
    assert desk.control.status == status
    assert desk.control.error is None
    assert desk.clipboard == []
    assert desk.entry.memory.remembered == "Please look at CI. "
    desk.assert_nothing_removed()


def test_without_a_preview_the_owner_is_told_to_delete_the_spoken_words(tmp_path):
    desk = Desk(tmp_path, preview=False)
    desk.say("the smeshion ended. ", "the smeshion ended.")
    del desk.entered[:]
    desk.say("fix smeshion to session ")
    assert desk.entered == ["fix smeshion to session "]
    assert desk.control.error.endswith("Also delete the spoken words.")
    assert desk.clipboard == ["the session ended. "]
    desk.assert_nothing_removed()


def test_a_password_field_reads_sends_and_remembers_nothing(tmp_path):
    desk = Desk(tmp_path)
    desk.say("hello world ", "hello world")
    desk.cleaner.clean.reset_mock()
    del desk.entered[:]
    NerdDockEngine.do_set_content_type(desk.field, PASSWORD, 0)
    desk.say("fix hunter two ", report="hunter2")
    desk.cleaner.clean.assert_not_called()
    assert desk.entered == ["fix hunter two "]
    assert desk.entry.memory.target() is None
    assert desk.entry.memory.remembered == "hello world "
    assert desk.control.transcript.text == ""
    assert desk.clipboard == []
    desk.assert_nothing_removed()


@pytest.mark.parametrize(
    ("words", "answer", "mode", "sent", "entered"),
    [
        ("hello there ", "Hello there.", CLEANUP, "hello there ", "Hello there. "),
        ("prompt say hi ", "Hi!", PROMPT, "say hi", "Hi!"),
    ],
)
def test_ordinary_dictation_and_prompt_are_unchanged(
    tmp_path, words, answer, mode, sent, entered
):
    desk = Desk(tmp_path)
    desk.say(words, answer, report="Existing text. ")
    desk.cleaner.clean.assert_called_once_with(sent, "", mode=mode)
    assert desk.entered == [entered]
    assert desk.control.error is None
    assert desk.clipboard == []
    desk.assert_nothing_removed()


@pytest.mark.parametrize(
    "words",
    [
        "fix smeshion with session ",
        "Fix Smeshion To Session. ",
        "fix zebra to horse ",
        "fix the failing test ",
        "fix one two three four to five ",
        "fix smeshion to Smeshion ",
        "fix ",
    ],
)
def test_a_fix_opens_no_connection_and_starts_no_process(tmp_path, monkeypatch, words):
    desk = Desk(tmp_path)
    desk.say("the smeshion ended. ", "the smeshion ended.")
    desk.cleaner.clean.reset_mock()

    def refuse(*_args, **_kwargs):
        raise AssertionError("a fix must stay on this machine")

    monkeypatch.setattr("socket.socket.connect", refuse)
    monkeypatch.setattr("socket.socket.connect_ex", refuse)
    monkeypatch.setattr("subprocess.Popen.__init__", refuse)
    desk.say(words, report="the smeshion ended. ")
    desk.cleaner.clean.assert_not_called()
    desk.assert_nothing_removed()


def test_the_matching_modules_import_nothing_that_could_reach_a_model():
    import ast
    import pathlib

    source = pathlib.Path(__file__).resolve().parent.parent / "nerd_dock"
    plain = {"re", "dataclasses", "difflib", "enum", "collections.abc"}
    ours = {"nerd_dock.box_memory", "nerd_dock.field_replace", "nerd_dock.fix_match"}
    for name in ("fix_match", "fix_delivery"):
        imported = set()
        for node in ast.walk(ast.parse((source / f"{name}.py").read_text())):
            if isinstance(node, ast.ImportFrom):
                imported.add(node.module)
            elif isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
        assert imported <= plain | ours, (name, imported - plain - ours)


def test_the_model_based_fix_is_gone_from_the_source_and_the_adapters():
    import pathlib
    import re

    source = pathlib.Path(__file__).resolve().parent.parent / "nerd_dock"
    assert not (source / "fix_command.py").exists()
    for path in source.glob("*.py"):
        assert not re.search(r"fix_command|keep_edges", path.read_text()), path
    for name in ("cleanup", "jev_judge", "model_race", "comparison"):
        text = (source / f"{name}.py").read_text()
        assert not re.search(r"\bFIX\b|\bfix\b", text), name
