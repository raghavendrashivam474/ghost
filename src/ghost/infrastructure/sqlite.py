"""SQLite implementation of OperationalStorageProtocol for GHOST."""

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from ghost.core.interfaces import OperationalStorageProtocol
from ghost.core.models import HealthCheckResult, InvestigationSession, SessionStatus
from ghost.shared.exceptions import StorageError
from ghost.shared.logging import get_logger

logger = get_logger("infrastructure.sqlite")


class SQLiteStorage(OperationalStorageProtocol):
    """SQLite operational storage manager."""

    SCHEMA_VERSION = 1

    def __init__(self, database_path: str) -> None:
        self.database_path = database_path
        self._is_memory = database_path == ":memory:"
        self._shared_memory_conn: sqlite3.Connection | None = None

        if self._is_memory:
            self._shared_memory_conn = self._create_connection()
        else:
            db_file = Path(database_path)
            db_file.parent.mkdir(parents=True, exist_ok=True)

        self.initialize_schema()

    def _create_connection(self) -> sqlite3.Connection:
        """Create and configure a SQLite connection."""
        try:
            conn = sqlite3.connect(
                self.database_path,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
                check_same_thread=False,
            )
            conn.row_factory = sqlite3.Row
            if not self._is_memory:
                conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            return conn
        except sqlite3.Error as exc:
            raise StorageError(
                f"Failed to connect to SQLite at {self.database_path}: {exc}",
                details={"database_path": self.database_path},
            ) from exc

    def _get_connection(self) -> sqlite3.Connection:
        """Obtain connection."""
        if self._is_memory and self._shared_memory_conn is not None:
            return self._shared_memory_conn
        return self._create_connection()

    def initialize_schema(self) -> None:
        """Create base tables and schema migration table."""
        conn = self._get_connection()
        try:
            with conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        version INTEGER PRIMARY KEY,
                        applied_at TEXT NOT NULL
                    );
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS investigation_sessions (
                        session_id TEXT PRIMARY KEY,
                        repository_path TEXT NOT NULL,
                        status TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        metadata_json TEXT NOT NULL
                    );
                """)
                cur = conn.execute(
                    "SELECT COUNT(*) FROM schema_migrations WHERE version = ?",
                    (self.SCHEMA_VERSION,),
                )
                if cur.fetchone()[0] == 0:
                    conn.execute(
                        "INSERT INTO schema_migrations (version, applied_at) VALUES (?, ?)",
                        (self.SCHEMA_VERSION, datetime.now(UTC).isoformat()),
                    )
            logger.info("SQLite operational schema verified/initialized.")
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to initialize schema: {exc}") from exc
        finally:
            if not self._is_memory:
                conn.close()

    def create_session(self, session: InvestigationSession) -> InvestigationSession:
        """Persist a new session record."""
        conn = self._get_connection()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO investigation_sessions
                    (session_id, repository_path, status, created_at, updated_at, metadata_json)
                    VALUES (?, ?, ?, ?, ?, ?);
                    """,
                    (
                        session.session_id,
                        session.repository_path,
                        session.status.value,
                        session.created_at.isoformat(),
                        session.updated_at.isoformat(),
                        json.dumps(session.metadata),
                    ),
                )
            return session
        except sqlite3.IntegrityError as exc:
            raise StorageError(
                f"Session with ID '{session.session_id}' already exists: {exc}",
                details={"session_id": session.session_id},
            ) from exc
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to persist session: {exc}") from exc
        finally:
            if not self._is_memory:
                conn.close()

    def get_session(self, session_id: str) -> InvestigationSession | None:
        """Retrieve a session by its session_id."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT session_id, repository_path, status, created_at, updated_at, metadata_json "
                "FROM investigation_sessions WHERE session_id = ?",
                (session_id,),
            )
            row = cursor.fetchone()
            if not row:
                return None
            return InvestigationSession(
                session_id=row["session_id"],
                repository_path=row["repository_path"],
                status=SessionStatus(row["status"]),
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
                metadata=json.loads(row["metadata_json"]),
            )
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to retrieve session '{session_id}': {exc}") from exc
        finally:
            if not self._is_memory:
                conn.close()

    def update_session(self, session: InvestigationSession) -> InvestigationSession:
        """Update status, timestamps, and metadata of an existing session."""
        conn = self._get_connection()
        session.updated_at = datetime.now(UTC)
        try:
            with conn:
                cursor = conn.execute(
                    """
                    UPDATE investigation_sessions
                    SET status = ?, updated_at = ?, metadata_json = ?
                    WHERE session_id = ?;
                    """,
                    (
                        session.status.value,
                        session.updated_at.isoformat(),
                        json.dumps(session.metadata),
                        session.session_id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise StorageError(
                        f"Cannot update non-existent session: '{session.session_id}'",
                        details={"session_id": session.session_id},
                    )
            return session
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to update session '{session.session_id}': {exc}") from exc
        finally:
            if not self._is_memory:
                conn.close()

    def list_sessions(self, limit: int = 100) -> list[InvestigationSession]:
        """List recent sessions sorted by updated_at descending."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT session_id, repository_path, status, created_at, updated_at, metadata_json
                FROM investigation_sessions
                ORDER BY updated_at DESC
                LIMIT ?;
                """,
                (limit,),
            )
            sessions = []
            for row in cursor.fetchall():
                sessions.append(
                    InvestigationSession(
                        session_id=row["session_id"],
                        repository_path=row["repository_path"],
                        status=SessionStatus(row["status"]),
                        created_at=datetime.fromisoformat(row["created_at"]),
                        updated_at=datetime.fromisoformat(row["updated_at"]),
                        metadata=json.loads(row["metadata_json"]),
                    )
                )
            return sessions
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to list sessions: {exc}") from exc
        finally:
            if not self._is_memory:
                conn.close()

    def health_check(self) -> HealthCheckResult:
        """Execute lightweight query to verify SQLite operational health."""
        conn = self._get_connection()
        try:
            cursor = conn.execute("SELECT 1;")
            result = cursor.fetchone()
            is_healthy = result is not None and result[0] == 1
            return HealthCheckResult(
                component="sqlite",
                is_healthy=is_healthy,
                details={
                    "database_path": self.database_path,
                    "schema_version": self.SCHEMA_VERSION,
                },
            )
        except Exception as exc:
            return HealthCheckResult(
                component="sqlite",
                is_healthy=False,
                details={"error": str(exc), "database_path": self.database_path},
            )
        finally:
            if not self._is_memory:
                conn.close()

    def close(self) -> None:
        """Close shared resources."""
        if self._shared_memory_conn:
            self._shared_memory_conn.close()
            self._shared_memory_conn = None
