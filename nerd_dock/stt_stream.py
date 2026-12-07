"""Streaming speech-to-text against a Kyutai moshi-server (``/api/asr-streaming``).

Each word arrives about half a second after it is spoken and is never revised, so words
are typed while you talk. Protocol (kyutai-labs/delayed-streams-modeling):

* client -> server: msgpack ``{"type": "Audio", "pcm": [float32, ...]}``, 24 kHz mono,
  1920 samples (80 ms) per message; ``{"type": "Marker", "id": n}`` to flush.
* server -> client: ``Word{text,start_time}``, ``EndWord``, ``Step`` (VAD), ``Ready``,
  and the ``Marker`` echoed once all audio sent before it has been transcribed.
* auth: header ``kyutai-api-key: <key>``.

No GTK imports, so it is testable without a display.
"""

import array
import logging
import os
import shutil
import subprocess  # nosec B404
import sys
import threading
import time
from collections import deque
from collections.abc import Callable

import msgpack

from nerd_dock.audio_level import level

logger = logging.getLogger("nerd_dock.stt")

STATE_STOPPED = "STOPPED"
STATE_RECORDING = "RECORDING"
STATE_STOPPING = "STOPPING"  # flushing the last words

SAMPLE_RATE = 24000
FRAME_SAMPLES = 1920  # 80 ms, the model's frame
FRAME_BYTES = FRAME_SAMPLES * 2  # PCM16 from the capture tool
FRAME_SECONDS = FRAME_SAMPLES / SAMPLE_RATE
SILENCE = [0.0] * FRAME_SAMPLES
FLUSH_TIMEOUT = 5.0  # stop: max wait for the marker echo
FLUSH_TAIL_S = 1.5  # stop: silence before the marker so the last word completes
MAX_BACKOFF = 15.0
BUFFER_FRAMES = int(5 / FRAME_SECONDS)  # speech kept while (re)connecting
MIC_LOST = "The microphone stopped sending audio."
NOT_SENT = "Stopped before the speech server was connected. Nothing was sent."
ASR_PATH = "/api/asr-streaming"
KEY_FILE = "~/.config/pi-patch/stt.env"
KEY_VAR = "STT_API_KEY"
SERVER_URL = "http://superman.pi-patch.lan:8001"


def load_api_key(key_file: str = KEY_FILE, key_var: str = KEY_VAR) -> str | None:
    """Returns the API key from the key file's ``<key_var>=...`` line."""
    try:
        with open(os.path.expanduser(key_file), encoding="utf-8") as f:
            for line in f:
                name, _, value = line.strip().removeprefix("export ").partition("=")
                if name == key_var and value:
                    return value.strip("'\"")
    except OSError as e:
        logger.debug("No STT key file: %s", e)
    return None


def capture_command() -> list[str] | None:
    """First available raw PCM16 24 kHz mono microphone capture command."""
    if shutil.which("parec"):
        return [
            "parec",
            "--format=s16le",
            f"--rate={SAMPLE_RATE}",
            "--channels=1",
            "--latency-msec=100",
        ]
    if shutil.which("arecord"):
        return ["arecord", "-q", "-t", "raw", "-f", "S16_LE", "-r", "24000", "-c", "1"]
    return None


def asr_url(base_url: str) -> str:
    """``http(s)://host:port`` or a ws(s) URL -> the streaming ASR endpoint."""
    url = base_url.rstrip("/")
    url = url.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
    return url if url.endswith(ASR_PATH) else url + ASR_PATH


