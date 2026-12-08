"""The owner's list of names and terms that speech recognition tends to mishear.

Read for every request, so an edit applies to the next dictation. The list is sent
to the cleanup models with the transcript. A list that cannot be sent whole is an
error: cleanup stops rather than run without some or all of the owner's names.
"""

import logging

from nerd_dock.cleanup_error import CleanupError
from nerd_dock.text_file import read_limited, write_private

logger = logging.getLogger("nerd_dock.names")

NAMES_FILE = "~/.config/nerd-dock/names.txt"
MAX_CHARS = 4000


def _rejected(reason: str) -> CleanupError:
    message = f"{NAMES_FILE} {reason}. Original text kept."
    logger.error(message)
    return CleanupError(message)


def read_names_text() -> str:
    """The file as written, for editing. No file, no text."""
    return read_limited(NAMES_FILE, MAX_CHARS, _rejected) or ""


def save_names_text(text: str) -> None:
    if len(text) > MAX_CHARS:
        raise ValueError(f"Names and terms are limited to {MAX_CHARS} characters.")
    write_private(NAMES_FILE, text)


def known_names() -> list[str]:
    """One per line; blank lines and # comments are skipped."""
    content = read_names_text()
    lines = (line.strip() for line in content.splitlines())
    return [line for line in lines if line and not line.startswith("#")]
