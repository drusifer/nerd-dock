"""``sayso setup`` into temporary directories, with gsettings and D-Bus faked."""

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from sayso import desktop_setup, shortcut
from tests.test_shortcut import FakeSettings

SERVICE = "dbus-1/services/io.github.drusifer.SaySo.service"
DESKTOP = "applications/io.github.drusifer.SaySo.desktop"
ICON = "icons/hicolor/scalable/apps/io.github.drusifer.SaySo.svg"


class TestSetup(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.share = self.folder / "share"
        self.exe = self._executable("bin")

    def _executable(self, folder: str) -> str:
        path = self.folder / folder / "sayso"
        path.parent.mkdir()
        path.write_text("#!/bin/sh\n")
        return str(path)

    def run_setup(self, exe: str | None, settings=None, reload=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = desktop_setup.run(
                data_home=self.share,
                executable=exe,
                gsettings=settings or FakeSettings(),
                reload=reload or MagicMock(),
            )
        return status, out.getvalue()

    def test_installs_the_files_for_the_installed_executable(self) -> None:
        settings, reload = FakeSettings(), MagicMock()
        status, out = self.run_setup(self.exe, settings, reload)
        self.assertEqual(status, 0)
        service = (self.share / SERVICE).read_text()
        self.assertIn(f"Exec={self.exe} --gapplication-service\n", service)
        self.assertIn(f"Exec={self.exe}\n", (self.share / DESKTOP).read_text())
        self.assertTrue((self.share / ICON).read_text().startswith("<svg"))
        self.assertNotIn("@EXEC@", service)
        reload.assert_called_once_with()
        self.assertEqual(settings.read(shortcut.OUR_PATH, "binding"), "<Super>z")
        for part in (SERVICE, DESKTOP, ICON, "other custom shortcut", "/opt/other.sh"):
            self.assertIn(part, out)

    def test_running_it_again_is_harmless(self) -> None:
        settings = FakeSettings()
        self.assertEqual(self.run_setup(self.exe, settings)[0], 0)
        self.assertEqual(self.run_setup(self.exe, settings)[0], 0)

    def test_a_path_with_a_space_is_quoted(self) -> None:
        exe = self._executable("my bin")
        self.assertEqual(self.run_setup(exe)[0], 0)
        self.assertIn(f'Exec="{exe}"\n', (self.share / DESKTOP).read_text())

    def test_a_path_that_cannot_be_written_in_exec_is_refused(self) -> None:
        self.assertEqual(self.run_setup('/a/"b/sayso')[0], 1)
        self.assertFalse(self.share.exists())

    def test_without_an_executable_nothing_is_written(self) -> None:
        with patch.object(desktop_setup, "installed_executable", lambda: None):
            status, out = self.run_setup(None)
        self.assertEqual(status, 1)
        self.assertFalse(self.share.exists())
        self.assertIn("pipx install", out)

    def test_a_shortcut_failure_is_reported(self) -> None:
        broken = MagicMock(side_effect=subprocess.CalledProcessError(1, "gsettings"))
        status, out = self.run_setup(self.exe, broken)
        self.assertEqual(status, 1)
        self.assertIn("Super+Z was not bound", out)

    def test_executable_is_the_command_that_was_run(self) -> None:
        with patch("shutil.which", return_value="/elsewhere/sayso"):
            self.assertEqual(desktop_setup.installed_executable(self.exe), self.exe)
            self.assertEqual(
                desktop_setup.installed_executable("/x/main.py"),
                "/elsewhere/sayso",
            )

    def test_the_data_files_are_part_of_the_package(self) -> None:
        self.assertIn('sayso = ["data/*"]', Path("pyproject.toml").read_text())
        for name in (DESKTOP, ICON, SERVICE):
            self.assertTrue((desktop_setup.DATA / name.rsplit("/", 1)[1]).is_file())
