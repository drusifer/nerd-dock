"""Streaming client against a fake server (no gi)."""

import os
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

import msgpack
from websockets.sync.client import connect
from websockets.sync.server import serve

from nerd_dock.stt_stream import (
    FRAME_SAMPLES,
    STATE_RECORDING,
    STATE_STOPPED,
    STATE_STOPPING,
    StreamingSTT,
    asr_url,
    audio_message,
    load_api_key,
    pcm16_to_floats,
)
from tests.fakes import FAKE_MIC, FakeKyutai, wait_for


class TestHelpers(unittest.TestCase):
    def test_closed_receiver_does_not_count_as_final_marker_ack(self) -> None:
        stt = StreamingSTT("http://unused", None, lambda _text: None)
        stt._receive([])
        self.assertFalse(stt._marker_ack)
        stt._handle_event({"type": "Marker", "id": 0})
        self.assertTrue(stt._marker_ack)

    def test_url(self) -> None:
        self.assertEqual(asr_url("http://h:8001"), "ws://h:8001/api/asr-streaming")
        self.assertEqual(
            asr_url("wss://h/api/asr-streaming/"), "wss://h/api/asr-streaming"
        )

    def test_pcm16_to_floats(self) -> None:
        self.assertEqual(
            pcm16_to_floats(b"\x00\x00\x00\x40\x00\x80\x01"), [0.0, 0.5, -1.0]
        )

    def test_audio_message_is_float32_msgpack(self) -> None:
        packed = audio_message([0.25] * FRAME_SAMPLES)
        self.assertEqual(packed.count(b"\xca"), FRAME_SAMPLES)
        self.assertEqual(msgpack.unpackb(packed)["pcm"][0], 0.25)

    def test_api_key_from_file(self) -> None:
        with tempfile.NamedTemporaryFile("w", delete=False) as f:
            f.write("export STT_API_KEY='abc'\n")
        self.addCleanup(os.remove, f.name)
        self.assertEqual(load_api_key(f.name), "abc")
        self.assertIsNone(load_api_key("/nonexistent"))


