"""The Inkling adapter against a mocked client: no network, key or openai call."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from sayso.cleanup import CleanupError
from sayso.model_names import DEFAULTS
from sayso.tinker_cleanup import FAILED, InklingCleaner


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
        self.assertEqual(request["model"], DEFAULTS["Inkling"][1])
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

    def test_prompt_mode_uses_prompt_instructions_excludes_context_and_has_no_tools(
        self,
    ):
        from sayso.prompt_command import PROMPT_INSTRUCTIONS
        from sayso.voice_command import PROMPT

        names_file = self.key_file.parent / "names.txt"
        self.answer(chunk("42"), chunk(finish="stop"))
        with patch("sayso.names.NAMES_FILE", str(names_file)):
            self.assertEqual(
                self.cleaner.clean("what is 6*7", "secret ctx", mode=PROMPT), "42"
            )
        request = self.client.chat.completions.create.call_args.kwargs
        self.assertEqual(request["messages"][0]["content"], PROMPT_INSTRUCTIONS)
        self.assertEqual(request["messages"][1]["content"], "User prompt:\nwhat is 6*7")
        self.assertNotIn("secret ctx", request["messages"][1]["content"])
        self.assertNotIn("tools", request)

    def test_invalid_mode_and_bad_names_fail_before_connecting(self):
        from sayso.voice_command import PROMPT

        bad_names = self.key_file.parent / "names.txt"
        bad_names.mkdir()
        with patch.object(self.cleaner, "_connect") as connect:
            with self.assertRaises(ValueError):
                self.cleaner.clean("hello", mode="bad")
            with (
                patch("sayso.names.NAMES_FILE", str(bad_names)),
                self.assertRaisesRegex(CleanupError, "names.txt cannot be read"),
            ):
                self.cleaner.clean("hello", mode=PROMPT)
        connect.assert_not_called()

    def test_create_clamps_openai_logger_even_when_openai_log_is_debug(self):
        import logging

        openai_logger = logging.getLogger("openai")
        previous = openai_logger.level
        self.addCleanup(openai_logger.setLevel, previous)
        openai_logger.setLevel(logging.DEBUG)
        with patch.dict("os.environ", {"OPENAI_LOG": "debug"}):
            client = self.cleaner._create("fake-key")
        self.addCleanup(client.close)
        self.assertEqual(openai_logger.getEffectiveLevel(), logging.WARNING)
