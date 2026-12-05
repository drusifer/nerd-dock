"""The owner's list of names and terms that speech recognition tends to mishear.

Read for every request, so an edit applies to the next dictation. The list is sent
to the cleanup models with the transcript. A list that cannot be sent whole is an
error: cleanup stops rather than run without some or all of the owner's names.
"""

import logging
import os

from nerd_dock.cleanup_error import CleanupError

logger = logging.getLogger("nerd_dock.names")

NAMES_FILE = "~/.config/nerd-dock/names.txt"
MAX_CHARS = 4000


def _rejected(reason: str) -> CleanupError:
    message = f"{NAMES_FILE} {reason}. Original text kept."
    logger.error(message)
    return CleanupError(message)


def known_names() -> list[str]:
    """One per line; blank lines and # comments are skipped. No file, no names."""
    try:
        with open(os.path.expanduser(NAMES_FILE), encoding="utf-8") as file:
            content = file.read(MAX_CHARS + 1)
    except FileNotFoundError:
        return []
    except UnicodeError:
        raise _rejected("is not UTF-8 text") from None
    except OSError as error:
        raise _rejected(f"cannot be read ({type(error).__name__})") from None
    if len(content) > MAX_CHARS:
        raise _rejected(f"is over {MAX_CHARS} characters; shorten it")
    lines = (line.strip() for line in content.splitlines())
    return [line for line in lines if line and not line.startswith("#")]
