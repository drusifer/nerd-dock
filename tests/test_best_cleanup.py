"""Jev choosing among cleanups, with fake models and a mocked Jev client."""

import logging
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from nerd_dock.best_cleanup import NAME, BestCleaner
from nerd_dock.cleanup import CleanupError
from nerd_dock.cleanup_mode import CleanupMode
from nerd_dock.comparison import Comparison
from nerd_dock.jev_judge import PROMPT_QUESTION, JevJudge
from nerd_dock.model_choice import ModelChoice
from nerd_dock.model_race import Race
from nerd_dock.model_switches import ModelSwitches
from nerd_dock.prompt_command import CLEANUP, PROMPT
from nerd_dock.text_diff import SAME


def model(name, answer=None, error=None):
    cleaner = MagicMock(available=True)
    cleaner.name = name
    cleaner.clean.return_value = answer
    cleaner.clean.side_effect = error
    return cleaner


class Case(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.switches = ModelSwitches(self.directory / "models-off")
        self.judge = MagicMock(available=True)
        self.a, self.b = model("A", "One."), model("B", "Two.")

    def best(self, *models, **options):
        return BestCleaner(
            models or (self.a, self.b), self.judge, self.switches, **options
        )


class TestBestCleaner(Case):
    def test_the_time_jev_added_is_measured_on_its_own(self):
        self.judge.pick.return_value = (0, [0.9, 0.1])
        best = self.best()
        with patch("nerd_dock.best_cleanup.time.monotonic") as clock:
            clock.side_effect = lambda: 100.0 if not self.judge.pick.called else 100.25
            best.clean("one")
        self.assertEqual(best.verdict, "Jev picked A (90%), adding 0.25s.")

    def test_jev_picks_and_scores_every_answer(self):
        self.judge.pick.return_value = (1, [0.2, 0.8])
        best = self.best(self.a, self.b, model("C", "One. "))
        self.assertEqual(best.clean("one two", "Dear Sam,"), "Two.")
        self.judge.pick.assert_called_once_with(
            "one two", "Dear Sam,", ["One.", "Two."], mode=CLEANUP
        )
        a, b, c = best.candidates("one two")
        self.assertEqual((a.score, b.score, c.score), (0.2, 0.8, 0.2))
        self.assertEqual((a.picked, b.picked, c.picked), (False, True, False))
        self.assertRegex(best.verdict, r"^Jev picked B \(80%\), adding \d\.\d\ds\.$")
        self.assertEqual(best.candidates("other text"), ())

    def test_one_distinct_answer_is_not_presented_as_a_jev_pick(self):
        best = self.best(self.a, model("B", "One."))
        self.assertEqual(best.clean("one"), "One.")
        self.judge.pick.assert_not_called()
        self.assertIn("Jev was not asked", best.verdict)
        for candidate in best.candidates("one"):
            self.assertEqual((candidate.score, candidate.picked), (None, False))

    def test_a_jev_failure_is_loud_and_nothing_is_substituted(self):
        self.judge.pick.side_effect = CleanupError("Jev failed (Timeout).")
        best = self.best()
        with self.assertRaisesRegex(CleanupError, "Jev failed"):
            best.clean("one")
        self.assertEqual([c.cleaned for c in best.candidates("one")], ["One.", "Two."])
        self.assertTrue(all(c.score is None for c in best.candidates("one")))

    def test_each_model_logs_its_own_time_without_any_text(self):
        broken = model("A", error=RuntimeError("secret words"))
        with self.assertLogs("nerd_dock.model_race", "INFO") as logs:
            self.best(broken, self.b).clean("secret words")
        lines = "\n".join(logs.output)
        self.assertRegex(lines, r"Model finished name=A elapsed_ms=\d+ failed=True")
        self.assertRegex(lines, r"Model finished name=B elapsed_ms=\d+ failed=False")
        self.assertNotIn("secret", lines)

    def test_unchecked_models_are_not_called(self):
        self.switches.set("B", False)
        self.assertEqual(self.best().clean("one"), "One.")
        self.b.clean.assert_not_called()
        self.switches.set("A", False)
        self.assertFalse(self.best().available)
        with self.assertRaisesRegex(CleanupError, "unchecked"):
            self.best().clean("one")

    def test_a_failed_model_is_reported_and_left_out(self):
        broken = model("A", error=RuntimeError("secret words"))
        best = self.best(broken, self.b)
        self.assertEqual(best.clean("two"), "Two.")
        self.assertEqual(best.candidates("two")[0].error, "Failed.")

    def test_no_answer_at_all_keeps_the_original(self):
        best = self.best(model("A", error=CleanupError("no")))
        with self.assertRaisesRegex(CleanupError, "No model"):
            best.clean("one")

    def test_a_slow_model_is_left_behind(self):
        release = threading.Event()
        self.addCleanup(release.set)
        slow = model("Slow")
        slow.clean.side_effect = lambda *_, **__: release.wait(5) and "Late."
        best = self.best(slow, self.b, patience=0.05)
        self.assertEqual(best.clean("two"), "Two.")
        self.assertIn("Too slow", best.candidates("two")[0].error)
        self.assertIsNone(best.candidates("two")[0].seconds)

    def test_a_model_that_never_answered_shows_no_time(self):
        release = threading.Event()
        self.addCleanup(release.set)
        slow = model("A")
        slow.clean.side_effect = lambda *_, **__: release.wait(5) and "Late."
        best = self.best(slow, self.b, patience=0.05)
        comparison = Comparison(
            (slow, self.b),
            self.directory / "compare-mode",
            primary=lambda: NAME,
            groups=(best,),
            switches=self.switches,
        )
        comparison.set_enabled(True)
        report = comparison.start("two", "")
        report(0.1, best.clean("two"), None)
        self.assertEqual(comparison.results[0].summary, "Too slow to be judged.")

    def test_prompt_mode_judges_distinct_answers_without_context_and_logs_mode(self):
        self.judge.pick.return_value = (1, [0.25, 0.75])
        best = self.best(self.a, self.b)
        with (
            self.assertLogs("nerd_dock.best_cleanup", "INFO") as best_logs,
            self.assertLogs("nerd_dock.model_race", "INFO") as race_logs,
        ):
            picked = best.clean("explain TCP", "secret field text", mode=PROMPT)
        self.assertEqual(picked, "Two.")
        self.a.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
        self.b.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
        self.judge.pick.assert_called_once_with(
            "explain TCP", "", ["One.", "Two."], mode=PROMPT
        )
        self.assertEqual(best.candidates("explain TCP", CLEANUP), ())
        a, b = best.candidates("explain TCP", PROMPT)
        self.assertEqual((a.picked, b.picked, b.score), (False, True, 0.75))
        best_log_text = "\n".join(best_logs.output)
        race_log_text = "\n".join(race_logs.output)
        self.assertIn("mode=prompt", best_log_text)
        self.assertIn("mode=prompt", race_log_text)
        self.assertNotIn("TCP", best_log_text + race_log_text)
        self.assertNotIn("secret", best_log_text + race_log_text)

    def test_prompt_mode_single_distinct_answer_skips_jev(self):
        best = self.best(self.a, model("B", "One."))
        self.assertEqual(best.clean("explain TCP", "ctx", mode=PROMPT), "One.")
        self.judge.pick.assert_not_called()
        self.assertEqual(
            best.verdict, "Only one distinct answer (A, B); Jev was not asked."
        )
        for candidate in best.candidates("explain TCP", PROMPT):
            self.assertEqual(
                (candidate.score, candidate.picked, candidate.note),
                (None, False, "Jev not asked"),
            )

    def test_prompt_mode_jev_failure_does_not_substitute_and_marks_not_scored(self):
        self.judge.pick.side_effect = CleanupError("Jev failed (Timeout).")
        best = self.best()
        with self.assertRaisesRegex(CleanupError, "Jev failed"):
            best.clean("explain TCP", mode=PROMPT)
        candidates = best.candidates("explain TCP", PROMPT)
        self.assertEqual([c.cleaned for c in candidates], ["One.", "Two."])
        self.assertTrue(all(c.note == "not scored" for c in candidates))

    def test_prompt_mode_no_answer_uses_prompt_wording_and_validates_mode(self):
        best = self.best(model("A", error=CleanupError("no")))
        with self.assertRaisesRegex(
            CleanupError, r"No model returned an answer\. Original text kept\."
        ):
            best.clean("explain TCP", mode=PROMPT)
        with self.assertRaises(ValueError):
            best.clean("explain TCP", mode="bad")
        with self.assertRaises(ValueError):
            best.candidates("explain TCP", "bad")
        with self.assertRaises(ValueError):
            Race((self.a,), "explain TCP", "", "bad")

    def test_cancel_clears_cached_latest_and_cancels_judge(self):
        best = self.best(self.a, model("B", "One."))
        self.assertEqual(best.clean("secret prompt", mode=PROMPT), "One.")
        self.assertEqual(len(best.candidates("secret prompt", PROMPT)), 2)
        best.cancel()
        self.assertEqual(best.candidates("secret prompt", PROMPT), ())
        self.assertIsNone(best._latest)
        self.judge.cancel.assert_called_once()


class TestComparisonBoxes(Case):
    def comparison(self, primary):
        self.jobs = []
        comparison = Comparison(
            (self.a, self.b),
            self.directory / "compare-mode",
            self.jobs.append,
            lambda: primary,
            groups=(self.best(),),
            switches=self.switches,
        )
        comparison.set_enabled(True)
        return comparison

    def test_every_model_has_a_box_before_any_dictation(self):
        comparison = self.comparison("A")
        self.assertEqual([r.name for r in comparison.results], ["A", "B"])
        self.assertEqual([r.locked for r in comparison.results], [True, False])

    def test_an_unchecked_model_keeps_its_box_and_is_not_run(self):
        comparison = self.comparison("A")
        comparison.set_model_on("B", False)
        comparison.start("one", "")
        self.assertEqual(self.jobs, [])
        box = comparison.results[1]
        self.assertEqual((box.name, box.on, box.summary), ("B", False, "Off"))
        self.assertFalse(ModelSwitches(self.directory / "models-off").is_on("B"))
        comparison.set_model_on("B", True)
        self.assertTrue(comparison.results[1].on)

    def test_best_scores_the_model_boxes_without_adding_one(self):
        self.judge.pick.return_value = (1, [0.1, 0.9])
        comparison = self.comparison(NAME)
        best = comparison._groups[NAME]
        report = comparison.start("one", "")
        report(1.0, best.clean("one"), None)
        a, b = comparison.results
        self.assertEqual((a.name, b.name, self.jobs), ("A", "B", []))
        self.assertIn("Jev 10%", a.summary)
        self.assertIn("\N{WHITE MEDIUM STAR} Jev 90%", b.summary)
        self.assertNotIn("\N{WHITE MEDIUM STAR}", a.summary)
        self.assertNotIn("picked", b.summary)
        self.assertEqual((a.picked, b.picked), (False, True))
        self.a.clean.assert_called_once()

    def test_best_failing_before_any_model_ran_shows_why(self):
        comparison = self.comparison(NAME)
        report = comparison.start("one", "")
        report(0.0, "", "Dictation is too long.")
        self.assertIn("too long", comparison.results[0].summary)

    def test_best_prompt_mode_scores_plain_boxes_without_duplicate_calls(self):
        self.judge.pick.return_value = (1, [0.1, 0.9])
        comparison = self.comparison(NAME)
        best = comparison._groups[NAME]
        report = comparison.start("One.", "secret context", mode=PROMPT)
        report(1.0, best.clean("One.", "secret context", mode=PROMPT), None)
        a, b = comparison.results
        self.assertEqual((a.name, b.name, self.jobs), ("A", "B", []))
        self.assertEqual(a.diff, ((SAME, "One."),))
        self.assertEqual(b.diff, ((SAME, "Two."),))
        self.assertNotIn("No changes", a.summary)
        self.assertIn("Jev 10%", a.summary)
        self.assertIn("\N{WHITE MEDIUM STAR} Jev 90%", b.summary)
        self.assertEqual((a.picked, b.picked), (False, True))
        self.a.clean.assert_called_once_with("One.", "", mode=PROMPT)
        self.b.clean.assert_called_once_with("One.", "", mode=PROMPT)


class TestJevJudge(Case):
    def setUp(self):
        super().setUp()
        self.key_file = self.directory / "typesafe.env"
        environment = patch.dict("os.environ", {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        self.jev = JevJudge(str(self.key_file))
        self.client = self.jev._client = MagicMock()

    def test_candidates_are_unnamed_numbered_choices(self):
        answer = MagicMock(
            choice="candidate_2",
            probabilities={"candidate_1": 0.25, "candidate_2": 0.75},
        )
        self.client.system_one.return_value.answers = {"best": answer}
        result = self.jev.pick("hello", "Dear Sam,", ["Hello.", "Hello!"])
        self.assertEqual(result, (1, [0.25, 0.75]))
        request = self.client.system_one.call_args.kwargs
        self.assertEqual(request["state"]["transcript"], "hello")
        self.assertEqual(
            request["questions"]["best"].criteria,
            {"candidate_1": "Hello.", "candidate_2": "Hello!"},
        )

    def test_api_errors_do_not_repeat_the_text(self):
        self.client.system_one.side_effect = RuntimeError("secret words")
        with self.assertRaises(CleanupError) as caught:
            self.jev.pick("secret words", "", ["a", "b"])
        self.assertIn("RuntimeError", str(caught.exception))
        self.assertNotIn("secret", str(caught.exception))

    def test_environment_cannot_redirect_requests_or_log_the_dictation(self):
        sdk_logger = logging.getLogger("typesafe_sdk")
        self.addCleanup(sdk_logger.setLevel, sdk_logger.level)
        sdk_logger.setLevel(logging.DEBUG)  # what TYPESAFE_LOG_LEVEL=debug does
        os.environ["TYPESAFE_BASE_URL"] = "http://example.invalid"
        os.environ["TYPESAFE_LOG_LEVEL"] = "debug"
        client = self.jev._create("fake-key")
        self.addCleanup(client.close)
        self.assertEqual(client._config.base_url, "https://api.typesafe.ai")
        self.assertEqual(sdk_logger.getEffectiveLevel(), logging.WARNING)

    def test_available_only_with_a_key(self):
        with patch("importlib.util.find_spec", return_value=object()):
            self.assertFalse(self.jev.available)
            self.key_file.write_text("TYPESAFE_API_KEY=abc\n")
            self.assertTrue(self.jev.available)

    def test_prompt_mode_uses_prompt_question_and_excludes_rules_and_context(self):
        answer = MagicMock(
            choice="candidate_1",
            probabilities={"candidate_1": 0.8, "candidate_2": 0.2},
        )
        self.client.system_one.return_value.answers = {"best": answer}
        with (
            patch(
                "nerd_dock.jev_judge.current_rules",
                side_effect=AssertionError("rules.txt must not be read in prompt mode"),
            ),
            patch("nerd_dock.jev_judge.known_names", return_value=["Kyutai"]),
        ):
            result = self.jev.pick(
                "explain TCP",
                "secret focused field text",
                ["TCP is reliable.", "TCP uses handshakes."],
                mode=PROMPT,
            )
        self.assertEqual(result, (0, [0.8, 0.2]))
        request = self.client.system_one.call_args.kwargs
        self.assertEqual(request["questions"]["best"].instructions, PROMPT_QUESTION)
        self.assertEqual(
            request["state"],
            {"prompt": "explain TCP", "speakers_names_and_terms": ["Kyutai"]},
        )
        self.assertNotIn("editing_rules", request["state"])
        self.assertNotIn("context_already_in_field", request["state"])
        self.assertNotIn("transcript", request["state"])

    def test_invalid_mode_raises_value_error_without_calling_client(self):
        with self.assertRaises(ValueError):
            self.jev.pick("hello", "", ["a", "b"], mode="invalid")
        self.client.system_one.assert_not_called()

    def test_prompt_mode_fails_loud_on_invalid_names_file(self):
        with patch(
            "nerd_dock.jev_judge.known_names",
            side_effect=CleanupError("names.txt cannot be read."),
        ):
            with self.assertRaisesRegex(CleanupError, "names.txt cannot be read"):
                self.jev.pick("explain TCP", "", ["a", "b"], mode=PROMPT)
        self.client.system_one.assert_not_called()


class TestCleanupModeWithBest(Case):
    def mode(self):
        self.judge.pick.return_value = (0, [0.7, 0.3])
        entry = MagicMock()
        entry.begin_passage.return_value = MagicMock(
            sensitive=False, abandoned=False, context=""
        )
        mode = CleanupMode(
            ModelChoice((self.best(),), self.directory / "cleanup-model", NAME),
            entry,
            self.directory / "cleanup-mode",
            submit=lambda job: job(),
        )
        mode.set_enabled(True)
        return mode

    def test_the_status_names_the_pick(self):
        mode = self.mode()
        session = mode.begin()
        session.receive("one two")
        mode.finish(session)
        mode.sync()
        self.assertRegex(
            mode.status, r"^Cleanup applied. Jev picked A \(70%\), adding "
        )

    def test_a_jev_failure_reaches_the_window(self):
        mode = self.mode()
        self.judge.pick.side_effect = CleanupError("Jev failed (Timeout).")
        session = mode.begin()
        session.receive("one two")
        mode.finish(session)
        mode.sync()
        self.assertEqual(mode.error, "Jev failed (Timeout).")
        mode._entry.replace_passage.assert_not_called()
