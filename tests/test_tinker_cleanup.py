"""The Inkling adapter against a mocked client: no network, key or openai call."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from nerd_dock.cleanup import CleanupError
from nerd_dock.tinker_cleanup import FAILED, MODEL, InklingCleaner


def chunk(content=None, finish=None):
    choice = MagicMock(finish_reason=finish)
    choice.delta.content = content
    return MagicMock(choices=[choice])


class TestInklingCleaner(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.key_file = Path(directory.name) / "tinker.env"
        environment = patch.dict("os.environ", {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        self.cleaner = InklingCleaner(str(self.key_file))
        self.client = MagicMock()

    def answer(self, *chunks):
        stream = MagicMock()
        stream.__iter__.return_value = iter(chunks)
        self.client.chat.completions.create.return_value = stream
        self.cleaner._client = self.client

    def test_only_the_answer_is_returned(self):
        self.answer(chunk(), chunk("Hello"), chunk(" Sam."), chunk(finish="stop"))
        self.assertEqual(self.cleaner.clean("hello sam", "Dear team,"), "Hello Sam.")
        request = self.client.chat.completions.create.call_args.kwargs
        self.assertEqual(request["model"], MODEL)
        self.assertIn("Dear team,", request["messages"][1]["content"])
        self.assertNotIn("tools", request)

    def test_a_cut_off_answer_is_refused(self):
        self.answer(chunk("Hel"), chunk(finish="length"))
        with self.assertRaisesRegex(CleanupError, "did not finish"):
            self.cleaner.clean("hello")

    def test_api_errors_are_not_repeated_to_the_user(self):
        self.cleaner._client = self.client
        self.client.chat.completions.create.side_effect = RuntimeError("secret words")
        with self.assertRaises(CleanupError) as caught:
            self.cleaner.clean("secret words")
        self.assertEqual(str(caught.exception), FAILED)

    def test_available_only_with_a_key(self):
        with patch("importlib.util.find_spec", return_value=object()):
            self.assertFalse(self.cleaner.available)
            self.key_file.write_text("TINKER_API_KEY=abc\n")
            self.assertTrue(self.cleaner.available)

    def test_cancel_closes_the_client_and_refuses_more_work(self):
        self.cleaner._client = self.client
        self.cleaner.cancel()
        self.client.close.assert_called_once_with()
        with self.assertRaisesRegex(CleanupError, "Cancelled"):
            self.cleaner.clean("hello")
