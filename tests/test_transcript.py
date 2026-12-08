"""The dictated text kept for copying."""

import unittest

from nerd_dock.transcript import Transcript


class TestTranscript(unittest.TestCase):
    def test_words_join_and_can_be_replaced(self) -> None:
        transcript = Transcript()
        transcript.add("helo ")
        transcript.add("there ")
        transcript.replace("Hello there. ")
        self.assertEqual(transcript.text, "Hello there. ")

    def test_replace_does_not_fill_an_empty_box(self) -> None:
        """Words from a private field were never added, nor may their cleanup be."""
        transcript = Transcript()
        transcript.replace("secret")
        self.assertEqual(transcript.text, "")
        transcript.add("old ")
        transcript.clear()
        transcript.replace("gone")
        self.assertEqual(transcript.text, "")
