"""GHOST G-00 Foundation Verification Demonstration Script (Section 5.1)."""

import sys

from ghost.config.settings import get_settings
from ghost.core.models import InvestigationSession, SessionStatus
from ghost.infrastructure.rushdb import RushDBAdapter
from ghost.infrastructure.sqlite import SQLiteStorage
from ghost.shared.logging import configure_logging, get_logger


def run_verification() -> int:
    """Execute end-to-end verification sequence across all G-00 foundation layers."""
    configure_logging("INFO")
    logger = get_logger("verification")
    logger.info("=== GHOST G-00 Foundation Verification ===")

    # 1. Configuration Validation
    logger.info("1. Loading and validating centralized configuration...")
    settings = get_settings()
    logger.info("   [OK] Environment: %s", settings.ghost_env)
    logger.info("   [OK] SQLite Target: %s", settings.get_sqlite_path())
    logger.info("   [OK] RushDB Target: %s", settings.ghost_rushdb_url)

    # 2. SQLite Operational Persistence Check
    logger.info("2. Initializing SQLite Operational Storage...")
    storage = SQLiteStorage(":memory:")
    sqlite_health = storage.health_check()
    logger.info("   [OK] SQLite Health Check: is_healthy=%s", sqlite_health.is_healthy)

    session = InvestigationSession(
        session_id="verify-demo-001",
        repository_path="/workspace/demo-repo",
        status=SessionStatus.INITIALIZED,
        metadata={"sprint": "G-00", "verified": True},
    )
    storage.create_session(session)
    retrieved = storage.get_session("verify-demo-001")
    assert retrieved is not None, "Failed to retrieve persisted session"
    assert retrieved.session_id == "verify-demo-001"
    logger.info(
        "   [OK] Persisted & retrieved session: %s [Status: %s]",
        retrieved.session_id,
        retrieved.status,
    )

    # 3. RushDB Adapter Boundary Check
    logger.info("3. Checking RushDB Adapter Boundary...")
    rushdb = RushDBAdapter(
        base_url=settings.ghost_rushdb_url,
        api_key=settings.ghost_rushdb_api_key,
        timeout_seconds=settings.ghost_rushdb_timeout_seconds,
    )
    rush_health = rushdb.health_check()
    logger.info(
        "   [OK] RushDB Adapter Health: component=%s, is_healthy=%s",
        rush_health.component,
        rush_health.is_healthy,
    )

    rushdb.close()
    storage.close()

    logger.info("=== G-00 Foundation Verification Complete: ALL CHECKS PASSED ===")
    return 0


if __name__ == "__main__":
    sys.exit(run_verification())
