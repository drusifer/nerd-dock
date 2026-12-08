"""The warm Codex adapter, against a scripted connection."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from nerd_dock import codex_server
from nerd_dock.cleanup import CleanupError, instructions
from nerd_dock.prompt_command import CLEANUP, PROMPT


def item(kind, text="", thread_id="t"):
    return {
        "method": "item/completed",
        "params": {"threadId": thread_id, "item": {"type": kind, "text": text}},
    }


def done(status="completed", thread_id="t"):
    return {
        "method": "turn/completed",
        "params": {"threadId": thread_id, "turn": {"status": status}},
    }


DONE = done()


class TestCodexCleaner(unittest.TestCase):
    def cleaner(self, *events, timeout=codex_server.TIMEOUT):
        cleaner = codex_server.CodexCleaner(timeout=timeout)
        cleaner._process = MagicMock(pid=4242)
        cleaner._directory = MagicMock()
        cleaner._connection = MagicMock()
        cleaner._connection.call.return_value = {"thread": {"id": "t"}}
        cleaner._connection.read.side_effect = list(events)
        return cleaner

    def test_each_passage_gets_a_fresh_ephemeral_thread_on_one_server(self):
        cleaner = self.cleaner(
            item("agentMessage", "One."), DONE, item("agentMessage", "Two."), DONE
        )
        process = cleaner._process
        self.assertEqual(cleaner.clean("one"), "One.")
        self.assertEqual(cleaner.clean("two"), "Two.")
        self.assertIs(cleaner._process, process)
        calls = cleaner._connection.call.call_args_list
        starts = [c.args[1] for c in calls if c.args[0] == "thread/start"]
        self.assertEqual(len(starts), 2)
        self.assertTrue(all(s["ephemeral"] for s in starts))

    def test_attempted_action_is_rejected_and_the_server_discarded(self):
        cleaner = self.cleaner(item("commandExecution"))
        with (
            patch("nerd_dock.codex_server.os.killpg") as kill,
            self.assertRaises(CleanupError),
        ):
            cleaner.clean("one")
        kill.assert_called_once()
        self.assertIsNone(cleaner._process)

    def test_tools_and_configured_servers_are_switched_off(self):
        with patch.object(codex_server, "_configured_servers", return_value=["via"]):
            arguments = codex_server.server_arguments()
        self.assertIn("mcp_servers.via.enabled=false", arguments)
        for feature in (
            "shell_tool",
            "view_image",
            "sleep_tool",
            "remote_plugin",
            "browser_use_external",
            "in_app_browser",
            "in_app_local_automation",
            "skill_mcp_dependency_install",
            "tool_call_mcp_elicitation",
        ):
            self.assertIn(feature, arguments)
        for override in (
            'web_search="disabled"',
            'developer_instructions=""',
            "project_doc_max_bytes=0",
            'history.persistence="none"',
            "include_environment_context=false",
            "include_apps_instructions=false",
            "include_permissions_instructions=false",
            "include_collaboration_mode_instructions=false",
        ):
            self.assertIn(override, arguments)

    def test_prompt_mode_sets_per_thread_instructions_and_sec009_thread_params(self):
        with tempfile.TemporaryDirectory() as directory:
            names_file = Path(directory) / "names.txt"
            with patch("nerd_dock.names.NAMES_FILE", str(names_file)):
                cleaner = self.cleaner(
                    item("agentMessage", "TCP is reliable."),
                    DONE,
                    item("agentMessage", "Hello."),
                    DONE,
                )
                self.assertEqual(
                    cleaner.clean("explain TCP", "secret field", mode=PROMPT),
                    "TCP is reliable.",
                )
                self.assertEqual(
                    cleaner.clean("hello", "secret field", mode=CLEANUP), "Hello."
                )

        calls = cleaner._connection.call.call_args_list
        thread_starts = [c.args[1] for c in calls if c.args[0] == "thread/start"]
        turn_starts = [c.args[1] for c in calls if c.args[0] == "turn/start"]

        self.assertEqual(thread_starts[0]["baseInstructions"], instructions(PROMPT))
        self.assertEqual(thread_starts[0]["developerInstructions"], "")
        self.assertEqual(thread_starts[0]["approvalsReviewer"], "user")
        self.assertEqual(
            turn_starts[0]["input"][0]["text"], "User prompt:\nexplain TCP"
        )
        self.assertNotIn("secret field", turn_starts[0]["input"][0]["text"])

        self.assertEqual(thread_starts[1]["baseInstructions"], instructions(CLEANUP))
        self.assertEqual(thread_starts[1]["developerInstructions"], "")
        self.assertEqual(thread_starts[1]["approvalsReviewer"], "user")
        self.assertIn("secret field", turn_starts[1]["input"][0]["text"])

    def test_server_initiated_jsonrpc_request_is_rejected_and_resets_server(self):
        server_req = {
            "jsonrpc": "2.0",
            "id": 99,
            "method": "item/tool/call",
            "params": {},
        }
        cleaner = self.cleaner(server_req)
        with (
            patch("nerd_dock.codex_server.os.killpg") as kill,
            self.assertRaisesRegex(CleanupError, "action"),
        ):
            cleaner.clean("one", mode=PROMPT)
        kill.assert_called_once()
        self.assertIsNone(cleaner._process)

    def test_mismatched_or_missing_thread_id_notifications_are_ignored(self):
        cleaner = self.cleaner(
            item("agentMessage", "Wrong thread.", thread_id="other"),
            done(status="failed", thread_id="other"),
            {
                "method": "item/completed",
                "params": {"item": {"type": "commandExecution"}},
            },
            item("agentMessage", "Right thread.", thread_id="t"),
            DONE,
        )
        self.assertEqual(cleaner.clean("one"), "Right thread.")

    def test_cumulative_turn_bytes_exceeding_max_bytes_is_rejected(self):
        chunks = [
            {
                "method": "item/agentMessage/delta",
                "params": {"threadId": "t", "delta": "x" * 200},
            }
            for _ in range(5)
        ]
        cleaner = self.cleaner(*chunks, DONE)
        with (
            patch.object(codex_server, "MAX_BYTES", 500),
            patch("nerd_dock.codex_server.os.killpg") as kill,
            self.assertRaisesRegex(CleanupError, "large"),
        ):
            cleaner.clean("one")
        kill.assert_called_once()
        self.assertIsNone(cleaner._process)

    def test_prevalidates_mode_and_names_before_start_and_bounds_io_lock(self):
        cleaner = codex_server.CodexCleaner(timeout=0.05)
        with self.assertRaises(ValueError):
            cleaner.clean("hello", mode="bad")
        with tempfile.TemporaryDirectory() as directory:
            bad_names = Path(directory) / "names.txt"
            bad_names.mkdir()
            with (
                patch("nerd_dock.names.NAMES_FILE", str(bad_names)),
                patch.object(cleaner, "_start") as start,
                self.assertRaisesRegex(CleanupError, "names.txt cannot be read"),
            ):
                cleaner.clean("hello", mode=PROMPT)
            start.assert_not_called()

        cleaner._io_lock.acquire()
        try:
            with self.assertRaisesRegex(CleanupError, "timed out"):
                cleaner.clean("hello")
        finally:
            cleaner._io_lock.release()
