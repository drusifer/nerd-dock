"""Which model each provider is asked for: the built-in one, or the owner's.

``MODELS_FILE`` holds only the changed ones. It is read for every request, so a
change applies to the next one.
"""

import re

from sayso.env_file import read_value, write_values

MODELS_FILE = "~/.config/sayso/models.env"
# provider: (name in the file, built-in model)
DEFAULTS = {
    "Gemini": ("GEMINI_MODEL", "gemini-4-hydrogen-low"),  # ends in the thinking level
    # Fastest measured on this setup (2026-12-03): Sonnet beat Haiku.
    "Claude": ("CLAUDE_MODEL", "sonnet"),
    "Codex": ("CODEX_MODEL", "gpt-6-luna"),
    "Inkling": ("INKLING_MODEL", "thinkingmachines/Inkling-2-Small"),
    "Jev": ("JEV_MODEL", "jev-latest"),
}
# One word that cannot be taken for an option: Claude's goes on a command line.
_PLAIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@\[\]-]*")


def current(provider: str) -> str:
    variable, built_in = DEFAULTS[provider]
    name = read_value(MODELS_FILE, variable)
    return name if name and _PLAIN.fullmatch(name) else built_in


def check(changes: dict[str, str]) -> dict[str, str]:
    """The values to write for provider: model changes; ValueError if one is unfit.

    Blank or the built-in model means the line is removed.
    """
    values = {}
    for provider, name in changes.items():
        variable, built_in = DEFAULTS[provider]
        name = name.strip()
        if name and not _PLAIN.fullmatch(name):
            raise ValueError(
                f"The {provider} model name cannot have spaces or quotes, or start "
                "with '-'."
            )
        values[variable] = "" if name == built_in else name
    return values


def save(changes: dict[str, str]) -> None:
    if values := check(changes):
        write_values(MODELS_FILE, values)
