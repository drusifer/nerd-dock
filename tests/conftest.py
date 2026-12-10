"""Tests use the built-in rules, never the owner's edited copy."""

import pytest


@pytest.fixture(autouse=True)
def no_owner_server(monkeypatch, tmp_path):
    """Tests never read the owner's server address or key."""
    for name in ("CONFIG_FILE", "LEGACY_FILE"):
        target = str(tmp_path / f"{name}.env")
        monkeypatch.setattr(f"sayso.server_config.{name}", target)


@pytest.fixture(autouse=True)
def no_owner_config_copy(monkeypatch, tmp_path):
    """Starting the app in a test never copies the owner's old settings."""
    monkeypatch.setattr("sayso.former_name.config_roots", lambda: [tmp_path / "cfg"])


@pytest.fixture(autouse=True)
def no_owner_rules(monkeypatch, tmp_path):
    monkeypatch.setattr("sayso.rules_file.RULES_FILE", str(tmp_path / "rules.txt"))
