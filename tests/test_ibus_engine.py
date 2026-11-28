"""IBus engine and restore helper (IBus objects are mocked; gi must be installed)."""

import unittest
from unittest.mock import MagicMock, patch

from nerd_dock import ibus_engine, ibus_restore
from nerd_dock.ibus_engine import ENGINE_NAME, IBusTextEntry, NerdDockEngine


def engine_desc(name: str):
    return MagicMock(get_name=MagicMock(return_value=name))


class TestKeys(unittest.TestCase):
    def test_keys_pass_through_and_are_not_logged(self) -> None:
        engine = MagicMock()
        with self.assertNoLogs(level="DEBUG"):
            self.assertFalse(NerdDockEngine.do_process_key_event(engine, 97, 38, 0))
        self.assertEqual(engine.method_calls, [])


class TestTextEntry(unittest.TestCase):
    def setUp(self) -> None:
        patcher = patch.object(ibus_engine, "IBus")
        self.ibus = patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(setattr, NerdDockEngine, "current", None)
        self.bus = MagicMock()
        self.bus.get_global_engine.return_value = engine_desc("xkb:de::ger")
        self.bus.set_global_engine_async_finish.return_value = True
        self.bus.set_global_engine_async.side_effect = self._switch
        self.entry = IBusTextEntry(self.bus)
        self.results: list = []

    def _switch(self, _name, _timeout, _cancel, callback) -> None:
        if callback:
            callback(self.bus, object())

    def _engines_set(self) -> list[str]:
        return [c.args[0] for c in self.bus.set_global_engine_async.call_args_list]

    def test_activate_then_restore_returns_to_previous_engine(self) -> None:
        self.entry.activate(self.results.append)
        self.entry.restore()
        self.entry.restore()  # second call does nothing
        self.assertEqual(self.results, [None])
        self.assertEqual(self._engines_set(), [ENGINE_NAME, "xkb:de::ger"])
        self.bus.register_component.assert_called_once()

    def test_not_connected_reports_a_reason(self) -> None:
        self.bus.is_connected.return_value = False
        self.entry.activate(self.results.append)
        self.assertIn("IBus is not running", self.results[0])
        self.bus.set_global_engine_async.assert_not_called()

    def test_refused_switch_reports_a_reason(self) -> None:
        self.bus.set_global_engine_async_finish.return_value = False
        self.entry.activate(self.results.append)
        self.assertIn("Cannot switch", self.results[0])

    def test_words_commit_only_while_active(self) -> None:
        field = MagicMock()
        NerdDockEngine.do_focus_in(field)
        self.assertFalse(self.entry.commit("early "))
        field.commit_text.assert_not_called()
        self.entry.activate(self.results.append)
        self.entry.commit("hello ")
        self.ibus.Text.new_from_string.assert_called_once_with("hello ")
        field.commit_text.assert_called_once()

    def test_close_restores_from_a_helper_after_disconnect(self) -> None:
        self.entry.activate(self.results.append)
        with patch("subprocess.Popen") as popen:
            self.entry.close()
        command = popen.call_args.args[0]
        self.assertEqual(command[-2:], ["nerd_dock.ibus_restore", "xkb:de::ger"])
        self.assertTrue(popen.call_args.kwargs["start_new_session"])

    def test_close_without_ever_activating_does_nothing(self) -> None:
        with patch("subprocess.Popen") as popen:
            self.entry.close()
        popen.assert_not_called()


class TestRestoreHelper(unittest.TestCase):
    def test_sets_the_named_engine(self) -> None:
        with patch.object(ibus_restore, "IBus") as ibus, patch("time.sleep"):
            ibus.Bus.return_value.set_global_engine.return_value = True
            self.assertEqual(ibus_restore.main(["xkb:us::eng"]), 0)
        ibus.Bus.return_value.set_global_engine.assert_called_once_with("xkb:us::eng")


if __name__ == "__main__":
    unittest.main()
