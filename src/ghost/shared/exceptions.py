"""Structured exception hierarchy for GHOST."""

from typing import Any


class GhostError(Exception):
    """Base exception for all GHOST runtime errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, details={self.details!r})"


class ConfigurationError(GhostError):
    """Raised when application configuration is missing, malformed, or invalid."""


class InfrastructureError(GhostError):
    """Base exception for infrastructure and external dependency failures."""


class StorageError(InfrastructureError):
    """Raised when SQLite or persistence operations fail."""


class KnowledgeGraphError(InfrastructureError):
    """Raised when RushDB knowledge graph operations fail."""


class ExecutionError(InfrastructureError):
    """Raised when Docker container or isolation environment operations fail."""


class ProviderError(InfrastructureError):
    """Raised when LLM provider operations or communication fail."""
