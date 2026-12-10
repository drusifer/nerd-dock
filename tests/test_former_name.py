"""What is left from when the app was Nerd-Dock. Temporary directories only."""

import contextlib
import io
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from sayso import desktop_setup, former_name, shortcut
from tests.test_shortcut import FakeSettings

OLD_FILES = (
    "applications/io.github.drusifer.NerdDock.desktop",
    "icons/hicolor/scalable/apps/io.github.drusifer.NerdDock.svg",
    "dbus-1/services/io.github.drusifer.NerdDock.service",
)
OLD_SHORTCUT = (
    "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/nerd-dock/"
)


def mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


class TempDir(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, name: str, text: str = "x", file_mode: int = 0o644) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        path.chmod(file_mode)
        return path


class TestCopyConfig(TempDir):
    def setUp(self) -> None:
        super().setUp()
        self.old = self.root / "nerd-dock"
        self.new = self.root / "sayso"

    def copy(self) -> None:
        former_name.copy_config([self.root])

    def test_copies_with_modes_and_keeps_the_old_one(self) -> None:
        self.write("nerd-dock/stt.env", "STT_API_KEY=k\n", 0o600)
        self.write("nerd-dock/names.txt", "IBus\n")
        self.old.chmod(0o700)
        self.copy()
        self.assertEqual((self.new / "stt.env").read_text(), "STT_API_KEY=k\n")
        self.assertEqual(mode(self.new / "stt.env"), 0o600)
        self.assertEqual(mode(self.new), 0o700)
        self.assertEqual((self.old / "stt.env").read_text(), "STT_API_KEY=k\n")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()),
                         ["nerd-dock", "sayso"])  # fmt: skip

    def test_an_existing_new_directory_is_left_alone(self) -> None:
        self.write("nerd-dock/stt.env", "old")
        self.write("sayso/talk-mode", "hold")
        self.copy()
        self.assertEqual([p.name for p in self.new.iterdir()], ["talk-mode"])

    def test_nothing_to_copy_creates_nothing(self) -> None:
        self.copy()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_a_failed_copy_leaves_no_half_copy_so_it_is_tried_again(self) -> None:
        self.write("nerd-dock/stt.env")
        with patch("shutil.copytree", side_effect=OSError("disk full")):
            self.copy()  # does not stop the app
        self.assertEqual([p.name for p in self.root.iterdir()], ["nerd-dock"])


class TestRemoveOldInstall(TempDir):
    def test_removes_only_the_three_old_files(self) -> None:
        old = [self.write(name) for name in OLD_FILES]
        kept = [
            self.write("applications/io.github.drusifer.NerdDock.Other.desktop"),
            self.write("applications/other.desktop"),
        ]
        self.assertEqual(sorted(former_name.remove_files(self.root)), sorted(old))
        self.assertEqual([p.exists() for p in old], [False] * 3)
        self.assertEqual([p.exists() for p in kept], [True] * 2)
        self.assertEqual(former_name.remove_files(self.root), [])

    def test_setup_removes_them_and_says_how_to_uninstall(self) -> None:
        share = self.root / "share"
        old = [self.write(f"share/{name}") for name in OLD_FILES]
        exe = self.write("bin/sayso")
        settings = FakeSettings()
        item = f"{shortcut.ITEM_SCHEMA}:{OLD_SHORTCUT}"
        settings("set", item, "binding", repr(""))  # hold mode had taken the key
        settings(
            "set", shortcut.LIST_SCHEMA, "custom-keybindings", repr([OLD_SHORTCUT])
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = desktop_setup.run(share, str(exe), settings, MagicMock())
        self.assertEqual(status, 0)
        self.assertEqual([p.exists() for p in old], [False] * 3)
        for part in (*map(str, old), "pipx uninstall nerd-dock", "Nerd-Dock shortcut"):
            self.assertIn(part, out.getvalue())
        self.assertEqual([k for k in settings.values if k[0] == item], [])
        self.assertEqual(
            settings.values[(shortcut.LIST_SCHEMA, "custom-keybindings")],
            repr([shortcut.OUR_PATH]),
        )
        self.assertEqual(settings.read(shortcut.OUR_PATH, "binding"), "<Super>z")

    def test_setup_without_an_old_install_does_not_mention_it(self) -> None:
        exe = self.write("bin/sayso")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            desktop_setup.run(
                self.root / "share", str(exe), FakeSettings(), MagicMock()
            )
        self.assertNotIn("nerd-dock", out.getvalue().replace(str(self.root), ""))
