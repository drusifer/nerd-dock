"""The characters cleanup removed and added, for showing them inline."""

import difflib

SAME, REMOVED, ADDED = " ", "-", "+"

Segments = tuple[tuple[str, str], ...]


def changes(original: str, cleaned: str) -> Segments:
    """(kind, text) runs in reading order; empty if nothing differs."""
    before, after = original.strip(), cleaned.strip()
    if before == after:
        return ()
    segments: list[tuple[str, str]] = []
    # autojunk would ignore common letters in long dictation and blur the result.
    matcher = difflib.SequenceMatcher(None, before, after, autojunk=False)
    for operation, i, j, k, end in matcher.get_opcodes():
        if operation == "equal":
            segments.append((SAME, before[i:j]))
            continue
        if j > i:
            segments.append((REMOVED, before[i:j]))
        if end > k:
            segments.append((ADDED, after[k:end]))
    return tuple(segments)


def cleaned_text(segments: Segments) -> str:
    """The cleaned side of the changes, for copying."""
    return "".join(text for kind, text in segments if kind != REMOVED)
