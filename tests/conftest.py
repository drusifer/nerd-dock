"""Tests use the built-in rules, never the owner's edited copy."""

import pytest


@pytest.fixture(autouse=True)
def no_owner_rules(monkeypatch, tmp_path):
    monkeypatch.setattr("nerd_dock.rules_file.RULES_FILE", str(tmp_path / "rules.txt"))
