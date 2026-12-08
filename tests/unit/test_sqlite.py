"""Unit tests for SQLite operational storage (G00-05)."""

from collections.abc import Generator

import pytest

from ghost.core.interfaces import OperationalStorageProtocol
from ghost.core.models import InvestigationSession, SessionStatus
from ghost.infrastructure.sqlite import SQLiteStorage
from ghost.shared.exceptions import StorageError


@pytest.fixture
def memory_storage() -> Generator[SQLiteStorage, None, None]:
    storage = SQLiteStorage(":memory:")
    yield storage
    storage.close()


@pytest.mark.unit
def test_sqlite_implements_protocol(memory_storage: SQLiteStorage) -> None:
    """Verify SQLiteStorage satisfies the OperationalStorageProtocol."""
    assert isinstance(memory_storage, OperationalStorageProtocol)


@pytest.mark.unit
def test_create_and_get_session(memory_storage: SQLiteStorage) -> None:
    """Verify persisting and retrieving an investigation session."""
    session = InvestigationSession(
        session_id="sess-001",
        repository_path="/workspace/repo",
        status=SessionStatus.INITIALIZED,
        metadata={"target_lang": "python"},
    )
    memory_storage.create_session(session)

    retrieved = memory_storage.get_session("sess-001")
    assert retrieved is not None
    assert retrieved.session_id == "sess-001"
    assert retrieved.repository_path == "/workspace/repo"
    assert retrieved.status == SessionStatus.INITIALIZED
    assert retrieved.metadata == {"target_lang": "python"}


@pytest.mark.unit
def test_duplicate_session_raises_storage_error(memory_storage: SQLiteStorage) -> None:
    """Verify primary key violations raise StorageError."""
    session = InvestigationSession(
        session_id="sess-dup",
        repository_path="/workspace/repo",
    )
    memory_storage.create_session(session)
    with pytest.raises(StorageError):
        memory_storage.create_session(session)


@pytest.mark.unit
def test_update_session_lifecycle(memory_storage: SQLiteStorage) -> None:
    """Verify updating session status and metadata."""
    session = InvestigationSession(
        session_id="sess-update",
        repository_path="/workspace/repo",
        status=SessionStatus.INITIALIZED,
    )
    memory_storage.create_session(session)

    session.status = SessionStatus.RECON
    session.metadata["step"] = "reconnaissance"
    memory_storage.update_session(session)

    updated = memory_storage.get_session("sess-update")
    assert updated is not None
    assert updated.status == SessionStatus.RECON
    assert updated.metadata["step"] == "reconnaissance"


@pytest.mark.unit
def test_update_non_existent_session(memory_storage: SQLiteStorage) -> None:
    """Verify updating non-existent record raises StorageError."""
    session = InvestigationSession(
        session_id="sess-ghost",
        repository_path="/workspace/repo",
    )
    with pytest.raises(StorageError):
        memory_storage.update_session(session)


@pytest.mark.unit
def test_health_check(memory_storage: SQLiteStorage) -> None:
    """Verify SQLite health check returns healthy status."""
    health = memory_storage.health_check()
    assert health.is_healthy is True
    assert health.component == "sqlite"
