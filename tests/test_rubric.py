"""The cleanup models and Jev are held to the same ranked list."""

import unittest
from unittest.mock import MagicMock

from nerd_dock.cleanup import instructions
from nerd_dock.jev_judge import QUESTION, JevJudge
from nerd_dock.rubric import RULES


class TestSharedRubric(unittest.TestCase):
    def test_both_sides_get_the_same_rules(self):
        judge = JevJudge("/nonexistent")
        client = judge._client = MagicMock()
        answer = MagicMock(choice="candidate_1", probabilities={"candidate_1": 1.0})
        client.system_one.return_value.answers = {"best": answer}
        judge.pick("hello", "", ["Hello."])
        state = client.system_one.call_args.kwargs["state"]
        self.assertEqual(state["editing_rules"], RULES)
        self.assertIn(RULES, instructions())
        self.assertIn("priorities", QUESTION)
