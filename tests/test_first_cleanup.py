"""The "First" choice: whichever checked model answers first, with fake models."""

import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from nerd_dock.cleanup import CleanupError
from nerd_dock.comparison import STAR, Comparison
from nerd_dock.first_cleanup import NAME, FirstCleaner
from nerd_dock.model_switches import ModelSwitches
from nerd_dock.prompt_command import CLEANUP, PROMPT
from nerd_dock.text_diff import SAME


def model(name, answer=None, error=None, after: threading.Event | None = None):
    cleaner = MagicMock(available=True)
    cleaner.name = name

    def clean(_text, _context="", *, mode=CLEANUP):
        _ = mode
        if after:
            after.wait(5)
        if error:
            raise error
        return answer

    cleaner.clean.side_effect = clean
    return cleaner


class TestFirstCleaner(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.switches = ModelSwitches(self.directory / "models-off")
        self.release = threading.Event()
        self.addCleanup(self.release.set)

    def first(self, *models, **options):
        return FirstCleaner(models, self.switches, **options)

    def test_the_first_answer_is_used_without_waiting_for_the_rest(self):
        slow = model("Slow", "Late.", after=self.release)
        first = self.first(slow, model("Quick", " Fast. "))
        self.assertEqual(first.clean("one"), "Fast.")
        self.assertRegex(first.verdict, r"^Quick was first back \(\d\.\d\ds\)\.$")
        waiting, used = first.candidates("one")
        self.assertEqual((waiting.pending, used.picked, used.score), (True, True, None))

    def test_a_quick_failure_does_not_win(self):
        broken = model("Broken", error=CleanupError("Out of tokens."))
        later = model("Later", "Good.", after=self.release)
        threading.Timer(0.05, self.release.set).start()
        self.assertEqual(self.first(broken, later).clean("one"), "Good.")

    def test_unchecked_models_do_not_race(self):
        off, on = model("Off", "No."), model("On", "Yes.")
        self.switches.set("Off", False)
        self.assertEqual(self.first(off, on).clean("one"), "Yes.")
        off.clean.assert_not_called()
        self.switches.set("On", False)
        self.assertFalse(self.first(off, on).available)

    def test_no_good_answer_keeps_the_original(self):
        broken = model("Broken", error=RuntimeError("secret words"))
        with self.assertRaisesRegex(CleanupError, "No model returned a cleanup"):
            self.first(broken).clean("one")
        slow = model("Slow", "Late.", after=self.release)
        with self.assertRaisesRegex(CleanupError, "No model returned a cleanup"):
            self.first(slow, limit=0.05).clean("one")

    def test_prompt_mode_forwards_mode_omits_context_keys_cache_and_logs_metadata(self):
        slow = model("Slow", "Detailed answer.", after=self.release)
        quick = model("Quick", "  200, 404, 500  ")
        first = self.first(slow, quick)
        with self.assertLogs("nerd_dock.first_cleanup", "INFO") as logs:
            answer = first.clean(
                "list three HTTP codes", "secret field text", mode=PROMPT
            )
        self.assertEqual(answer, "200, 404, 500")
        quick.clean.assert_called_once_with("list three HTTP codes", "", mode=PROMPT)
        self.assertRegex(first.verdict, r"^Quick was first back \(\d\.\d\ds\)\.$")
        self.assertEqual(first.candidates("list three HTTP codes", CLEANUP), ())
        waiting, used = first.candidates("list three HTTP codes", PROMPT)
        self.assertEqual((waiting.pending, used.picked), (True, True))
        log_text = "\n".join(logs.output)
        self.assertIn("mode=prompt", log_text)
        self.assertNotIn("HTTP", log_text)
        self.assertNotIn("secret", log_text)

    def test_prompt_mode_no_answer_uses_prompt_wording_and_rejects_invalid_mode(self):
        broken = model("Broken", error=RuntimeError("secret prompt"))
        first = self.first(broken)
        with self.assertRaisesRegex(
            CleanupError, r"No model returned an answer\. Original text kept\."
        ):
            first.clean("explain TCP", mode=PROMPT)
        with self.assertRaises(ValueError):
            first.clean("explain TCP", mode="unknown")
        with self.assertRaises(ValueError):
            first.candidates("explain TCP", "unknown")

    def test_cancel_clears_cached_prompt_and_candidates(self):
        first = self.first(model("Quick", "42"))
        self.assertEqual(first.clean("meaning", mode=PROMPT), "42")
        self.assertEqual(len(first.candidates("meaning", PROMPT)), 1)
        first.cancel()
        self.assertEqual(first.candidates("meaning", PROMPT), ())
        self.assertIsNone(first._latest)

    def test_later_answers_still_fill_their_boxes(self):
        done = threading.Event()
        slow = model("Slow", "Late.", after=self.release)
        quick = model("Quick", "Fast.")
        first = self.first(slow, quick)
        jobs = []
        comparison = Comparison(
            (slow, quick),
            self.directory / "compare-mode",
            jobs.append,
            lambda: NAME,
            groups=(first,),
            switches=self.switches,
        )
        comparison.set_enabled(True)
        report = comparison.start("one", "")
        report(0.1, first.clean("one"), None)
        waiting, used = comparison.results
        self.assertEqual(waiting.summary, "Working\N{HORIZONTAL ELLIPSIS}")
        self.assertTrue(used.picked)
        self.assertTrue(used.summary.startswith(STAR))
        self.release.set()
        for _ in range(100):
            if comparison.results[0].diff:
                break
            done.wait(0.01)
        waiting, used = comparison.results
        self.assertTrue(waiting.diff)
        self.assertEqual((waiting.picked, used.picked, jobs), (False, True, []))
        slow.clean.assert_called_once()

    def test_prompt_mode_first_and_compare_runs_each_model_once_with_plain_boxes(self):
        done = threading.Event()
        slow = model("Slow", "  Slow answer  ", after=self.release)
        quick = model("Quick", "  Fast answer  ")
        first = self.first(slow, quick)
        jobs = []
        comparison = Comparison(
            (slow, quick),
            self.directory / "compare-mode",
            jobs.append,
            lambda: NAME,
            groups=(first,),
            switches=self.switches,
        )
        comparison.set_enabled(True)
        report = comparison.start("explain TCP", "secret field", mode=PROMPT)
        report(0.1, first.clean("explain TCP", "secret field", mode=PROMPT), None)
        waiting, used = comparison.results
        self.assertEqual(waiting.summary, "Working\N{HORIZONTAL ELLIPSIS}")
        self.assertTrue(used.picked)
        self.assertTrue(used.summary.startswith(STAR))
        self.assertEqual(used.diff, ((SAME, "Fast answer"),))
        self.assertNotIn("No changes", used.summary)
        self.release.set()
        for _ in range(100):
            if comparison.results[0].diff:
                break
            done.wait(0.01)
        slow_box, quick_box = comparison.results
        self.assertEqual(slow_box.diff, ((SAME, "Slow answer"),))
        self.assertEqual((slow_box.picked, quick_box.picked, jobs), (False, True, []))
        slow.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
        quick.clean.assert_called_once_with("explain TCP", "", mode=PROMPT)
