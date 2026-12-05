"""Reading the system's default microphone name."""

import subprocess
import unittest

from nerd_dock.mic_name import MicName, default_mic

SOURCES = """Source #1
\tName: webcam
\tDescription: Webcam Stereo
Source #2
\tName: headset
\tDescription: Headset Mono
"""


class TestMicName(unittest.TestCase):
    def test_describes_the_default_source(self):
        def pactl(*arguments):
            return "headset\n" if arguments[0] == "get-default-source" else SOURCES

        self.assertEqual(default_mic(pactl), "Headset Mono")

    def test_failure_is_empty_and_lookup_runs_in_background(self):
        def broken(*_arguments):
            raise subprocess.TimeoutExpired("pactl", 3)

        self.assertEqual(default_mic(broken), "")
        mic = MicName(lambda: "Headset")
        mic.refresh()
        mic._thread.join(timeout=1)
        self.assertEqual(mic.name, "Headset")
