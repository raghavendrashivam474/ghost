"""Core domain models for GHOST operational foundation."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class SessionStatus(StrEnum):
    """Investigation lifecycle statuses."""

    INITIALIZED = "INITIALIZED"
    RECON = "RECON"
    TRACE = "TRACE"
    HYPOTHESIS = "HYPOTHESIS"
    EXPERIMENT = "EXPERIMENT"
    PATCH = "PATCH"
    VERIFY = "VERIFY"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ABORTED = "ABORTED"


class InvestigationSession(BaseModel):
    """Operational record for an investigation session."""

    session_id: str = Field(description="Unique UUID or identifier for the session")
    repository_path: str = Field(description="Target repository path or reference")
    status: SessionStatus = Field(default=SessionStatus.INITIALIZED)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = Field(default_factory=dict)


class HealthCheckResult(BaseModel):
    """Standardized health check result for infrastructure dependencies."""

    component: str
    is_healthy: bool
    details: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
