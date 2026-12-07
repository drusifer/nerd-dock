"""The dictated text kept for copying."""

import unittest
from unittest.mock import patch

from nerd_dock.transcript import Transcript


class TestTranscript(unittest.TestCase):
    def test_passages_join_and_one_can_be_replaced(self) -> None:
        transcript, first, second = Transcript(), object(), object()
        transcript.add(first, "helo ")
        transcript.add(first, "there ")
        transcript.add(second, "bye ")
        transcript.replace(first, "Hello there. ")
        self.assertEqual(transcript.text, "Hello there. bye ")
        transcript.clear()
        transcript.replace(first, "gone")
        self.assertEqual(transcript.text, "")

    def test_oldest_passages_are_dropped_first(self) -> None:
        transcript = Transcript()
        with patch("nerd_dock.transcript.MAX_CHARS", 8):
            for words in ("one ", "two ", "three "):
                transcript.add(object(), words)
        self.assertEqual(transcript.text, "three ")
