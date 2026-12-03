"""Bundled click assets and bounded playback, without actual audio."""

import subprocess
import threading
import unittest
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

from nerd_dock import sounds as sound_module
from nerd_dock.sounds import CLEANUP, CLOSED, READY, Sounds


class TestSoundAssets(unittest.TestCase):
    def test_playback_uses_bundled_downloaded_clicks(self):
        directory = Path(sound_module.__file__).parent / "assets" / "sounds"
        with patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"):
            sounds = Sounds()
        try:
            for cue in (READY, CLOSED, CLEANUP):
                with self.subTest(cue=cue):
                    path = Path(sounds._paths[cue])
                    self.assertEqual(path.parent, directory)
                    self.assertTrue(path.name.startswith("click_"))
                    with wave.open(str(path), "rb") as audio:
                        self.assertEqual(audio.getsampwidth(), 2)
                        self.assertGreater(audio.getnframes(), 0)
                        self.assertLessEqual(
                            audio.getnframes() / audio.getframerate(), 0.2
                        )
            license_text = (directory / "LICENSE.txt").read_text()
            self.assertIn("Kenney", license_text)
            self.assertIn("CC0", license_text)
        finally:
            sounds.close()


class TestSounds(unittest.TestCase):
    def test_no_player_is_silent_and_does_not_start_a_worker(self):
        with (
            patch("nerd_dock.sounds.shutil.which", return_value=None),
            patch("nerd_dock.sounds.subprocess.Popen") as popen,
        ):
            sounds = Sounds()
            sounds.play(READY)
            sounds.play(CLOSED)
            sounds.close()
            sounds.close()
            popen.assert_not_called()

    def test_play_is_nonblocking_bounded_and_close_kills_active_playback(self):
        started = threading.Event()
        released = threading.Event()
        process = MagicMock()

        def wait(timeout=None):
            started.set()
            released.wait(2)
            return 0

        process.wait.side_effect = wait
        process.poll.side_effect = lambda: 0 if released.is_set() else None
        process.kill.side_effect = released.set
        with (
            patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"),
            patch("nerd_dock.sounds.subprocess.Popen", return_value=process) as popen,
        ):
            sounds = Sounds()
            try:
                sounds.play(READY)
                self.assertTrue(started.wait(1))
                for _ in range(1000):
                    sounds.play(READY)
                    sounds.play(CLOSED)
                    sounds.play(CLEANUP)
                self.assertEqual(popen.call_count, 1)
                self.assertLessEqual(len(sounds._queue), 3)
                sounds.close()
                process.kill.assert_called_once()
                self.assertFalse(sounds._worker.is_alive())
                sounds.play(READY)
                self.assertEqual(popen.call_count, 1)
                command = popen.call_args.args[0]
                self.assertEqual(command[0], "/fake/paplay")
                self.assertIn("--volume=65536", command)
            finally:
                released.set()
                sounds.close()

    def test_spawn_failure_is_silent_and_disables_further_cues(self):
        with (
            patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"),
            patch(
                "nerd_dock.sounds.subprocess.Popen",
                side_effect=OSError("audio unavailable"),
            ) as popen,
        ):
            sounds = Sounds()
            try:
                sounds.play(READY)
                sounds._worker.join(timeout=0.2)
                sounds.play(CLOSED)
            finally:
                sounds.close()
            self.assertEqual(popen.call_count, 1)

    def test_slow_spawn_does_not_block_play_or_close_and_late_child_is_reaped(self):
        spawn_entered = threading.Event()
        allow_spawn = threading.Event()
        played = threading.Event()
        closed = threading.Event()
        killed = threading.Event()
        process = MagicMock(returncode=0)
        process.poll.return_value = None
        process.kill.side_effect = killed.set
        process.wait.return_value = 0

        def spawn(*args, **kwargs):
            spawn_entered.set()
            allow_spawn.wait(3)
            return process

        def play(sounds):
            sounds.play(CLOSED)
            played.set()

        def close(sounds):
            sounds.close()
            closed.set()

        with (
            patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"),
            patch("nerd_dock.sounds.subprocess.Popen", side_effect=spawn),
        ):
            sounds = Sounds()
            try:
                sounds.play(READY)
                self.assertTrue(spawn_entered.wait(1))
                player = threading.Thread(target=play, args=(sounds,))
                player.start()
                self.assertTrue(played.wait(0.2), "play waited for subprocess creation")
                closer = threading.Thread(target=close, args=(sounds,))
                closer.start()
                self.assertTrue(closed.wait(1), "close waited for subprocess creation")
                allow_spawn.set()
                self.assertTrue(killed.wait(1))
                sounds._worker.join(timeout=1)
                self.assertFalse(sounds._worker.is_alive())
                process.wait.assert_called()
                process.kill.assert_called_once()
                player.join(timeout=1)
                closer.join(timeout=1)
            finally:
                allow_spawn.set()
                sounds.close()

    def test_aplay_fallback_plays_downloaded_wav(self):
        started = threading.Event()
        process = MagicMock(returncode=0)
        process.wait.return_value = 0
        process.poll.return_value = 0

        def spawn(*args, **kwargs):
            started.set()
            return process

        with (
            patch(
                "nerd_dock.sounds.shutil.which",
                side_effect=lambda name: "/fake/aplay" if name == "aplay" else None,
            ),
            patch("nerd_dock.sounds.subprocess.Popen", side_effect=spawn) as popen,
        ):
            sounds = Sounds()
            try:
                sounds.play(CLOSED)
                self.assertTrue(started.wait(1))
            finally:
                sounds.close()
            self.assertEqual(popen.call_args.args[0][:2], ["/fake/aplay", "-q"])
            self.assertTrue(popen.call_args.args[0][-1].endswith("click_002.wav"))

    def test_stalled_audio_process_is_killed_and_reaped(self):
        killed = threading.Event()
        process = MagicMock()
        process.returncode = None
        process.poll.side_effect = lambda: -9 if killed.is_set() else None
        process.kill.side_effect = killed.set
        process.wait.side_effect = [subprocess.TimeoutExpired("paplay", 2), -9, -9]
        with (
            patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"),
            patch("nerd_dock.sounds.subprocess.Popen", return_value=process),
        ):
            sounds = Sounds()
            try:
                sounds.play(READY)
                self.assertTrue(killed.wait(1))
            finally:
                sounds.close()
            process.kill.assert_called_once()
            self.assertGreaterEqual(process.wait.call_count, 2)
