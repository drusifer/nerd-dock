"""The latest dictation, kept for copying. Memory only; no GTK."""


class Transcript:
    """Its words as they arrive, replaceable by the cleaned version."""

    def __init__(self) -> None:
        self.text = ""

    def add(self, words: str) -> None:
        self.text += words

    def replace(self, text: str) -> None:
        """Does nothing while empty: cleanup never adds words that were left out."""
        if self.text:
            self.text = text

    def clear(self) -> None:
        self.text = ""
