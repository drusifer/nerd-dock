"""System click sound and bounded playback, without actual audio."""

import subprocess
import threading
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from nerd_dock.sounds import CLEANUP, CLOSED, FAILED, READY, Sounds
from nerd_dock.sounds import _first_file as real_first_file

START = "/fake/network-connectivity-established.oga"


def setUpModule():
    patcher = patch(
        "nerd_dock.sounds._first_file",
        side_effect=lambda paths: f"/fake/{paths[0].name}",
    )
    patcher.start()
    unittest.addModuleCleanup(patcher.stop)


class TestSystemSounds(unittest.TestCase):
    def test_first_existing_system_file_is_used(self):
        missing = Path("/nonexistent/click.ogg")
        self.assertEqual(real_first_file((missing, Path(__file__))), __file__)
        self.assertIsNone(real_first_file((missing,)))

    def test_each_status_has_its_own_sound(self):
        with patch("nerd_dock.sounds.shutil.which", return_value=None):
            paths = Sounds()._paths
        self.assertEqual(len({paths[c] for c in (READY, CLOSED, CLEANUP, FAILED)}), 4)
        self.assertEqual(paths[READY], START)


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
                self.assertLessEqual(len(sounds._queue), 4)
                sounds.close()
                process.kill.assert_called_once()
                self.assertFalse(sounds._worker.is_alive())
                sounds.play(READY)
                self.assertEqual(popen.call_count, 1)
                command = popen.call_args.args[0]
                self.assertEqual(command[0], "/fake/paplay")
                self.assertEqual(command[1:], ["--volume=65536", START])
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

    def test_one_failed_cue_does_not_silence_the_next(self):
        second = threading.Event()
        processes = [MagicMock(returncode=1), MagicMock(returncode=0)]

        def spawn(*_args, **_kwargs):
            process = processes.pop(0)
            if not processes:
                second.set()
            return process

        with (
            patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"),
            patch("nerd_dock.sounds.subprocess.Popen", side_effect=spawn),
        ):
            sounds = Sounds()
            try:
                sounds.play(READY)
                sounds.play(CLOSED)
                self.assertTrue(second.wait(1))
            finally:
                sounds.close()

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

    def test_missing_system_click_is_silent(self):
        with (
            patch("nerd_dock.sounds.shutil.which", return_value="/fake/paplay"),
            patch("nerd_dock.sounds._first_file", return_value=None),
            patch("nerd_dock.sounds.subprocess.Popen") as popen,
        ):
            sounds = Sounds()
            sounds.play(READY)
            sounds.close()
            popen.assert_not_called()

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
