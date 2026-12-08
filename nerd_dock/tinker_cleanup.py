"""Inkling on Thinking Machines' Tinker, through the OpenAI Python client.

A plain chat completion: no tools are offered, so the model can only answer.
Uses the owner's own API key; transcript text is never logged.
"""

import logging
import time

from nerd_dock.cleanup import (
    MAX_INPUT_CHARS,
    MAX_OUTPUT_CHARS,
    CleanupError,
    instructions,
    request_text,
    validated_text,
)
from nerd_dock.keyed_client import KeyedClient
from nerd_dock.prompt_command import CLEANUP, PROMPT, Mode, validate_mode

BASE_URL = "https://tinker.thinkingmachines.dev/services/tinker-prod/oai/api/v1"
MODEL = "thinkingmachines/Inkling-2-Small"
# Lowest useful value measured 2026-12-04: 0.0 and "none" reasoned longer.
EFFORT = 0.1
TIMEOUT = 30.0
KEY_VAR = "TINKER_API_KEY"
FAILED = "Inkling failed. Check your Tinker key or usage limit."


class InklingCleaner(KeyedClient):
    """Keep one HTTP client; each passage is an independent request."""

    name = "Inkling"
    package = "openai"
    key_var = KEY_VAR

    def __init__(self, key_file: str, timeout: float = TIMEOUT) -> None:
        super().__init__(key_file, timeout)

    def _create(self, key: str):
        from openai import OpenAI

        client = OpenAI(
            base_url=BASE_URL,
            api_key=key,
            timeout=self.timeout,
            max_retries=0,  # a late cleanup is worse than none
        )
        # After import/init, which applies OPENAI_LOG: debug logs request bodies.
        logging.getLogger("openai").setLevel(logging.WARNING)
        return client

    def clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str:
        validate_mode(mode)
        if len(text) > MAX_INPUT_CHARS:
            raise CleanupError("Dictation is too long for cleanup; original text kept.")
        system_prompt = instructions(mode)
        user_prompt = request_text(text, context, mode)
        deadline = time.monotonic() + self.timeout
        try:
            stream = self._connect().chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                extra_body={"reasoning_effort": EFFORT},
                stream=True,
            )
            with stream:
                return self._collect(stream, deadline, mode)
        except CleanupError:
            raise
        except Exception:
            # API errors can quote the request, which holds the transcript.
            raise CleanupError(FAILED) from None

    def _collect(self, stream, deadline: float, mode: Mode) -> str:
        """Keep only the answer; reasoning arrives separately and is dropped."""
        label = "Prompt" if mode == PROMPT else "Cleanup"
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
                    raise CleanupError(f"{label} response was too large.")
        if finished != "stop":
            raise CleanupError(f"{label} did not finish; original text was kept.")
        return validated_text("".join(parts), mode)
