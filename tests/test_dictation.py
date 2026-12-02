"""The microphone switch: streams per mic-on, and the input method around them."""

import unittest
from unittest.mock import MagicMock

from nerd_dock.dictation import Dictation
from nerd_dock.stt_stream import STATE_RECORDING, STATE_STOPPED, STATE_STOPPING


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

    def test_toggle_turns_the_mic_on_and_off(self) -> None:
        self.dictation.toggle()
        self.assertTrue(self.dictation.mic_on)
        self.dictation.toggle()
        self.assertFalse(self.dictation.mic_on)
        self.streams[0].stop.assert_called_once()

    def test_mic_reopens_while_last_words_are_still_arriving(self) -> None:
        for _ in range(3):
            self.dictation.toggle()
        self.assertTrue(self.dictation.mic_on)
        self.assertEqual(len(self.streams), 2)
        self.assertEqual(self.streams[0].state, STATE_STOPPING)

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


if __name__ == "__main__":
    unittest.main()
