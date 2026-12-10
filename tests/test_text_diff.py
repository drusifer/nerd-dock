"""Character-level changes between dictated and cleaned text."""

import unittest

from sayso.text_diff import changes


class TestChanges(unittest.TestCase):
    def test_marks_only_the_changed_characters(self):
        self.assertEqual(
            changes("hello world ", "Hello world."),
            (("-", "h"), ("+", "H"), (" ", "ello world"), ("+", ".")),
        )

    def test_identical_text_has_no_changes(self):
        self.assertEqual(changes("Hello. ", "Hello."), ())
