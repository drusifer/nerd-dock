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