def pcm16_to_floats(chunk: bytes) -> list[float]:
    """Little-endian PCM16 bytes -> floats in [-1, 1)."""
    samples = array.array("h")
    samples.frombytes(chunk[: len(chunk) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return [s / 32768.0 for s in samples]


class MicrophoneLostError(Exception):
    """The capture tool ended while the mic was meant to be on."""


def audio_message(samples: list[float]) -> bytes:
    """One msgpack Audio message (float32 on the wire)."""
    return msgpack.packb(
        {"type": "Audio", "pcm": samples}, use_bin_type=True, use_single_float=True
    )


class StreamingSTT:
    """One stretch of dictation: the microphone and a server connection of its own.

    stop() releases the microphone at once, then sends a Marker and silence until the
    server echoes it, so the last words still arrive before the connection closes.
    """

    def __init__(
        self,
        url: str,
        api_key: str | None,
        type_text: Callable[[str], None],
        capture_cmd: list[str] | None = None,
        on_open: Callable[[], None] | None = None,
        on_close: Callable[[], None] | None = None,
        on_fail: Callable[[], None] | None = None,
    ) -> None:
        self.url = asr_url(url)
        self._api_key = api_key
        self._type_text = type_text
        self._capture_cmd = capture_cmd
        self._on_open = on_open
        self._on_close = on_close
        self._on_fail = on_fail
        self._failure_reported = False  # once per outage, not once per retry
        self.state: str = STATE_STOPPED
        self.last_error: str | None = None
        self.level = 0.0  # loudness of the latest microphone frame, 0 to 1
        self._frames: deque[list[float]] = deque(maxlen=BUFFER_FRAMES)
        self._frame_ready = threading.Event()
        self._mic_lost = threading.Event()
        self._stop = threading.Event()
        self._marker_seen = threading.Event()
        self._marker_ack = False
        self._capture: subprocess.Popen | None = None
        self._ws = None

    # Public control surface -------------------------------------------------

    @property
    def connected(self) -> bool:
        """True while the speech server is receiving the microphone."""
        return self._ws is not None

    def start(self) -> bool:
        """Opens the microphone and begins streaming. False if it cannot start."""
        if self.state != STATE_STOPPED:
            return False
        cmd = self._capture_cmd or capture_command()
        if not cmd:
            self.last_error = "No capture tool found (install pulseaudio-utils)."
            logger.error(self.last_error)
            return False
        try:
            self._capture = subprocess.Popen(  # nosec B603
                cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
            )
        except OSError as e:
            self.last_error = f"Cannot start microphone capture: {e}"
            logger.error(self.last_error)
            return False
        self.last_error = None
        self._stop.clear()
        self._mic_lost.clear()
        self._frames.clear()
        self.state = STATE_RECORDING
        threading.Thread(
            target=self._read_mic, args=(self._capture,), daemon=True
        ).start()
        threading.Thread(target=self._run, daemon=True).start()
        return True

    def stop(self) -> bool:
        """Closes the microphone; the words still on their way are delivered."""
        if self.state != STATE_RECORDING:
            return False
        self.state = STATE_STOPPING
        self._stop.set()
        self._kill_capture()
        # Non-blocking: the stream thread flushes, then reports STOPPED itself.
        return True

    # Internals --------------------------------------------------------------

    def _kill_capture(self) -> None:
        proc, self._capture = self._capture, None
        if proc:
            proc.kill()
            proc.wait()

    def _read_mic(self, capture: subprocess.Popen) -> None:
        """Reads the mic whether or not the server is there, so the level is true."""
        while chunk := capture.stdout.read(FRAME_BYTES):
            samples = pcm16_to_floats(chunk)
            self.level = level(samples)
            self._frames.append(samples)
            self._frame_ready.set()
        if not self._stop.is_set():
            self.level = 0.0
            self._mic_lost.set()
            self._frame_ready.set()

    def _send(self, data: bytes) -> None:
        ws = self._ws
        if ws is None:
            return
        try:
            ws.send(data)
        except Exception as e:
            logger.debug("STT send failed: %s", e)

    def _run(self) -> None:
        """Connect/stream loop; reconnects with backoff until stopped."""
        backoff = 1.0
        while not self._stop.is_set():
            if self._mic_lost.is_set():
                self.last_error = MIC_LOST
                logger.error(MIC_LOST)
                self._report_failure()
                break
            try:
                self._session()
                backoff = 1.0
            except MicrophoneLostError:
                continue  # reported at the top of the loop
            except PermissionError as e:
                self.last_error = str(e)
                logger.error("STT: %s", e)
                self._report_failure()
                break
            except Exception as e:
                server = self.url.split("/")[2]
                self.last_error = f"No connection to speech server {server}: {e}"
                logger.warning("%s; retrying in %.0fs", self.last_error, backoff)
                self._report_failure()
                self._stop.wait(backoff)
                backoff = min(backoff * 2, MAX_BACKOFF)
        self._kill_capture()
        self.state = STATE_STOPPED

    def _session(self) -> None:
        from websockets.exceptions import InvalidStatus
        from websockets.sync.client import connect

        headers = {"kyutai-api-key": self._api_key} if self._api_key else {}
        self._marker_seen.clear()
        self._marker_ack = False
        try:
            ws = connect(
                self.url, additional_headers=headers, open_timeout=10, max_size=None
            )
        except InvalidStatus as e:
            code = e.response.status_code
            if code in (401, 403):
                raise PermissionError(
                    f"STT server rejected the API key (HTTP {code})."
                ) from e
            raise
        with ws:
            if self._stop.is_set():
                # Released while connecting: never say "ready" with the mic off,
                # and say that nothing spoken was sent.
                self.last_error = NOT_SENT
                self._report_failure()
                return
            self._ws = ws
            self._failure_reported = False
            self._feedback(self._on_open)
            self.last_error = None  # connected: drop any earlier failure
            receiver = threading.Thread(target=self._receive, args=(ws,), daemon=True)
            receiver.start()
            confirmed = False
            try:
                self._stream_audio(receiver)
                confirmed = self._flush(receiver)
                if not confirmed:
                    self.last_error = "Final transcription could not be confirmed."
            finally:
                self._ws = None
                try:
                    ws.close()
                finally:
                    receiver.join()  # STOPPED follows the last word callback
                    if confirmed:
                        self._feedback(self._on_close)
                    else:
                        self._report_failure()

    def _report_failure(self) -> None:
        if not self._failure_reported:
            self._failure_reported = True
            self._feedback(self._on_fail)

    @staticmethod
    def _feedback(callback: Callable[[], None] | None) -> None:
        if callback is not None:
            try:
                callback()
            except Exception:
                logger.debug("Stream audio feedback unavailable.")

    def _stream_audio(self, receiver: threading.Thread) -> None:
        while not self._stop.is_set() and receiver.is_alive():
            if self._frames:
                self._send(audio_message(self._frames.popleft()))
            elif self._mic_lost.is_set():
                raise MicrophoneLostError
            else:
                self._frame_ready.wait(FRAME_SECONDS)
                self._frame_ready.clear()
        if not self._stop.is_set():
            raise ConnectionError("server closed the connection")

    def _flush(self, receiver: threading.Thread) -> bool:
        """Trailing silence (so the last word completes), a Marker, then silence until
        the server echoes it. Without the tail the last word is lost (verified live).
        The tail goes at once: pacing it in real time only delayed the stop cue."""
        started = time.monotonic()
        silence = audio_message(SILENCE)
        for _ in range(int(FLUSH_TAIL_S / FRAME_SECONDS)):
            if not receiver.is_alive():
                return False
            self._send(silence)
        self._send(msgpack.packb({"type": "Marker", "id": 0}))
        end = time.monotonic() + FLUSH_TIMEOUT
        while receiver.is_alive() and time.monotonic() < end:
            if self._marker_seen.wait(FRAME_SECONDS):
                logger.info("Final words flushed in %.2fs", time.monotonic() - started)
                return self._marker_ack
            self._send(silence)
        logger.debug("Flush: no marker echo within %.0fs", FLUSH_TIMEOUT)
        return False

    def _receive(self, ws) -> None:
        try:
            for raw in ws:
                if isinstance(raw, bytes):
                    self._handle_event(msgpack.unpackb(raw, raw=False))
        except Exception as e:
            logger.debug("STT receiver ended: %s", e)
        finally:
            self._marker_seen.set()

    def _handle_event(self, event: dict) -> None:
        kind = event.get("type")
        if kind == "Word":
            text = (event.get("text") or "").strip()
            if text:
                self._type_text(text + " ")
        elif kind == "Marker":
            self._marker_ack = True
            self._marker_seen.set()
        elif kind == "Error":
            logger.warning("STT server error: %s", event.get("message", event))
