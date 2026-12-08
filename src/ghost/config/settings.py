"""Centralized application settings and environment validation for GHOST."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from ghost.shared.exceptions import ConfigurationError


class Settings(BaseSettings):
    """Application settings validated against environment variables and .env files."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    ghost_env: Literal["development", "testing", "production"] = Field(
        default="development",
        description="Active runtime environment",
    )
    ghost_log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Application logging verbosity level",
    )

    # LLM Provider
    ghost_llm_provider: str = Field(
        default="ollama",
        description="LLM provider name (e.g., ollama, hosted)",
    )
    ghost_llm_model: str = Field(
        default="",
        description="Specific model identifier",
    )
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Base URL for local Ollama instance",
    )
    ghost_api_key: SecretStr = Field(
        default=SecretStr(""),
        description="API key for hosted LLM providers (masked in logs)",
    )

    # Storage (SQLite)
    ghost_database_url: str = Field(
        default="sqlite:///./ghost.db",
        description="Operational SQLite database URL or file path",
    )

    # Knowledge Graph (RushDB)
    ghost_rushdb_url: str = Field(
        default="http://localhost:7687",
        description="RushDB connection endpoint URL",
    )
    ghost_rushdb_api_key: SecretStr = Field(
        default=SecretStr(""),
        description="RushDB access token or API key if authenticated",
    )
    ghost_rushdb_timeout_seconds: float = Field(
        default=5.0,
        gt=0.0,
        description="RushDB connection timeout in seconds",
    )

    # Execution Isolation (Docker)
    ghost_docker_enabled: bool = Field(
        default=True,
        description="Whether Docker container execution is enabled",
    )
    ghost_docker_network_disabled: bool = Field(
        default=True,
        description="Whether network isolation is enforced during code execution",
    )

    @field_validator("ghost_database_url")
    @classmethod
    def validate_sqlite_url(cls, v: str) -> str:
        if not (v.startswith("sqlite:///") or v.endswith(".db") or v == ":memory:"):
            raise ValueError(f"GHOST_DATABASE_URL must be a valid SQLite path or URL, got: {v}")
        return v

    def get_sqlite_path(self) -> str:
        """Extract clean filesystem path or :memory: from the database URL."""
        if self.ghost_database_url == ":memory:":
            return ":memory:"
        if self.ghost_database_url.startswith("sqlite:///"):
            return self.ghost_database_url[len("sqlite:///") :]
        return self.ghost_database_url


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached singleton application settings instance."""
    try:
        return Settings()
    except Exception as exc:
        raise ConfigurationError(
            f"Failed to load application configuration: {exc}",
            details={"error": str(exc)},
        ) from exc


def reload_settings() -> Settings:
    """Clear cache and reload settings (useful in tests)."""
    get_settings.cache_clear()
    return get_settings()
