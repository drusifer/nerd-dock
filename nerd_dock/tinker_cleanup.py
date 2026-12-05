"""Inkling on Thinking Machines' Tinker, through the OpenAI Python client.

A plain chat completion: no tools are offered, so the model can only answer.
Uses the owner's own API key; transcript text is never logged.
"""

import contextlib
import importlib.util
import os
import threading
import time

from nerd_dock.cleanup import (
    INSTRUCTIONS,
    MAX_INPUT_CHARS,
    MAX_OUTPUT_CHARS,
    CleanupError,
    request_text,
    validated_text,
)
from nerd_dock.stt_stream import load_api_key

BASE_URL = "https://tinker.thinkingmachines.dev/services/tinker-prod/oai/api/v1"
MODEL = "thinkingmachines/Inkling-2-Small"
# Lowest useful value measured 2026-12-04: 0.0 and "none" reasoned longer.
EFFORT = 0.1
TIMEOUT = 30.0
KEY_VAR = "TINKER_API_KEY"
FAILED = "Inkling failed. Check your Tinker key or usage limit."


class InklingCleaner:
    """Keep one HTTP client; each passage is an independent request."""

    name = "Inkling"

    def __init__(self, key_file: str, timeout: float = TIMEOUT) -> None:
        self.key_file = key_file
        self.timeout = timeout
        self._lock = threading.Lock()
        self._client = None
        self._cancelled = False

    def _key(self) -> str | None:
        return os.environ.get(KEY_VAR) or load_api_key(self.key_file, KEY_VAR)

    @property
    def available(self) -> bool:
        return importlib.util.find_spec("openai") is not None and bool(self._key())

    def prepare(self) -> None:
        """The first import is slow, so do it off the GTK thread."""
        threading.Thread(target=self._warm, daemon=True).start()

    def _warm(self) -> None:
        with contextlib.suppress(Exception):  # clean() reports the reason
            self._connect()

    def _connect(self):
        with self._lock:
            if self._cancelled:
                raise CleanupError("Cancelled.")
            if self._client is None:
                key = self._key()
                if not key:
                    raise CleanupError(f"No {KEY_VAR} in {self.key_file}.")
                from openai import OpenAI

                self._client = OpenAI(
                    base_url=BASE_URL,
                    api_key=key,
                    timeout=self.timeout,
                    max_retries=0,  # a late cleanup is worse than none
                )
            return self._client

    def clean(self, text: str, context: str = "") -> str:
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        deadline = time.monotonic() + self.timeout
        try:
            stream = self._connect().chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": INSTRUCTIONS},
                    {"role": "user", "content": request_text(text, context)},
                ],
                extra_body={"reasoning_effort": EFFORT},
                stream=True,
            )
            with stream:
                return self._collect(stream, deadline)
        except CleanupError:
            raise
        except Exception:
            # API errors can quote the request, which holds the transcript.
            raise CleanupError(FAILED) from None

    def _collect(self, stream, deadline: float) -> str:
        """Keep only the answer; reasoning arrives separately and is dropped."""
        parts, size, finished = [], 0, None
        for chunk in stream:
            if self._cancelled:
                raise CleanupError("Cancelled.")
            if time.monotonic() > deadline:
                raise CleanupError("Timed out.")
            if not chunk.choices:
                continue
            choice = chunk.choices[0]
            finished = choice.finish_reason or finished
            if content := choice.delta.content:
                parts.append(content)
                size += len(content)
                if size > MAX_OUTPUT_CHARS:
                    raise CleanupError("Cleanup response was too large.")
        if finished != "stop":
            raise CleanupError("Cleanup did not finish; original text was kept.")
        return validated_text("".join(parts))

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            client, self._client = self._client, None
        if client is not None:
            client.close()
