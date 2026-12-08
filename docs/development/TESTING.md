# Testing Guide

## 1. Test Categories
GHOST separates tests into two strict categories (see markers in `pyproject.toml`):

- **`unit`** — Fast, fully isolated tests. No RushDB, Docker, or network required. All external transports are mocked (e.g., `httpx.MockTransport`).
- **`integration`** — Tests that touch real resources: file-backed SQLite, or a live RushDB endpoint (degrades gracefully when unavailable).

## 2. Running Tests
```powershell
pytest -v                                      # Full suite
pytest -m unit -v                              # Unit tests only
pytest -m integration -v                       # Integration tests only
pytest --cov=ghost --cov-report=term-missing   # With coverage
```

## 3. Test Isolation Guarantees
- `tests/conftest.py` applies an `autouse` fixture that forces safe test defaults (`GHOST_ENV=testing`, in-memory SQLite) and reloads the settings cache — host environment leakage is prevented.
- RushDB unit tests never open real sockets; the HTTP layer is replaced with `httpx.MockTransport`.
- File-backed SQLite integration tests use `pytest` `tmp_path`, so no database files are left in the working tree.

## 4. Static Quality Gates
These must pass before any PR is merged (enforced in CI):

```powershell
ruff check src tests
ruff format --check src tests
mypy src tests
```

## 5. CI Execution
GitHub Actions (`.github/workflows/ci.yml`) runs the full gate set on Python 3.11, 3.12, and 3.13 for every push to `feature/**` and every PR targeting `main`. CI requires no personal credentials; integration tests against RushDB degrade gracefully in CI.