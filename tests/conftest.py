"""Pytest fixtures and environment isolation."""

from collections.abc import Generator

import pytest

from ghost.config.settings import reload_settings


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> Generator[None, None, None]:
    """Ensure tests run with safe test defaults without leaking host environment."""
    monkeypatch.setenv("GHOST_ENV", "testing")
    monkeypatch.setenv("GHOST_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("GHOST_DATABASE_URL", ":memory:")
    monkeypatch.setenv("GHOST_RUSHDB_URL", "http://localhost:7687")
    monkeypatch.setenv("GHOST_RUSHDB_TIMEOUT_SECONDS", "1.0")
    reload_settings()
    yield
    reload_settings()
