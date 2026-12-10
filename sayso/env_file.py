"""``NAME=value`` lines in the owner's settings and key files."""

import logging
import os

logger = logging.getLogger("sayso.env_file")


def read_value(path: str, name: str) -> str | None:
    """The value of the file's ``<name>=...`` line, or None.

    A leading ``export`` and surrounding quotes are dropped.
    """
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            for line in f:
                found, _, value = line.strip().removeprefix("export ").partition("=")
                if found == name and value:
                    return value.strip("'\"") or None
    except (OSError, UnicodeError) as e:
        # The type only: a decoding error carries the file's bytes.
        logger.debug("%s not read: %s", path, type(e).__name__)
    return None
