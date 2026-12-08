import pytest

import app.config as config


def test_valid_configuration(monkeypatch):
    monkeypatch.setattr(
        config, "GITHUB_API_BASE", "https://api.github.com"
    )
    monkeypatch.setattr(
        config, "DATABASE_PATH", "./data/issues.db"
    )

    config.validate_config()


def test_invalid_github_api_url(monkeypatch):
    monkeypatch.setattr(
        config, "GITHUB_API_BASE", "invalid-url"
    )

    with pytest.raises(ValueError, match="valid HTTP or HTTPS URL"):
        config.validate_config()


def test_empty_database_path(monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", "")

    with pytest.raises(ValueError, match="DATABASE_PATH cannot be empty"):
        config.validate_config()
