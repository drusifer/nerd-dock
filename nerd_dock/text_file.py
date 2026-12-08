"""Read and write the owner's settings files."""

import contextlib
import os
import tempfile
from collections.abc import Callable


def read_limited(
    path: str, max_chars: int, rejected: Callable[[str], Exception]
) -> str | None:
    """None if there is no file; raises rejected(reason) if it cannot be used whole."""
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as file:
            content = file.read(max_chars + 1)
    except FileNotFoundError:
        return None
    except UnicodeError:
        raise rejected("is not UTF-8 text") from None
    except OSError as error:
        raise rejected(f"cannot be read ({type(error).__name__})") from None
    if len(content) > max_chars:
        raise rejected(f"is over {max_chars} characters; shorten it")
    return content


def write_private(path: str, text: str) -> None:
    """Atomic: a failure leaves the old file. A symlink keeps pointing where it did."""
    target = os.path.realpath(os.path.expanduser(path))
    directory = os.path.dirname(target)
    os.makedirs(directory, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=directory, prefix=".nerd-dock-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write(text)
        os.replace(temporary, target)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
