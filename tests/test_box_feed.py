"""What the IBus engine tells box memory, with a mocked engine."""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import gi

gi.require_version("IBus", "1.0")
from gi.repository import IBus

from nerd_dock.ibus_engine import IBusTextEntry, NerdDockEngine

RELEASED = 1 << 30
CONTROL = int(IBus.ModifierType.CONTROL_MASK)


def text_of(value: str):
    return SimpleNamespace(get_text=lambda: value)


class Feed(unittest.TestCase):
    def setUp(self) -> None:
        self.field = SimpleNamespace(
            _passage=None,
            _capabilities=1,
            _sensitive=False,
            _terminal=False,
            field_text=lambda: "",
            get_surrounding_text=MagicMock(),
            commit_text=MagicMock(),
            delete_surrounding_text=MagicMock(),
            forward_key_event=MagicMock(),
            update_preedit_text_with_mode=MagicMock(),
        )
        NerdDockEngine.current = self.field
        self.addCleanup(setattr, NerdDockEngine, "current", None)
        self.bus = MagicMock()
        self.entry = IBusTextEntry(self.bus)
        self.entry._active = True
        self.memory = self.entry.memory

    def report(self, text: str, cursor: int | None = None, anchor=None) -> None:
        cursor = len(text) if cursor is None else cursor
        anchor = cursor if anchor is None else anchor
        with patch.object(IBus.Engine, "do_set_surrounding_text") as parent:
            NerdDockEngine.do_set_surrounding_text(
                self.field, text_of(text), cursor, anchor
            )
        parent.assert_called_once()

    def press(self, keyval: int, state: int = 0) -> None:
        self.assertFalse(
            NerdDockEngine.do_process_key_event(self.field, keyval, 0, state)
        )


class TestBoxFeed(Feed):
    def test_commits_are_typed_text(self) -> None:
        self.entry.commit("hello ")
        self.assertEqual(self.memory.target(), "hello ")

    def test_only_text_before_the_cursor_with_nothing_selected(self) -> None:
        self.report("before after", cursor=6)
        self.assertEqual(self.memory.target(), "before")
        self.report("before after", cursor=6, anchor=0)
        self.assertIsNone(self.memory.target())

    def test_terminal_reports_are_ignored(self) -> None:
        self.report("earlier")
        NerdDockEngine.do_set_content_type(
            self.field, int(IBus.InputPurpose.TERMINAL), 0
        )
        self.assertIsNone(self.memory.target())
        self.report("$ prompt")
        self.assertIsNone(self.memory.target())

    def test_private_fields_record_nothing(self) -> None:
        self.entry.commit("before ")
        NerdDockEngine.do_set_content_type(self.field, 8, 0)
        self.report("hunter2")
        self.entry.commit("secret ")
        self.assertIsNone(self.memory.target())

    def test_keys_that_edit_leave_typed_text_not_intact(self) -> None:
        for keyval, state in (
            (IBus.KEY_a, 0),
            (IBus.KEY_Return, 0),
            (IBus.KEY_z, 0),  # C3: a typed z
            (IBus.KEY_z, CONTROL),  # C3: undo
        ):
            self.entry.commit("hello ")
            self.press(keyval, state)
            self.assertIsNone(self.memory.target(), (keyval, state))

    def test_modifiers_releases_and_the_talk_shortcut_do_not(self) -> None:
        self.entry.commit("hello ")
        for keyval, state in (
            (IBus.KEY_Shift_L, 0),
            (IBus.KEY_Control_R, 0),
            (IBus.KEY_Super_L, 0),
            (IBus.KEY_ISO_Level3_Shift, 0),
            (IBus.KEY_z, int(IBus.ModifierType.SUPER_MASK)),
            (IBus.KEY_Z, int(IBus.ModifierType.MOD4_MASK)),
            (IBus.KEY_a, RELEASED),
        ):
            self.press(keyval, state)
        self.assertEqual(self.memory.target(), "hello ")

    def test_focus_out_reset_and_disable_forget_the_field(self) -> None:
        for event in ("do_focus_out", "do_reset", "do_disable"):
            NerdDockEngine.current = self.field
            self.entry.commit("hello ")
            getattr(NerdDockEngine, event)(self.field)
            self.assertIsNone(self.memory.target(), event)


class TestDiscard(Feed):
    def dictate(self):
        token = self.entry.begin_passage()
        self.entry.commit_passage(token, "fix x ")
        return token

    def test_a_discarded_preview_is_never_entered_even_on_restore(self) -> None:
        token = self.dictate()
        self.entry.discard_passage(token)
        self.assertFalse(self.field.update_preedit_text_with_mode.call_args.args[2])
        self.entry.restore()
        self.field.commit_text.assert_not_called()
        self.field.delete_surrounding_text.assert_not_called()
        self.field.forward_key_event.assert_not_called()
        self.assertEqual(token.landed, "")

    def test_words_the_app_already_has_are_recorded_on_the_passage(self) -> None:
        finalized = self.dictate()
        self.entry.release_passage(finalized)
        self.press(IBus.KEY_Return)
        self.assertEqual(finalized.landed, "fix x ")
        by_app = self.dictate()
        NerdDockEngine.do_reset(self.field)
        self.assertEqual(by_app.landed, "fix x ")
        self.field._capabilities = 0
        self.assertEqual(self.dictate().landed, "fix x ")  # no preview possible

    def test_remembered_text_survives_the_restore_between_dictations(self) -> None:
        self.memory.remember("hello world ")
        self.entry.commit("hello world ")
        self.entry.restore()
        NerdDockEngine.do_disable(self.field)
        self.entry._active = True
        self.assertIsNone(self.memory.target())  # the field is forgotten
        self.assertEqual(self.memory.source().text, "hello world ")


if __name__ == "__main__":
    unittest.main()
