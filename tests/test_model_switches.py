"""Unchecked models stay unchecked, and a settings file problem is never hidden."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from nerd_dock.cleanup import CleanupError
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.comparison import Comparison
from nerd_dock.first_cleanup import FirstCleaner
from nerd_dock.model_switches import ModelSwitches


def model(name):
    cleaner = MagicMock(available=True)
    cleaner.name = name
    return cleaner


class TestModelSwitches(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.path = self.directory / "models-off"

    def test_only_a_missing_file_means_nothing_is_unchecked(self):
        switches = ModelSwitches(self.path)
        self.assertTrue(switches.is_on("A"))
        self.assertIsNone(switches.error)

    def test_an_unreadable_file_checks_no_model_and_says_so(self):
        self.path.write_bytes(b"B\n\xff\n")
        with self.assertLogs("nerd_dock.model_switches", "ERROR"):
            switches = ModelSwitches(self.path)
        self.assertFalse(switches.is_on("A"))
        self.assertFalse(switches.is_on("B"))
        self.assertIn(f"Cannot read {self.path}", switches.error)

    def test_an_unreadable_file_is_not_overwritten(self):
        content = b"B\n\xff\n"
        self.path.write_bytes(content)
        switches = ModelSwitches(self.path)
        switches.set("A", True)  # the owner's own check, for this run only
        self.assertEqual((switches.is_on("A"), switches.is_on("B")), (True, False))
        switches.set("A", False)
        self.assertFalse(switches.is_on("A"))
        self.assertEqual(self.path.read_bytes(), content)
        self.assertIn("not saved", switches.error)

    def test_a_failed_save_is_visible_until_a_save_works(self):
        blocker = self.directory / "config"
        switches = ModelSwitches(blocker / "models-off")
        blocker.write_text("a file where the folder should be")
        with self.assertLogs("nerd_dock.model_switches", "ERROR"):
            switches.set("A", False)
        self.assertFalse(switches.is_on("A"))  # still honored for this run
        self.assertIn("Could not save", switches.error)
        blocker.unlink()
        switches.set("B", False)
        self.assertIsNone(switches.error)

    def test_a_group_with_unreadable_switches_sends_nothing_and_says_why(self):
        self.path.mkdir()
        cleaner = model("A")
        switches = ModelSwitches(self.path)
        first = FirstCleaner((cleaner,), switches)
        self.assertTrue(first.available)  # not a sign-in problem
        with self.assertRaisesRegex(CleanupError, "Cannot read"):
            first.clean("one")
        cleaner.clean.assert_not_called()

    def test_the_error_is_offered_to_the_window(self):
        self.path.mkdir()
        others = (model("A"), model("B"))
        jobs = []
        comparison = Comparison(
            others,
            self.directory / "compare-mode",
            jobs.append,
            lambda: "A",
            switches=ModelSwitches(self.path),
        )
        mode = CleanupMode(
            others[0],
            MagicMock(),
            self.directory / "cleanup-mode",
            comparison=comparison,
        )
        self.assertIn("Cannot read", mode.settings_error)
        comparison.set_enabled(True)
        comparison.start("one", "")
        self.assertEqual(jobs, [])
