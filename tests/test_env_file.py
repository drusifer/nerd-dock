"""``NAME=value`` settings files, in temporary directories."""

import tempfile
import unittest
from pathlib import Path

from sayso.env_file import read_value


class TestReadValue(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "stt.env"

    def test_reads_a_value_with_export_and_quotes(self) -> None:
        self.file.write_text("# note\nexport STT_API_KEY='abc'\nOTHER=x\n")
        self.assertEqual(read_value(str(self.file), "STT_API_KEY"), "abc")
        self.assertEqual(read_value(str(self.file), "OTHER"), "x")

    def test_missing_file_name_or_value_is_none(self) -> None:
        self.assertIsNone(read_value(str(self.file), "EMPTY"))  # no file yet
        self.file.write_text('EMPTY=\nQUOTED=""\n')
        for name in ("EMPTY", "QUOTED", "ABSENT"):
            self.assertIsNone(read_value(str(self.file), name))

    def test_a_file_that_is_not_text_is_none(self) -> None:
        self.file.write_bytes(b"\xff\xfe\x00")
        self.assertIsNone(read_value(str(self.file), "STT_API_KEY"))
