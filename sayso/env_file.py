"""``NAME=value`` lines in the owner's settings and key files."""

import logging
import os

from sayso.text_file import read_limited, write_private

logger = logging.getLogger("sayso.env_file")

MAX_CHARS = 20_000


def _parse(line: str) -> tuple[str, str]:
    name, _, value = line.strip().removeprefix("export ").partition("=")
    return name, value


def read_text(path: str) -> str:
    """The whole file, empty if there is none; ValueError if it cannot be used."""
    return (
        read_limited(path, MAX_CHARS, lambda reason: ValueError(f"{path} {reason}."))
        or ""
    )


def write_values(path: str, values: dict[str, str]) -> None:
    """Sets each ``name=value`` line and keeps the others; empty removes the line.

    A file that cannot be read is never replaced.
    """
    lines = [
        line for line in read_text(path).splitlines() if _parse(line)[0] not in values
    ]
    lines += [f"{name}={value}" for name, value in values.items() if value]
    write_private(path, "".join(f"{line}\n" for line in lines))


def read_value(path: str, name: str) -> str | None:
    """The value of the file's ``<name>=...`` line, or None.

    A leading ``export`` and surrounding quotes are dropped.
    """
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            for line in f:
                found, value = _parse(line)
                if found == name and value:
                    return value.strip("'\"") or None
    except (OSError, UnicodeError) as e:
        # The type only: a decoding error carries the file's bytes.
        logger.debug("%s not read: %s", path, type(e).__name__)
    return None
