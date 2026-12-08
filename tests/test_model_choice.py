"""The saved cleanup model choice."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from nerd_dock.model_choice import ModelChoice


def cleaner(name):
    mock = MagicMock()
    mock.name = name
    mock.clean.return_value = name
    return mock


class TestModelChoice(unittest.TestCase):
    def test_defaults_to_codex_and_remembers_a_switch(self):
        models = [cleaner(n) for n in ("Gemini", "Claude", "Codex")]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cleanup-model"
            choice = ModelChoice(models, path)
            self.assertEqual(choice.clean("hi"), "Codex")
            choice.select("Claude")
            choice.select("Unknown")
            self.assertEqual(ModelChoice(models, path).selected, "Claude")
            self.assertEqual(choice.clean("hi"), "Claude")
            choice.cancel()
            for model in models:
                model.cancel.assert_called_once()

    def test_forwards_prompt_mode_and_rejects_unknown_mode(self):
        from nerd_dock.prompt_command import CLEANUP, PROMPT

        models = [cleaner(n) for n in ("Gemini", "Claude", "Codex")]
        with tempfile.TemporaryDirectory() as directory:
            choice = ModelChoice(models, Path(directory) / "cleanup-model")
            self.assertEqual(choice.clean("explain TCP", "ctx", mode=PROMPT), "Codex")
            models[2].clean.assert_called_once_with("explain TCP", "ctx", mode=PROMPT)
            models[2].clean.reset_mock()
            self.assertEqual(choice.clean("hi", "ctx", mode=CLEANUP), "Codex")
            models[2].clean.assert_called_once_with("hi", "ctx", mode=CLEANUP)
            with self.assertRaises(ValueError):
                choice.clean("hi", mode="invalid")
