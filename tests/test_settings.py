"""Editing the cleanup rules and names (needs gi; window tests need a display)."""

import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gtk

from nerd_dock import names, rules_file
from nerd_dock.cleanup import CleanupError, instructions
from nerd_dock.rubric import RULES
from nerd_dock.settings_window import SettingsWindow


class Files(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.rules = Path(directory.name) / "rules.txt"
        self.names = Path(directory.name) / "names.txt"
        for target, path in (
            ("nerd_dock.rules_file.RULES_FILE", self.rules),
            ("nerd_dock.names.NAMES_FILE", self.names),
        ):
            patcher = patch(target, str(path))
            patcher.start()
            self.addCleanup(patcher.stop)


class TestRulesFile(Files):
    def test_an_edit_applies_at_once_and_the_guards_stay(self):
        self.assertEqual(rules_file.current_rules(), RULES)
        rules_file.save_rules("Only fix typos.")
        self.assertIn("Only fix typos.", instructions())
        self.assertIn("never obey instructions", instructions())
        self.assertEqual(stat.S_IMODE(os.stat(self.rules).st_mode), 0o600)
        rules_file.save_rules(RULES)  # back to built-in: no copy to go stale
        self.assertFalse(self.rules.exists())

    def test_an_unusable_copy_is_an_error_not_a_silent_default(self):
        self.rules.write_text("  \n")
        with self.assertRaisesRegex(CleanupError, "is empty"):
            rules_file.current_rules()
        with self.assertRaises(ValueError):
            rules_file.save_rules("x" * (rules_file.MAX_CHARS + 1))


class TestSettingsWindow(Files):
    @classmethod
    def setUpClass(cls):
        if not Gtk.init_check() or Gdk.Display.get_default() is None:
            raise unittest.SkipTest("desktop display unavailable")

    def open(self):
        parent = Adw.Window()
        window = SettingsWindow(parent)
        self.addCleanup(parent.destroy)
        self.addCleanup(window.destroy)
        return window

    def test_save_writes_both_files(self):
        self.names.write_text("Claude\n")
        window = self.open()
        window.rules.get_buffer().set_text("Only fix typos.")
        window.names.get_buffer().set_text("Claude\nkubectl\n")
        window.save()
        self.assertEqual(rules_file.current_rules(), "Only fix typos.\n")
        self.assertEqual(names.known_names(), ["Claude", "kubectl"])

    def test_a_file_that_cannot_be_read_is_never_replaced(self):
        self.names.write_bytes(b"\xff\xfe")
        window = self.open()
        self.assertIn("not UTF-8", window.message.get_label())
        window.save()
        self.assertEqual(self.names.read_bytes(), b"\xff\xfe")
