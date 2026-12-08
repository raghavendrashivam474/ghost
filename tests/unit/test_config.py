"""Unit tests for configuration management (G00-02)."""

import pytest
from pydantic import SecretStr, ValidationError

from ghost.config.settings import Settings, reload_settings


@pytest.mark.unit
def test_default_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify default field definitions when no environment overrides exist."""
    monkeypatch.delenv("GHOST_DATABASE_URL", raising=False)
    monkeypatch.delenv("GHOST_ENV", raising=False)
    settings = Settings()
    assert settings.ghost_env == "development"
    assert settings.ghost_log_level in ("INFO", "DEBUG")
    assert settings.ghost_database_url == "sqlite:///./ghost.db"
    assert settings.ghost_rushdb_url == "http://localhost:7687"
    assert settings.ghost_docker_enabled is True
    assert settings.ghost_docker_network_disabled is True


@pytest.mark.unit
def test_database_path_helper() -> None:
    """Verify get_sqlite_path correctly parses sqlite URLs and paths."""
    s1 = Settings(ghost_database_url="sqlite:///./data/custom.db")
    assert s1.get_sqlite_path() == "./data/custom.db"

    s2 = Settings(ghost_database_url=":memory:")
    assert s2.get_sqlite_path() == ":memory:"


@pytest.mark.unit
def test_invalid_database_url() -> None:
    """Verify invalid database protocol raises validation error."""
    with pytest.raises(ValidationError):
        Settings(ghost_database_url="postgresql://localhost:5432/ghost")


@pytest.mark.unit
def test_secret_masking() -> None:
    """Verify sensitive keys are not exposed in standard string representations."""
    settings = Settings(ghost_api_key=SecretStr("sk-secret-12345"))
    assert "sk-secret-12345" not in str(settings)
    assert settings.ghost_api_key.get_secret_value() == "sk-secret-12345"


@pytest.mark.unit
def test_environment_override(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify environment variables properly override defaults."""
    monkeypatch.setenv("GHOST_ENV", "production")
    monkeypatch.setenv("GHOST_LOG_LEVEL", "WARNING")
    monkeypatch.setenv("GHOST_RUSHDB_TIMEOUT_SECONDS", "10.5")

    settings = reload_settings()
    assert settings.ghost_env == "production"
    assert settings.ghost_log_level == "WARNING"
    assert settings.ghost_rushdb_timeout_seconds == 10.5
