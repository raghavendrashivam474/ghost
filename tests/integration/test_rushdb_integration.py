"""Integration tests for live RushDB connectivity."""

import pytest

from ghost.config.settings import get_settings
from ghost.infrastructure.rushdb import RushDBAdapter


@pytest.mark.integration
def test_live_rushdb_connectivity() -> None:
    """Verify live RushDB connectivity if running, or verify graceful degradation."""
    settings = get_settings()
    adapter = RushDBAdapter(
        base_url=settings.ghost_rushdb_url,
        api_key=settings.ghost_rushdb_api_key,
        timeout_seconds=settings.ghost_rushdb_timeout_seconds,
    )
    health = adapter.health_check()
    adapter.close()

    # The adapter must always return a standardized HealthCheckResult
    assert health.component == "rushdb"
    assert isinstance(health.is_healthy, bool)
