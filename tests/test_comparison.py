"""Side-by-side cleanups and the tool-less CLI adapters, without calling models."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from nerd_dock.cleanup import CleanupError, request_text
from nerd_dock.comparison import Comparison
from nerd_dock.model_race import Candidate
from nerd_dock.other_models import ClaudeCleaner
from nerd_dock.text_diff import changes


class TestComparison(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "compare-mode"
        self.good = MagicMock()
        self.good.name = "Claude"
        self.good.clean.return_value = "Hello."
        self.bad = MagicMock()
        self.bad.name = "Codex"
        self.bad.clean.side_effect = CleanupError("Timed out.")
        self.jobs = []
        self.comparison = Comparison((self.good, self.bad), self.path, self.jobs.append)

    def test_off_by_default_sends_nothing(self):
        self.comparison.start("hello", "")
        self.assertEqual((self.jobs, self.comparison.results), ([], ()))

    def test_each_model_gets_text_and_context(self):
        self.comparison.set_enabled(True)
        self.assertEqual(self.path.read_text(), "on\n")
        self.comparison.start("hello", "Dear Sam,")
        for job in self.jobs:
            job()
        self.good.clean.assert_called_once_with("hello", "Dear Sam,")
        gemini, claude, codex = self.comparison.results
        self.assertEqual((gemini.name, gemini.summary), ("Gemini", "Working…"))
        self.assertTrue(claude.diff)
        self.assertIn("Timed out.", codex.summary)

    def test_the_selected_model_is_not_run_a_second_time(self):
        comparison = Comparison(
            (self.good, self.bad), self.path, self.jobs.append, lambda: "Codex"
        )
        comparison.set_enabled(True)
        comparison.start("hello", "")
        self.assertEqual([r.name for r in comparison.results], ["Codex", "Claude"])
        self.assertEqual(len(self.jobs), 1)

    def test_primary_model_reports_its_own_time_and_changes(self):
        self.comparison.set_enabled(True)
        report = self.comparison.start("hello", "")
        report(4.14, "Hello.", None)
        gemini = self.comparison.results[0]
        self.assertEqual(gemini.summary, "4.1s")
        self.assertTrue(gemini.diff)
        report(2.0, "hello", None)
        self.assertEqual(self.comparison.results[0].diff, ((" ", "hello"),))
        self.comparison.clear()
        report(1.0, "Hello.", None)
        self.assert_only_waiting_boxes()

    def test_late_result_from_an_older_passage_is_dropped(self):
        self.comparison.set_enabled(True)
        self.comparison.start("hello", "")
        self.comparison.clear()
        self.jobs[0]()
        self.assert_only_waiting_boxes()

    def assert_only_waiting_boxes(self):
        summaries = {result.summary for result in self.comparison.results}
        self.assertEqual(summaries, {"Waiting for dictation"})


class TestGroupBoxes(unittest.TestCase):
    def test_a_box_is_diffed_again_only_when_its_answer_changes(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        models = [MagicMock(), MagicMock()]
        models[0].name, models[1].name = "A", "B"
        group = MagicMock()
        group.name = "Best"
        answers = [Candidate("A", 1.0, "One."), Candidate("B", pending=True)]
        group.candidates.side_effect = lambda _text: tuple(answers)
        comparison = Comparison(
            models,
            Path(directory.name) / "compare-mode",
            primary=lambda: "Best",
            groups=(group,),
        )
        comparison.set_enabled(True)
        comparison.start("one", "")(1.0, "One.", None)
        with patch("nerd_dock.comparison.changes", wraps=changes) as diff:
            first = comparison.results
            for _ in range(3):
                self.assertEqual(comparison.results, first)
            self.assertEqual(diff.call_count, 1)
            answers[1] = Candidate("B", 2.0, "Won.")
            self.assertTrue(comparison.results[1].diff)
            self.assertTrue(comparison.results)  # a second read of the new one
            self.assertEqual(diff.call_count, 2)
            answers[0] = Candidate("A", 1.0, "One.", score=0.4)
            self.assertIn("Jev 40%", comparison.results[0].summary)
            self.assertEqual(diff.call_count, 3)


class TestCliCleaners(unittest.TestCase):
    def test_text_goes_through_stdin_with_tools_off(self):
        process = MagicMock(returncode=0)
        process.communicate.return_value = ("Hello.\n", None)
        with (
            patch("nerd_dock.other_models.shutil.which", return_value="/fake/x"),
            patch(
                "nerd_dock.other_models.subprocess.Popen", return_value=process
            ) as popen,
        ):
            self.assertEqual(ClaudeCleaner().clean("secret words", "box"), "Hello.")
        command = popen.call_args.args[0]
        self.assertNotIn("secret words", " ".join(command))
        self.assertIn("secret words", process.communicate.call_args.args[0])
        self.assertEqual(command[command.index("--tools") + 1], "")

    def test_context_is_marked_as_reference_only(self):
        self.assertNotIn("Context", request_text("hi"))
        self.assertIn("do not return it", request_text("hi", "Dear Sam,"))
