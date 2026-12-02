"""The microphone switch: on or off.

Each time the mic opens, a new speech stream is made, so a stream that is still
delivering its last words never delays reopening. Words go through the input method.
"""

import logging
from collections.abc import Callable

from nerd_dock.stt_stream import STATE_RECORDING, STATE_STOPPED

logger = logging.getLogger("nerd_dock.dictation")


class Dictation:
    """Opens the input method before the microphone, and restores it afterwards."""

    def __init__(self, new_stream: Callable[[], object], text_entry) -> None:
        self._new_stream = new_stream
        self._text_entry = text_entry
        self._stream = None  # the stream the microphone is feeding
        self._closing: list = []  # streams still delivering their last words
        self._starting = False
        self._wanted = False  # False: the key was released before the mic opened
        self._error: str | None = None
        self.on_error: Callable[[str], None] = lambda _reason: None

    @property
    def mic_on(self) -> bool:
        return self._stream is not None and self._stream.state == STATE_RECORDING

    @property
    def last_error(self) -> str | None:
        return self._error or (self._stream.last_error if self._stream else None)

    def toggle(self) -> None:
        """Turns the microphone off if it is on, otherwise on."""
        if self._starting:
            return
        if self.mic_on:
            self.stop()
        else:
            self.start()

    def start(self) -> None:
        """Turns the microphone on, if it is not already.

        Turning on finishes later; a failure is reported through on_error.
        """
        self._wanted = True
        if self.mic_on or self._starting:
            return
        self._starting = True
        self._error = None
        self._text_entry.activate(self._activated)

    def stop(self) -> None:
        """Turns the microphone off, also while it is still opening."""
        self._wanted = False
        if self._stream:
            self._close()

    def sync(self) -> None:
        """Notices streams that ended and releases the input method. Poll this."""
        self._closing = [s for s in self._closing if s.state != STATE_STOPPED]
        if self._stream and self._stream.state == STATE_STOPPED:
            self._error = self._stream.last_error  # it gave up, e.g. key rejected
            self._stream = None
        if not (self._stream or self._closing or self._starting):
            self._text_entry.restore()

    def shutdown(self) -> None:
        """Releases the microphone and the input method."""
        self.stop()
        self._text_entry.close()

    def _close(self) -> None:
        self._stream.stop()
        self._closing.append(self._stream)
        self._stream = None

    def _activated(self, error: str | None) -> None:
        self._starting = False
        if not (error or self._wanted):
            return  # released while opening; sync() restores the input method
        if not error:
            stream = self._new_stream()
            if stream.start():
                self._stream = stream
                return
            error = stream.last_error or "The microphone did not open."
            self._text_entry.restore()
        self._error = error
        logger.error("Mic not turned on: %s", error)
        self.on_error(error)
