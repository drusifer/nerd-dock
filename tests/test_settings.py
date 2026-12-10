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

from sayso import model_names, names, rules_file, server_config
from sayso.cleanup import CleanupError, instructions
from sayso.rubric import RULES
from sayso.settings_window import SettingsWindow


class Files(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.rules = Path(directory.name) / "rules.txt"
        self.names = Path(directory.name) / "names.txt"
        for target, path in (
            ("sayso.rules_file.RULES_FILE", self.rules),
            ("sayso.names.NAMES_FILE", self.names),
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

    def test_shows_the_server_and_models_in_use_and_saves_only_edits(self):
        server_file = Path(server_config.CONFIG_FILE)  # temporary: see conftest
        models_file = Path(model_names.MODELS_FILE)
        Path(server_config.LEGACY_FILE).write_text("STT_API_KEY=old\n")
        window = self.open()
        url = window.server.entries["STT_SERVER_URL"]
        key = window.server.entries["STT_API_KEY"]
        self.assertEqual(url.get_text(), server_config.LEGACY_URL)
        self.assertIsInstance(key, Gtk.PasswordEntry)
        self.assertEqual(key.get_text(), "old")
        for provider, (_variable, built_in) in model_names.DEFAULTS.items():
            self.assertEqual(window.models.entries[provider].get_text(), built_in)
        window.save()
        self.assertFalse(server_file.exists())
        self.assertFalse(models_file.exists())

        window = self.open()
        window.server.entries["STT_SERVER_URL"].set_text("https://speech.example")
        window.models.entries["Claude"].set_text("opus")
        window.save()
        self.assertEqual(
            server_file.read_text(), "STT_SERVER_URL=https://speech.example\n"
        )
        self.assertEqual(models_file.read_text(), "CLAUDE_MODEL=opus\n")

    def test_a_refused_value_is_reported_without_repeating_it(self):
        window = self.open()
        window.server.entries["STT_API_KEY"].set_text("top secret")
        window.save()
        self.assertIn("API key", window.message.get_label())
        self.assertNotIn("top secret", window.message.get_label())
        self.assertFalse(Path(server_config.CONFIG_FILE).exists())

    def test_a_refused_save_writes_nothing_at_all(self):
        window = self.open()
        window.server.entries["STT_SERVER_URL"].set_text("https://speech.example")
        window.models.entries["Claude"].set_text("two words")
        window.save()
        self.assertIn("Claude", window.message.get_label())
        # Closing the window discards the edits, so none may be on disk already.
        self.assertFalse(Path(server_config.CONFIG_FILE).exists())

    def test_too_long_names_leave_every_other_file_unwritten(self):
        window = self.open()
        window.server.entries["STT_API_KEY"].set_text("new")
        window.rules.get_buffer().set_text("Only fix typos.")
        window.names.get_buffer().set_text("x" * (names.MAX_CHARS + 1))
        window.save()
        self.assertIn("Names and terms", window.message.get_label())
        self.assertFalse(Path(server_config.CONFIG_FILE).exists())
        self.assertFalse(self.rules.exists())

    def test_an_unusable_address_in_the_file_is_not_silently_hidden(self):
        server_file = Path(server_config.CONFIG_FILE)
        server_file.write_text("STT_SERVER_URL=speech.example:8001\n")
        window = self.open()
        shown = window.server.entries["STT_SERVER_URL"].get_text()
        self.assertTrue(
            shown == "speech.example:8001"
            or "saved server address cannot be used" in window.message.get_label(),
            f"Address box {shown!r}, message {window.message.get_label()!r}",
        )
        window.save()
        self.assertEqual(
            server_file.read_text(), "STT_SERVER_URL=speech.example:8001\n"
        )

    def test_unreadable_server_and_model_files_are_locked(self):
        files = [Path(server_config.CONFIG_FILE), Path(model_names.MODELS_FILE)]
        for file in files:
            file.write_bytes(b"\xff\xfe")
        window = self.open()
        self.assertIn("not UTF-8", window.message.get_label())
        window.server.entries["STT_API_KEY"].set_text("new")
        window.models.entries["Claude"].set_text("opus")
        window.save()
        for file in files:
            self.assertEqual(file.read_bytes(), b"\xff\xfe")
