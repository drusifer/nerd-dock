"""Which speech server and key are used. Only temporary files are read."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sayso import server_config

OWN_URL = "https://speech.example:8001"


class TestServer(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.own = Path(folder.name) / "own.env"
        self.legacy = Path(folder.name) / "legacy.env"

    def load(self, own: str | None = None, legacy: str | None = None):
        for file, text in ((self.own, own), (self.legacy, legacy)):
            if text is not None:
                file.write_text(text)
        return server_config.load(str(self.own), str(self.legacy))

    def test_own_file_gives_server_and_key(self) -> None:
        server = self.load(f"STT_SERVER_URL={OWN_URL}\nSTT_API_KEY=mine\n")
        self.assertEqual((server.url, server.api_key), (OWN_URL, "mine"))
        self.assertIsNone(server.problem)

    def test_legacy_file_alone_keeps_the_old_setup(self) -> None:
        server = self.load(legacy="STT_API_KEY=old\n")
        self.assertEqual(server.url, server_config.LEGACY_URL)
        self.assertEqual((server.api_key, server.problem), ("old", None))

    def test_no_files_means_no_built_in_server(self) -> None:
        server = self.load()
        self.assertEqual((server.url, server.api_key), ("", None))
        for word in ("STT_SERVER_URL", "STT_API_KEY", str(self.own)):
            self.assertIn(word, server.problem)
        self.assertNotIn("pi-patch", server.problem)

    def test_only_the_missing_setting_is_named(self) -> None:
        server = self.load(f"STT_SERVER_URL={OWN_URL}\n")
        self.assertIn("STT_API_KEY", server.problem)
        self.assertNotIn("STT_SERVER_URL", server.problem)

    def test_legacy_key_is_never_sent_to_another_server(self) -> None:
        server = self.load(f"STT_SERVER_URL={OWN_URL}\n", "STT_API_KEY=old\n")
        self.assertIsNone(server.api_key)
        self.assertIn("STT_API_KEY", server.problem)

    def test_own_key_with_legacy_server(self) -> None:
        server = self.load("STT_API_KEY=mine\n", "STT_API_KEY=old\n")
        self.assertEqual(
            (server.url, server.api_key), (server_config.LEGACY_URL, "mine")
        )

    def test_unusable_address_is_an_error_that_does_not_repeat_it(self) -> None:
        for url in (
            "speech.example:8001",
            "ftp://speech.example",
            "http:///path",
            "http://user:secret@speech.example",
            "http://speech.example:port",
            "http://[bad",
        ):
            with self.subTest(url=url):
                server = self.load(f"STT_SERVER_URL={url}\nSTT_API_KEY=mine\n")
                self.assertIn("STT_SERVER_URL", server.problem)
                self.assertNotIn(url, server.problem)
                self.assertEqual(server.url, "")

    def test_default_paths_are_read_when_called(self) -> None:
        self.own.write_text(f"STT_SERVER_URL={OWN_URL}\nSTT_API_KEY=k\n")
        with patch.object(server_config, "CONFIG_FILE", str(self.own)):
            self.assertEqual(server_config.load().url, OWN_URL)
