"""Integration tests for file-backed SQLite storage."""

from pathlib import Path

import pytest

from ghost.core.models import InvestigationSession, SessionStatus
from ghost.infrastructure.sqlite import SQLiteStorage


@pytest.mark.integration
def test_file_backed_sqlite_persistence(tmp_path: Path) -> None:
    """Verify data persists on disk across multiple connection instances."""
    db_file = str(tmp_path / "subfolder" / "test_ghost.db")

    # Instance 1: Create session
    storage1 = SQLiteStorage(db_file)
    session = InvestigationSession(
        session_id="int-001",
        repository_path="/tmp/target_repo",
        status=SessionStatus.TRACE,
    )
    storage1.create_session(session)
    storage1.close()

    # Instance 2: Connect to the same file and verify persistence
    storage2 = SQLiteStorage(db_file)
    sessions = storage2.list_sessions()
    assert len(sessions) == 1
    assert sessions[0].session_id == "int-001"
    assert sessions[0].status == SessionStatus.TRACE
    storage2.close()
