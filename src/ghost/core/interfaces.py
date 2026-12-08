"""Architectural interfaces and dependency boundaries for GHOST."""

from typing import Any, Protocol, runtime_checkable

from ghost.core.models import HealthCheckResult, InvestigationSession


@runtime_checkable
class OperationalStorageProtocol(Protocol):
    """Contract for operational persistence (SQLite)."""

    def initialize_schema(self) -> None:
        """Initialize database tables and schema migrations."""
        ...

    def create_session(self, session: InvestigationSession) -> InvestigationSession:
        """Persist a new investigation session."""
        ...

    def get_session(self, session_id: str) -> InvestigationSession | None:
        """Retrieve an investigation session by ID."""
        ...

    def update_session(self, session: InvestigationSession) -> InvestigationSession:
        """Update an existing investigation session."""
        ...

    def list_sessions(self, limit: int = 100) -> list[InvestigationSession]:
        """List recent investigation sessions."""
        ...

    def health_check(self) -> HealthCheckResult:
        """Verify storage health and connectivity."""
        ...

    def close(self) -> None:
        """Close storage connections and release resources."""
        ...


@runtime_checkable
class KnowledgeGraphProtocol(Protocol):
    """Contract for repository knowledge graph storage (RushDB)."""

    def health_check(self) -> HealthCheckResult:
        """Check connection and reachability of RushDB."""
        ...

    def execute_cypher(
        self,
        query: str,
        parameters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Execute a graph query or mutation."""
        ...

    def close(self) -> None:
        """Release client connections."""
        ...


@runtime_checkable
class ExecutionBoundaryProtocol(Protocol):
    """Contract for isolated runtime execution (Docker)."""

    def is_available(self) -> bool:
        """Verify whether container runtime is available on host."""
        ...

    def health_check(self) -> HealthCheckResult:
        """Check container runtime status and isolation configuration."""
        ...


@runtime_checkable
class LLMProviderProtocol(Protocol):
    """Contract for hybrid LLM providers (Ollama / Hosted)."""

    @property
    def provider_name(self) -> str:
        """Return provider identifier (e.g., 'ollama', 'hosted')."""
        ...

    def health_check(self) -> HealthCheckResult:
        """Check connectivity to the LLM backend."""
        ...
