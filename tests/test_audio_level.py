"""Microphone loudness scale."""

import unittest

from nerd_dock.audio_level import level


class TestLevel(unittest.TestCase):
    def test_silence_quiet_and_loud(self):
        self.assertEqual(level([]), 0.0)
        self.assertEqual(level([0.0] * 8), 0.0)
        self.assertLess(level([0.002] * 8), 0.28)
        self.assertGreater(level([0.1] * 8), 0.52)
        self.assertEqual(level([1.0] * 8), 1.0)
