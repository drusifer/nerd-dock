"""The owner's list of names and terms that speech recognition tends to mishear.

Read for every request, so an edit applies to the next dictation. The list is sent
to the cleanup models with the transcript. A list that cannot be sent whole is an
error: cleanup stops rather than run without some or all of the owner's names.
"""

import logging

from sayso.cleanup_error import CleanupError
from sayso.text_file import read_limited, write_private

logger = logging.getLogger("sayso.names")

NAMES_FILE = "~/.config/sayso/names.txt"
MAX_CHARS = 4000
BUILT_IN = """\
# Names and terms to spell correctly, one per line. Edits apply to the next dictation.
Gemini (a model; often heard as Jiminy)
Claude (a model; often heard as cloud or Claud)
Inkling (a model; often heard as ink link)
Codex (a model; often heard as code x)
Jev (a decision model; often heard as Kev, jab or Jeff)
SaySo (this app; often heard as say so)
"""  # until there is a file


def _rejected(reason: str) -> CleanupError:
    message = f"{NAMES_FILE} {reason}. Original text kept."
    logger.error(message)
    return CleanupError(message)


def read_names_text() -> str:
    """The file as written, for editing. No file, the built-in list."""
    content = read_limited(NAMES_FILE, MAX_CHARS, _rejected)
    return BUILT_IN if content is None else content


def check_names(text: str) -> None:
    if len(text) > MAX_CHARS:
        raise ValueError(f"Names and terms are limited to {MAX_CHARS} characters.")


def save_names_text(text: str) -> None:
    check_names(text)
    write_private(NAMES_FILE, text)


def known_names() -> list[str]:
    """One per line; blank lines and # comments are skipped."""
    content = read_names_text()
    lines = (line.strip() for line in content.splitlines())
    return [line for line in lines if line and not line.startswith("#")]
