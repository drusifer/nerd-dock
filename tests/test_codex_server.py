"""The warm Codex adapter, against a scripted connection."""

import unittest
from unittest.mock import MagicMock, patch

from nerd_dock import codex_server
from nerd_dock.cleanup import CleanupError


def item(kind, text=""):
    return {
        "method": "item/completed",
        "params": {"item": {"type": kind, "text": text}},
    }


DONE = {"method": "turn/completed", "params": {"turn": {"status": "completed"}}}


class TestCodexCleaner(unittest.TestCase):
    def cleaner(self, *events):
        cleaner = codex_server.CodexCleaner()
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
        self.assertIn("shell_tool", arguments)
