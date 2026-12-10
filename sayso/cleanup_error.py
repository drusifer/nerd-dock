"""The error every cleanup step raises; its message is shown on the status line."""


class CleanupError(Exception):
    """A user-visible reason without transcript text or CLI diagnostics."""
