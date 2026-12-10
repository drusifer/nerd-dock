"""The microphone switch: streams per mic-on, and the input method around them."""

import unittest
from unittest.mock import MagicMock

from sayso.dictation import Dictation
from sayso.stt_stream import STATE_RECORDING, STATE_STOPPED, STATE_STOPPING


def fake_stream():
    stream = MagicMock(state=STATE_STOPPED, last_error=None)

    def start() -> bool:
        stream.state = STATE_RECORDING
        return True

    def stop() -> bool:
        stream.state = STATE_STOPPING
        return True

    stream.start.side_effect = start
    stream.stop.side_effect = stop
    return stream


class TestDictation(unittest.TestCase):
    def setUp(self) -> None:
        self.streams: list = []
        self.entry = MagicMock()
        self.entry.activate.side_effect = lambda done: done(None)
        self.dictation = Dictation(self._new_stream, self.entry)
        self.errors: list[str] = []
        self.dictation.on_error = self.errors.append

    def _new_stream(self):
        self.streams.append(fake_stream())
        return self.streams[-1]

    def test_without_a_server_the_mic_stays_off_and_the_reason_is_said(self) -> None:
        problem = ["Set STT_SERVER_URL."]
        dictation = Dictation(
            self._new_stream, self.entry, setup_problem=lambda: problem[0]
        )
        dictation.on_error = self.errors.append
        self.assertEqual(dictation.last_error, problem[0])  # shown from the start
        dictation.toggle()
        self.assertFalse(dictation.mic_on)
        self.assertEqual(self.errors, [problem[0]])
        self.entry.activate.assert_not_called()
        self.assertEqual(self.streams, [])
        problem[0] = None  # the file was fixed: no restart needed
        dictation.toggle()
        self.assertTrue(dictation.mic_on)
        self.assertIsNone(dictation.last_error)

    def test_toggle_turns_the_mic_on_and_off(self) -> None:
        self.dictation.toggle()
        self.assertTrue(self.dictation.mic_on)
        self.dictation.toggle()
        self.assertFalse(self.dictation.mic_on)
        self.streams[0].stop.assert_called_once()

    def test_mic_reopens_only_after_previous_connection_has_closed(self) -> None:
        for _ in range(3):
            self.dictation.toggle()
        self.assertFalse(self.dictation.mic_on)
        self.assertEqual(len(self.streams), 1)
        self.dictation.sync()
        self.assertEqual(len(self.streams), 1)
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.assertTrue(self.dictation.mic_on)
        self.assertEqual(len(self.streams), 2)
        self.entry.restore.assert_not_called()

    def test_hold_release_cancels_start_queued_behind_closing_stream(self) -> None:
        self.dictation.start()
        self.dictation.stop()
        self.dictation.start()
        self.dictation.stop()
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.assertFalse(self.dictation.mic_on)
        self.assertEqual(len(self.streams), 1)
        self.entry.restore.assert_called_once()

    def test_second_toggle_cancels_queued_start(self) -> None:
        for _ in range(4):
            self.dictation.toggle()
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.assertEqual(len(self.streams), 1)

    def test_queued_activation_failure_is_not_retried_by_polling(self) -> None:
        for _ in range(3):
            self.dictation.toggle()
        self.entry.activate.side_effect = lambda done: done("IBus unavailable")
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.dictation.sync()
        self.assertEqual(self.errors, ["IBus unavailable"])
        self.assertEqual(len(self.streams), 1)

    def test_input_method_is_restored_only_after_the_last_words(self) -> None:
        self.dictation.toggle()
        self.dictation.toggle()
        self.dictation.sync()
        self.entry.restore.assert_not_called()
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.entry.restore.assert_called_once()

    def test_a_stream_that_gives_up_turns_the_mic_off_with_its_reason(self) -> None:
        self.dictation.toggle()
        self.streams[0].state = STATE_STOPPED
        self.streams[0].last_error = "key rejected"
        self.dictation.sync()
        self.assertFalse(self.dictation.mic_on)
        self.assertEqual(self.dictation.last_error, "key rejected")

    def test_stream_ending_mid_poll_keeps_the_preview_until_cleanup_has_it(
        self,
    ) -> None:
        cleanup = MagicMock(processing=False)
        dictation = Dictation(lambda _receive: self._new_stream(), self.entry, cleanup)
        dictation.start()
        dictation.stop()

        def stream_ends_now():  # after the poll has looked for finished streams
            self.streams[0].state = STATE_STOPPED

        cleanup.sync.side_effect = stream_ends_now
        dictation.sync()
        self.entry.restore.assert_not_called()
        cleanup.finish.assert_not_called()
        cleanup.sync.side_effect = None
        cleanup.processing = True  # the next poll hands it to cleanup
        dictation.sync()
        cleanup.finish.assert_called_once()
        self.entry.restore.assert_not_called()

    def test_connection_error_stays_after_the_key_is_released(self) -> None:
        self.dictation.start()
        self.streams[0].last_error = "no server"
        self.dictation.stop()
        self.assertEqual(self.dictation.last_error, "no server")
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.assertEqual(self.dictation.last_error, "no server")

    def test_error_found_only_after_release_is_still_reported(self) -> None:
        self.dictation.start()
        self.dictation.stop()
        self.streams[0].last_error = "no server"
        self.streams[0].state = STATE_STOPPED
        self.dictation.sync()
        self.assertEqual(self.dictation.last_error, "no server")

    def test_input_method_failure_opens_no_microphone(self) -> None:
        self.entry.activate.side_effect = lambda done: done("IBus is not running")
        self.dictation.toggle()
        self.assertEqual(self.streams, [])
        self.assertEqual(self.errors, ["IBus is not running"])

    def test_microphone_failure_restores_and_reports(self) -> None:
        broken = MagicMock(last_error="no microphone")
        broken.start.return_value = False
        dictation = Dictation(lambda: broken, self.entry)
        dictation.on_error = self.errors.append
        dictation.toggle()
        self.assertFalse(dictation.mic_on)
        self.entry.restore.assert_called_once()
        self.assertEqual(self.errors, ["no microphone"])

    def test_presses_while_starting_are_ignored(self) -> None:
        self.entry.activate.side_effect = None  # never finishes
        self.dictation.toggle()
        self.dictation.toggle()
        self.entry.activate.assert_called_once()

    def test_start_twice_opens_one_microphone(self) -> None:
        self.dictation.start()
        self.dictation.start()
        self.assertEqual(len(self.streams), 1)
        self.dictation.stop()
        self.assertFalse(self.dictation.mic_on)

    def test_release_before_the_mic_opens_leaves_it_closed(self) -> None:
        done: list = []
        self.entry.activate.side_effect = done.append
        self.dictation.start()
        self.dictation.stop()
        done[0](None)
        self.assertEqual(self.streams, [])
        self.dictation.sync()
        self.entry.restore.assert_called_once()

    def test_shutdown_releases_microphone_and_input_method(self) -> None:
        self.dictation.toggle()
        self.dictation.shutdown()
        self.streams[0].stop.assert_called_once()
        self.entry.close.assert_called_once()

    def test_cleanup_waits_for_final_stream_and_keeps_engine_for_rewrite(self) -> None:
        cleanup = MagicMock(processing=False)
        session = MagicMock()
        cleanup.begin.return_value = session

        def factory(receive):
            self.assertEqual(receive, session.receive)
            return self._new_stream()

        dictation = Dictation(factory, self.entry, cleanup)
        dictation.start()
        dictation.stop()
        dictation.sync()
        cleanup.finish.assert_not_called()
        self.streams[0].state = STATE_STOPPED
        cleanup.processing = True
        dictation.sync()
        cleanup.finish.assert_called_once_with(session, failed=False)
        self.entry.restore.assert_not_called()
        cleanup.processing = False
        dictation.sync()
        self.entry.restore.assert_called_once()

    def test_shutdown_still_closes_mic_and_input_when_cleanup_raises(self) -> None:
        cleanup = MagicMock()
        cleanup.shutdown.side_effect = RuntimeError("cleanup failed")
        stream = fake_stream()
        dictation = Dictation(lambda _receive: stream, self.entry, cleanup)
        dictation.start()
        with self.assertRaises(RuntimeError):
            dictation.shutdown()
        stream.stop.assert_called_once()
        self.entry.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
