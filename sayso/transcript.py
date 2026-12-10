"""The latest dictation, kept for copying. Memory only; no GTK."""


class Transcript:
    """Its words as they arrive, replaceable by the cleaned version."""

    def __init__(self) -> None:
        self.text = ""
        self.streamed = False  # True while it holds the words as spoken

    def add(self, words: str) -> None:
        self.text += words
        self.streamed = True

    def replace(self, text: str) -> None:
        """Does nothing while empty: cleanup never adds words that were left out."""
        if self.text:
            self.text = text
            self.streamed = False

    def clear(self) -> None:
        self.text = ""
        self.streamed = False
