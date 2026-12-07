"""What has been dictated since Nerd-Dock started. Memory only; no GTK."""

MAX_CHARS = 100_000  # the oldest passages go first


class Transcript:
    """Passages in order, each replaceable by its cleaned version."""

    def __init__(self) -> None:
        self._passages: list[list] = []  # [key, text]

    @property
    def text(self) -> str:
        return "".join(text for _key, text in self._passages)

    def add(self, key: object, words: str) -> None:
        if self._passages and self._passages[-1][0] is key:
            self._passages[-1][1] += words
        else:
            self._passages.append([key, words])
        while len(self._passages) > 1 and len(self.text) > MAX_CHARS:
            del self._passages[0]

    def replace(self, key: object, text: str) -> None:
        """Does nothing for a passage that is no longer kept."""
        for passage in self._passages:
            if passage[0] is key:
                passage[1] = text

    def remove(self, key: object) -> None:
        self._passages = [p for p in self._passages if p[0] is not key]

    def clear(self) -> None:
        self._passages.clear()
