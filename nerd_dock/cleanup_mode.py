"""Keep live dictation separate from bounded, optional after-stop cleanup."""

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from queue import Empty, Full, Queue

from nerd_dock.cleanup import MAX_INPUT_CHARS, CleanupError
from nerd_dock.text_diff import changes
from nerd_dock.transcript import Transcript

logger = logging.getLogger("nerd_dock.cleanup_mode")

UNAVAILABLE = "Cleanup model not set up. Sign in to its CLI, or add its API key."


def background(job: Callable[[], None]) -> None:
    """A slow model must never block GTK or microphone control."""
    threading.Thread(target=job, daemon=True).start()


@dataclass(eq=False)
class Session:
    """One stream's words; only receive() is called from a worker thread."""

    enabled: bool
    token: object = None
    text: str = ""
    overflow: bool = False
    closed: bool = False
    chosen: bool = False  # the owner picked a version; no later answer overrides it
    words: Queue = field(default_factory=lambda: Queue(maxsize=256))

    def receive(self, text: str) -> None:
        """Apply backpressure, with a quit escape, instead of unbounded buffering."""
        for offset in range(0, len(text), 4096):
            while not self.closed:
                try:
                    self.words.put(text[offset : offset + 4096], timeout=0.1)
                    break
                except Full:
                    continue