class TestStream(unittest.TestCase):
    def setUp(self) -> None:
        self.server = FakeKyutai()
        self.typed: list[str] = []
        self.stt = StreamingSTT(
            f"http://127.0.0.1:{self.server.port}",
            "key123",
            self.typed.append,
            capture_cmd=FAKE_MIC,
        )

    def tearDown(self) -> None:
        self.stt.stop()
        wait_for(lambda: self.stt.state == STATE_STOPPED)
        self.server.close()

    def test_words_typed_as_they_arrive(self) -> None:
        self.assertTrue(self.stt.start())
        self.assertTrue(wait_for(lambda: len(self.typed) == 2))
        self.assertEqual(self.typed, ["Hello, ", "world. "])
        self.assertEqual(self.server.key, "key123")
        self.assertEqual(len(self.server.audio[0]), FRAME_SAMPLES)
        self.assertAlmostEqual(self.server.audio[0][0], 4096 / 32768)

    def test_stop_closes_the_mic_then_flushes_with_marker(self) -> None:
        self.stt.start()
        wait_for(lambda: len(self.server.audio) > 2)
        self.assertTrue(self.stt.stop())
        self.assertEqual(self.stt.state, STATE_STOPPING)
        self.assertIsNone(self.stt._capture)  # microphone released at once
        self.assertFalse(self.stt.stop())
        self.assertTrue(wait_for(lambda: self.stt.state == STATE_STOPPED, timeout=3))
        self.assertEqual(self.server.markers, 1)
        self.assertFalse(any(self.server.audio[-1]))  # only silence after stop

    def test_feedback_tracks_actual_connection_not_mic_or_each_word(self) -> None:
        events = []
        stt = StreamingSTT(
            f"http://127.0.0.1:{self.server.port}",
            None,
            self.typed.append,
            capture_cmd=FAKE_MIC,
            on_open=lambda: events.append("open"),
            on_close=lambda: events.append("closed"),
        )
        try:
            self.assertEqual(events, [])
            self.assertTrue(stt.start())
            self.assertTrue(wait_for(lambda: len(self.typed) == 2))
            self.assertEqual(events, ["open"])
            stt.stop()
            self.assertTrue(wait_for(lambda: stt.state == STATE_STOPPED))
            self.assertEqual(events, ["open", "closed"])
        finally:
            stt.stop()
            wait_for(lambda: stt.state == STATE_STOPPED)

    def test_feedback_failure_does_not_interrupt_dictation(self) -> None:
        def broken():
            raise OSError("audio unavailable")

        stt = StreamingSTT(
            f"http://127.0.0.1:{self.server.port}",
            None,
            self.typed.append,
            capture_cmd=FAKE_MIC,
            on_open=broken,
            on_close=broken,
        )
        try:
            self.assertTrue(stt.start())
            self.assertTrue(wait_for(lambda: len(self.typed) == 2))
            stt.stop()
            self.assertTrue(wait_for(lambda: stt.state == STATE_STOPPED))
            self.assertIsNone(stt.last_error)
        finally:
            stt.stop()
            wait_for(lambda: stt.state == STATE_STOPPED)

    def test_unreachable_server_is_reported_while_the_level_still_moves(self) -> None:
        stt = StreamingSTT(
            "http://127.0.0.1:1", None, self.typed.append, capture_cmd=FAKE_MIC
        )
        try:
            self.assertTrue(stt.start())
            self.assertTrue(wait_for(lambda: stt.last_error and stt.level > 0))
            self.assertIn("No connection to speech server 127.0.0.1:1", stt.last_error)
            self.assertFalse(stt.connected)
            self.assertEqual(stt.state, STATE_RECORDING)
        finally:
            stt.stop()
            wait_for(lambda: stt.state == STATE_STOPPED)

    def test_dead_microphone_is_not_blamed_on_the_server(self) -> None:
        stt = StreamingSTT(
            f"http://127.0.0.1:{self.server.port}",
            None,
            self.typed.append,
            capture_cmd=[sys.executable, "-c", ""],
        )
        self.assertTrue(stt.start())
        self.assertTrue(wait_for(lambda: stt.state == STATE_STOPPED))
        self.assertEqual(stt.last_error, "The microphone stopped sending audio.")

    def test_wrong_key_stops_without_retry(self) -> None:
        def reject(connection, _request):
            return connection.respond(403, "Unauthorized\n")

        srv = serve(lambda ws: None, "127.0.0.1", 0, process_request=reject)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        events = []
        stt = StreamingSTT(
            f"http://127.0.0.1:{srv.socket.getsockname()[1]}",
            "bad",
            self.typed.append,
            capture_cmd=FAKE_MIC,
            on_open=lambda: events.append("open"),
            on_close=lambda: events.append("closed"),
            on_fail=lambda: events.append("failed"),
        )
        self.assertTrue(stt.start())
        self.assertTrue(wait_for(lambda: stt.state == STATE_STOPPED))
        self.assertIn("rejected the API key", stt.last_error)
        self.assertEqual(events, ["failed"])
        srv.shutdown()

    def test_release_while_connecting_never_says_ready(self) -> None:
        events = []
        stt = StreamingSTT(
            f"http://127.0.0.1:{self.server.port}",
            None,
            self.typed.append,
            capture_cmd=FAKE_MIC,
            on_open=lambda: events.append("open"),
            on_close=lambda: events.append("closed"),
            on_fail=lambda: events.append("failed"),
        )
        real_connect = connect

        def release_then_connect(*args, **kwargs):
            stt.stop()
            return real_connect(*args, **kwargs)

        with patch("websockets.sync.client.connect", release_then_connect):
            self.assertTrue(stt.start())
            self.assertTrue(wait_for(lambda: stt.state == STATE_STOPPED))
        self.assertEqual(events, ["failed"])

    def test_unconfirmed_final_words_sound_failure_instead_of_close(self) -> None:
        events = []
        stt = StreamingSTT(
            f"http://127.0.0.1:{self.server.port}",
            None,
            self.typed.append,
            capture_cmd=FAKE_MIC,
            on_open=lambda: events.append("open"),
            on_close=lambda: events.append("closed"),
            on_fail=lambda: events.append("failed"),
        )
        with patch.object(stt, "_flush", return_value=False):
            self.assertTrue(stt.start())
            self.assertTrue(wait_for(lambda: events == ["open"]))
            stt.stop()
            self.assertTrue(wait_for(lambda: stt.state == STATE_STOPPED))
        self.assertEqual(events, ["open", "failed"])


if __name__ == "__main__":
    unittest.main()
