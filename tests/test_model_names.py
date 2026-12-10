"""Which model each provider is asked for. Only temporary files are touched."""

import os
import stat
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from sayso import model_names
from sayso.codex_server import CodexCleaner
from sayso.jev_judge import JevJudge
from sayso.other_models import ClaudeCleaner
from sayso.tinker_cleanup import InklingCleaner


class TestModelNames(unittest.TestCase):
    def file(self) -> Path:
        return Path(model_names.MODELS_FILE)  # temporary: see conftest

    def test_no_file_means_the_built_in_models(self) -> None:
        for provider, (_variable, built_in) in model_names.DEFAULTS.items():
            self.assertEqual(model_names.current(provider), built_in)

    def test_only_changed_models_are_stored_and_other_lines_kept(self) -> None:
        self.file().write_text("# mine\nCODEX_MODEL=old\n")
        model_names.save({"Claude": " opus[1m] ", "Codex": ""})
        self.assertEqual(self.file().read_text(), "# mine\nCLAUDE_MODEL=opus[1m]\n")
        self.assertEqual(model_names.current("Claude"), "opus[1m]")
        self.assertEqual(stat.S_IMODE(os.stat(self.file()).st_mode), 0o600)
        model_names.save({"Claude": model_names.DEFAULTS["Claude"][1]})
        self.assertEqual(self.file().read_text(), "# mine\n")

    def test_no_edit_writes_nothing(self) -> None:
        model_names.save({})
        self.assertFalse(self.file().exists())

    def test_only_a_plain_model_name_is_accepted(self) -> None:
        for name in ("-p", "--model", "a b", "a\nb", '"opus"', "o'pus", "a;b"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "Claude"):
                    model_names.save({"Codex": "fine", "Claude": name})
                self.assertFalse(self.file().exists())

    def test_a_saved_name_is_used_by_the_next_request(self) -> None:
        """The adapters exist before the change, as in the running app."""
        claude, codex = ClaudeCleaner(), CodexCleaner()
        inkling, jev = InklingCleaner("/nonexistent"), JevJudge("/nonexistent")
        codex._directory, codex._connection = MagicMock(), MagicMock()
        codex._connection.call.return_value = {"thread": {"id": "t"}}
        codex._connection.read.return_value = {
            "method": "turn/completed",
            "params": {"threadId": "t", "turn": {"status": "completed"}},
        }
        client = MagicMock()
        inkling._client = jev._client = client
        model_names.save(
            {"Claude": "opus", "Codex": "gpt-9", "Inkling": "a/b-2", "Jev": "jev-9"}
        )

        arguments = claude._arguments()
        self.assertEqual(arguments[arguments.index("--model") + 1], "opus")
        codex._ask("text", "rules", deadline=0)
        thread = codex._connection.call.call_args_list[0].args[1]
        self.assertEqual(thread["model"], "gpt-9")
        # The mocked client gives no usable answer; only the request matters.
        with self.assertRaises(Exception):  # noqa: B017
            inkling.clean("text")
        request = client.chat.completions.create.call_args.kwargs
        self.assertEqual(request["model"], "a/b-2")
        with self.assertRaises(Exception):  # noqa: B017
            jev.pick("text", "", ["a", "b"])
        self.assertEqual(client.system_one.call_args.kwargs["model"], "jev-9")

    def test_an_unusable_name_edited_into_the_file_is_not_used(self) -> None:
        self.file().write_text("CLAUDE_MODEL=--dangerous\n")
        self.assertEqual(
            model_names.current("Claude"), model_names.DEFAULTS["Claude"][1]
        )