class CleanupMode:
    """Main-thread controller: saved preference, sessions, worker and recovery."""

    def __init__(
        self,
        cleaner,
        entry,
        path: Path,
        submit: Callable = background,
        comparison=None,
    ) -> None:
        self.comparison = comparison
        self._cleaner = cleaner
        self._entry = entry
        self._path = path
        self._submit = submit
        self._latest: Session | None = None
        self._sessions: list[Session] = []
        self._pending: Session | None = None
        self._busy = False
        self._closed = False
        self._results: Queue = Queue(maxsize=1)
        self.error: str | None = None
        self.status = ""
        self.result = ""
        self.diff = ()  # what cleanup changed; memory only
        self.transcript = Transcript()
        self.chosen = ""  # the model whose text the owner picked
        self.on_applied: Callable[[], None] = lambda: None
        self.on_failed: Callable[[], None] = lambda: None
        try:
            self.enabled = path.read_text().strip() == "on"
        except (OSError, UnicodeError):
            self.enabled = False
        if self.enabled and not cleaner.available:
            self.enabled = False
            self.error = UNAVAILABLE
        self._prepare()

    @property
    def processing(self) -> bool:
        return not self._closed and (self._busy or self._pending is not None)

    def set_enabled(self, enabled: bool) -> None:
        """The current passage keeps the preference it started with."""
        if enabled and not self._cleaner.available:
            self.error = UNAVAILABLE
            return
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("on\n" if enabled else "off\n")
        except OSError:
            self.error = "The Cleanup preference could not be saved."
            return
        self.enabled = enabled
        self.error = None
        self._prepare()

    @property
    def settings_error(self) -> str | None:
        """A saved-settings problem, which outlives any one passage."""
        return self.comparison.error if self.comparison else None

    @property
    def models(self) -> tuple[str, ...]:
        names = getattr(self._cleaner, "names", ())
        return names if isinstance(names, tuple) else ()  # () for a single cleaner

    @property
    def model(self) -> str:
        return getattr(self._cleaner, "selected", "")

    def set_model(self, name: str) -> None:
        """Applies from the next cleanup."""
        self._cleaner.select(name)
        self.error = None if self._cleaner.available else UNAVAILABLE
        self._prepare()

    def _prepare(self) -> None:
        """Warm only enabled cleanup, without blocking the window or microphone."""
        if self.enabled:
            try:
                self._cleaner.prepare()
            except Exception:
                logger.debug("Cleanup warm-up deferred until needed.")

    def begin(self) -> Session:
        """A newer dictation revokes every older automatic replacement."""
        if self._latest and self._latest.token is not None:
            self._entry.invalidate_passage(self._latest.token)
        self.transcript.clear()  # Output text starts empty with each Super+Z
        token = self._entry.begin_passage() if self.enabled else None
        session = Session(self.enabled, token)
        self._sessions.append(session)
        self._latest = session
        self._pending = None
        self.error = None
        self.status = ""
        self.result, self.diff = "", ()
        self.chosen = ""
        if self.comparison:
            self.comparison.clear()
        return session

    def drain(self, session: Session) -> None:
        """Deliver queued words live on GTK's thread before testing completion."""
        while True:
            try:
                text = session.words.get_nowait()
            except Empty:
                return
            if self._closed:
                continue
            # Kept even with nowhere to type it, but never from a password field.
            if getattr(self._entry, "private_field", False) is not True:
                self.transcript.add(text)
            if session.enabled:
                self._entry.commit_passage(session.token, text)
                if len(session.text) + len(text) <= MAX_INPUT_CHARS:
                    session.text += text
                else:
                    session.overflow = True
            else:
                self._entry.commit(text)

    @staticmethod
    def _context(session: Session) -> str:
        context = getattr(session.token, "context", "")
        return context if isinstance(context, str) else ""

    def release(self, session: Session) -> None:
        """Mic off: show what has arrived, then watch for the user moving on."""
        self.drain(session)
        if session.enabled:
            self._entry.release_passage(session.token)

    @staticmethod
    def _moved_on(session: Session) -> bool:
        """The user submitted, typed or left: the field must not change any more."""
        return getattr(session.token, "abandoned", False) is True

    def finish(self, session: Session, failed: bool = False) -> None:
        self.drain(session)
        session.closed = True
        if session in self._sessions:
            self._sessions.remove(session)
        if self._closed or session is not self._latest or not session.enabled:
            logger.info("Cleanup phase=skipped reason=inactive_or_superseded")
            return
        if failed or session.overflow or getattr(session.token, "sensitive", False):
            self._entry.invalidate_passage(session.token)
            if failed:
                reason = "stream_error"
                self.error = (
                    "Cleanup skipped: final words were not confirmed. "
                    "Original text kept."
                )
            elif session.overflow:
                reason = "overflow"
                self.error = (
                    "Cleanup skipped: dictation was too long. Original text kept."
                )
            else:
                reason = "sensitive"
                self.error = "Cleanup skipped in a private field. Original text kept."
            logger.info("Cleanup phase=skipped reason=%s", reason)
            if not failed:  # the stream already sounded its own failure
                self._feedback(self.on_failed)
            return
        if not session.text.strip():
            self._entry.invalidate_passage(session.token)
            return
        self._entry.seal_passage(session.token)
        if self._busy:
            self._pending = session
        else:
            self._launch(session)

    def _launch(self, session: Session) -> None:
        self._busy = True
        self.status = "Cleaning text…"
        context = self._context(session)
        report = None
        if self.comparison:
            report = self.comparison.start(session.text, context)
        logger.info("Cleanup phase=started input_chars=%d", len(session.text))

        def work() -> None:
            started = time.monotonic()
            try:
                value = self._cleaner.clean(session.text, context)
                error = None
            except CleanupError as exc:
                value = ""
                error = str(exc)
            except Exception:
                # The CLI's error/body may contain text or credentials.
                value = ""
                error = "Cleanup failed. Check the model's sign-in; original text kept."
            logger.info(
                "Cleanup phase=model_finished elapsed_ms=%d output_chars=%d failed=%s",
                (time.monotonic() - started) * 1000,
                len(value),
                bool(error),
            )
            if report:
                report(time.monotonic() - started, value, error)
            self._results.put((session, value, error))

        self._submit(work)

    def sync(self) -> None:
        """Apply worker results on GTK's thread, with session identity checks."""
        try:
            session, value, error = self._results.get_nowait()
        except Empty:
            return
        self._busy = False
        if not self._closed and session is self._latest:
            self._accept(session, value, error)
        if self._pending and not self._closed:
            pending, self._pending = self._pending, None
            if pending is self._latest:
                self._launch(pending)

    def choose(self, name: str, value: str) -> None:
        """The owner's pick goes to Output text; the field is never rewritten."""
        session = self._latest
        if self._closed or session is None:
            return
        session.chosen = True
        self._record(session, value)
        self.chosen, self.error, self.result = name, None, ""
        whose = f"{name}'s" if name else "this"
        self.status = f"Copied {whose} text and put it in Output text. Paste to use it."
        logger.info("Cleanup phase=chosen model=%s", name or "selected")

    def _accept(self, session: Session, value: str, error: str | None) -> None:
        """Complete owned preview or finalize the original and offer recovery."""
        if session.chosen:
            self._entry.invalidate_passage(session.token)
            return
        if self._moved_on(session):
            self._keep_aside(session, value, error)
            return
        self.error = error
        self.status = ""
        if error:
            logger.info("Cleanup phase=skipped reason=model_error")
            self._entry.invalidate_passage(session.token)
            self._feedback(self.on_failed)
            return
        if not value:
            return
        if value.strip() == session.text.strip():
            # Nothing improved: just drop the underline, with no "improved" sound.
            self._entry.invalidate_passage(session.token)
            self.status = self._with_verdict("No edits needed.")
            self.result, self.diff = "", ()
            logger.info("Cleanup phase=applied changed=False")
            return
        replacement = self._record(session, value)
        if self._entry.replace_passage(session.token, session.text, replacement):
            self.status = self._with_verdict("Cleanup applied.")
            logger.info("Cleanup phase=applied changed=True")
            self.result = ""
            self._feedback(self.on_applied)
            return
        self._entry.invalidate_passage(session.token)
        self.result = value
        self.error = "Original text kept. The cleaned text is in Output text."
        logger.info(
            "Cleanup phase=recovery reason=%s",
            getattr(session.token, "reason", "preview_unavailable"),
        )
        self._feedback(self.on_failed)

    def _record(self, session: Session, value: str) -> str:
        """Put the cleaned passage in Output text; returns it as a field wants it."""
        trailing = session.text[len(session.text.rstrip()) :]
        replacement = value.rstrip() + trailing
        self.diff = changes(session.text, value)
        self.transcript.replace(replacement)
        return replacement

    def _keep_aside(self, session: Session, value: str, error: str | None) -> None:
        """Quietly: no sound or notification, and nothing more goes in the field."""
        self.error, self.result = None, ""
        if error:
            self.status = error
        elif not value or value.strip() == session.text.strip():
            self.status = self._with_verdict("No edits needed.")
        else:
            self._record(session, value)
            self.status = self._with_verdict(
                "You had moved on: the cleaned text is in Output text."
            )
        logger.info(
            "Cleanup phase=kept_aside failed=%s reason=%s",
            bool(error),
            getattr(session.token, "reason", ""),
        )

    def _with_verdict(self, status: str) -> str:
        verdict = getattr(self._cleaner, "verdict", "")
        return f"{status} {verdict}" if verdict and isinstance(verdict, str) else status

    @staticmethod
    def _feedback(callback: Callable[[], None]) -> None:
        try:
            callback()
        except Exception:
            logger.debug("Cleanup audio feedback unavailable.")

    def shutdown(self) -> None:
        """No late result may touch a field after Quit."""
        self._closed = True
        latest = self._latest
        for session in self._sessions:
            session.closed = True
        self._sessions.clear()
        self._pending = self._latest = None
        self.result, self.diff = "", ()
        self.transcript.clear()
        try:
            if self.comparison:
                self.comparison.cancel()
            self._cleaner.cancel()
        finally:
            if latest and latest.token is not None:
                self._entry.invalidate_passage(latest.token)
