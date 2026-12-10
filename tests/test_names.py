"""The owner's names list reaches every model, since all share request_text."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from sayso.best_cleanup import BestCleaner
from sayso.cleanup import CleanupError, instructions, request_text
from sayso.cleanup_mode import CleanupMode
from sayso.first_cleanup import FirstCleaner
from sayso.model_switches import ModelSwitches
from sayso.names import BUILT_IN, MAX_CHARS, known_names


class TestNames(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "names.txt"
        for target, value in (
            ("sayso.names.NAMES_FILE", str(self.path)),
            ("sayso.names.BUILT_IN", BUILT_IN),  # other tests run without it
        ):
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_one_name_per_line_without_blanks_or_comments(self):
        self.path.write_text("# models\nClaude\n\n  Jev (heard as Kev) \n")
        self.assertEqual(known_names(), ["Claude", "Jev (heard as Kev)"])

    def test_the_list_goes_with_the_request_and_edits_apply_at_once(self):
        self.assertIn("SaySo", request_text("hi"))  # no file: the built-in list
        self.path.write_text("Claude\n")
        self.assertIn('spellings:\n["Claude"]', request_text("hi"))
        self.path.write_text("Inkling\n")
        self.assertIn('["Inkling"]', request_text("hi"))
        self.assertIn("mishears", instructions())

    def assert_rejected(self, reason):
        with self.assertRaisesRegex(CleanupError, f"names.txt {reason}"):
            known_names()
        with self.assertRaisesRegex(CleanupError, reason):
            request_text("hi")  # nothing is sent without the list

    def test_the_built_in_list_lasts_until_the_owner_saves_their_own(self):
        self.assertEqual(
            [line.split()[0] for line in known_names()],
            ["Gemini", "Claude", "Inkling", "Codex", "Jev", "SaySo"],
        )
        self.path.write_text("")  # emptied on purpose: it stays empty
        self.assertEqual(known_names(), [])
        self.assertNotIn("spellings", request_text("hi"))

    def test_an_unreadable_file_is_an_error(self):
        self.path.mkdir()
        self.assert_rejected("cannot be read")

    def test_a_file_that_is_not_utf_8_is_an_error(self):
        self.path.write_bytes(b"Claude\n\xff\n")
        self.assert_rejected("is not UTF-8")

    def test_a_file_over_the_limit_is_rejected_not_cut(self):
        self.path.write_text("x" * MAX_CHARS)
        self.assertEqual(known_names(), ["x" * MAX_CHARS])
        self.path.write_text("x" * (MAX_CHARS + 1))
        self.assert_rejected("is over")

    def test_best_and_first_say_why_instead_of_no_model_answered(self):
        self.path.mkdir()
        cleaner = MagicMock(available=True)
        cleaner.name = "A"
        switches = ModelSwitches(self.path.parent / "models-off")
        for group in (
            FirstCleaner((cleaner,), switches),
            BestCleaner((cleaner,), MagicMock(), switches),
        ):
            with self.assertRaisesRegex(CleanupError, "names.txt cannot be read"):
                group.clean("one")
        cleaner.clean.assert_not_called()

    def test_the_reason_reaches_the_status_line(self):
        self.path.mkdir()
        cleaner = MagicMock(available=True)
        cleaner.clean.side_effect = request_text
        entry = MagicMock()
        entry.begin_passage.return_value = MagicMock(
            sensitive=False, abandoned=False, context=""
        )
        mode = CleanupMode(
            cleaner, entry, self.path.parent / "cleanup-mode", lambda job: job()
        )
        mode.set_enabled(True)
        session = mode.begin()
        session.receive("one two")
        mode.finish(session)
        mode.sync()
        self.assertIn("names.txt cannot be read", mode.error)
        entry.replace_passage.assert_not_called()
