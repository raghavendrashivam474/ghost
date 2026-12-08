# Developer Setup Guide

## 1. Prerequisites
* Python 3.11+ (3.11, 3.12, or 3.13)
* Git
* Docker & Docker Compose (optional for unit tests; required for RushDB local development)

## 2. Clone & Install
```powershell
git clone https://github.com/raghavendrashivam474/ghost.git
cd ghost
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -e ".[dev]"
```

## 3. Environment Configuration

Copy the template and adjust values as needed:

```PowerShell
Copy-Item .env.example .env
```

See `docs/development/CONFIGURATION.md` for the full variable reference.

## 4. Verify the Installation

```PowerShell
# Package import check
python -c "import ghost; print(ghost.__version__)"

# Configuration + SQLite + RushDB boundary verification
python scripts/verify_foundation.py

# Full test suite
pytest -v
```

## 5. Local Infrastructure (optional)

Start the local RushDB development service:

```PowerShell
docker compose -f docker/docker-compose.yml up -d
```

See `docs/development/INFRASTRUCTURE.md` for details.

## 6. Common Commands

| Task | Command |
| :--- | :--- |
| **Unit tests only** | `pytest -m unit -v` |
| **Integration tests** | `pytest -m integration -v` |
| **Lint** | `ruff check src tests` |
| **Format check** | `ruff format --check src tests` |
| **Type check** | `mypy src tests` |
| **Coverage** | `pytest --cov=ghost --cov-report=term-missing` |