# Changelog

All notable changes to GHOST will be documented here.
This project follows a milestone-based development approach.

## [Unreleased]

## [0.0.0] - Foundation Engineering (G-00)
### Added
- Standard Python package structure (`ghost-debugger`) with strict Python 3.11+ support.
- Centralized configuration management using `pydantic-settings` with secret masking.
- Structured logging system with automatic regex-based credential redaction filter.
- Application exception hierarchy rooted in `GhostError`.
- Core architectural interfaces and protocols (`OperationalStorageProtocol`, `KnowledgeGraphProtocol`, `ExecutionBoundaryProtocol`, `LLMProviderProtocol`).
- SQLite operational persistence adapter with WAL mode and schema migration foundation.
- RushDB knowledge graph client adapter implementing `KnowledgeGraphProtocol`.
- Docker development compose configuration for local RushDB services.
- Isolated pytest suite with separate unit and integration test categories.
- GitHub Actions CI workflow for Python 3.11, 3.12, and 3.13.
- Complete documentation suite (Architecture, ADR-001, Setup, Testing, Configuration, Infrastructure).
- Foundation verification script `scripts/verify_foundation.py`.