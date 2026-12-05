"""Sentence by sentence: clean finished sentences while the speaker is still talking.

Only the model requests happen early. The field is still changed once, at the end,
by the caller. Results are kept in memory only.
"""

import logging
import re
import threading
from collections.abc import Callable
from pathlib import Path

from nerd_dock.cleanup import CleanupError

logger = logging.getLogger("nerd_dock.sentence_cleanup")

# Whitespace must follow, so "3.5" and "example.com" stay whole.
SENTENCE_END = re.compile(r"[.!?][\"')\]]*\s+")
MIN_WORDS = 6  # short sentences ("Yes.", "Dr.") travel with the next one
MAX_CONTEXT_CHARS = 8000
WAIT = 90.0  # every cleaner has its own shorter deadline


class _Chunk:
    """One request: its raw words, then the cleaned words or the failure."""

    def __init__(self, text: str, context: str) -> None:
        self.text = text
        self.context = context[-MAX_CONTEXT_CHARS:]
        self.cleaned = ""
        self.error: Exception | None = None
        self.done = threading.Event()

    def run(self, clean: Callable[[str, str], str]) -> None:
        try:
            self.cleaned = clean(self.text, self.context)
        except Exception as error:  # re-raised by finish()
            self.error = error
        finally:
            self.done.set()


class SentenceCleanup:
    """One passage. feed() runs on GTK's thread, finish() later on a worker."""

    def __init__(self, clean: Callable, context: str, submit: Callable) -> None:
        self._clean = clean
        self._context = context
        self._submit = submit
        self._chunks: list[_Chunk] = []
        self._sent = 0

    def feed(self, transcript: str) -> None:
        """The transcript only grows; send each sentence that is now complete."""
        for match in SENTENCE_END.finditer(transcript, self._sent):
            if len(transcript[self._sent : match.end()].split()) >= MIN_WORDS:
                chunk = self._take(transcript, match.end())
                self._submit(lambda chunk=chunk: chunk.run(self._clean))

    def finish(self, transcript: str) -> str:
        """Clean what is left, wait for the earlier sentences and join them all."""
        if transcript[self._sent :].strip():
            self._take(transcript, len(transcript)).run(self._clean)
        logger.info("Sentence cleanup requests=%d", len(self._chunks))
        parts = []
        for chunk in self._chunks:
            if not chunk.done.wait(WAIT):
                raise CleanupError("Cleanup timed out; your original text was kept.")
            if chunk.error:
                raise chunk.error
            spacing = chunk.text[len(chunk.text.rstrip()) :]
            parts.append(chunk.cleaned.strip() + spacing)
        return "".join(parts).rstrip()

    def _take(self, transcript: str, end: int) -> _Chunk:
        context = " ".join(
            filter(None, (self._context, transcript[: self._sent].strip()))
        )
        chunk = _Chunk(transcript[self._sent : end], context)
        self._chunks.append(chunk)
        self._sent = end
        return chunk


class SentenceMode:
    """A saved, default-off switch."""

    def __init__(self, path: Path) -> None:
        self._path = path
        try:
            self.enabled = path.read_text().strip() == "on"
        except (OSError, UnicodeError):
            self.enabled = False

    def set_enabled(self, enabled: bool) -> None:
        """Applies from the next dictation."""
        self.enabled = enabled
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("on\n" if enabled else "off\n")
        except OSError:
            logger.warning("The sentence mode preference could not be saved.")

    def start(
        self, clean: Callable, context: str, submit: Callable
    ) -> SentenceCleanup | None:
        return SentenceCleanup(clean, context, submit) if self.enabled else None
