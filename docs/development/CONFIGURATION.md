# Configuration Reference

All configuration is validated centrally by `ghost.config.settings.Settings` (`pydantic-settings`).
Values are read from environment variables and an optional local `.env` file.
Never commit a real `.env` — only `.env.example` is tracked.

## Variable Reference

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `GHOST_ENV` | `str` | `development` | Runtime environment: `development`, `testing`, `production` |
| `GHOST_LOG_LEVEL` | `str` | `INFO` | Log verbosity: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| `GHOST_LLM_PROVIDER` | `str` | `ollama` | Provider name (hybrid strategy: local Ollama + hosted) |
| `GHOST_LLM_MODEL` | `str` | *(empty)* | Specific model identifier |
| `OLLAMA_BASE_URL` | `str` | `http://localhost:11434` | Local Ollama endpoint |
| `GHOST_API_KEY` | `SecretStr` | *(empty)* | Hosted provider API key — masked in logs via `SecretStr` |
| `GHOST_DATABASE_URL` | `str` | `sqlite:///./ghost.db` | SQLite operational DB (URL, file path, or `:memory:`) |
| `GHOST_RUSHDB_URL` | `str` | `http://localhost:7687` | RushDB endpoint URL |
| `GHOST_RUSHDB_API_KEY` | `SecretStr` | *(empty)* | RushDB auth token — masked in logs |
| `GHOST_RUSHDB_TIMEOUT_SECONDS` | `float` | `5.0` | RushDB client timeout (must be > 0) |
| `GHOST_DOCKER_ENABLED` | `bool` | `true` | Enable Docker execution integration |
| `GHOST_DOCKER_NETWORK_DISABLED` | `bool` | `true` | Enforce network isolation for future execution containers |

## Access Pattern

Configuration is accessed through the cached singleton — never scatter `os.getenv` calls:

```python
from ghost.config import get_settings

settings = get_settings()
sqlite_path = settings.get_sqlite_path()
```

## Validation Rules

- `GHOST_DATABASE_URL` must be a SQLite URL/path or `:memory:` — non-SQLite URLs (e.g. PostgreSQL) fail validation by design (see `ADR-001`).
- Invalid values raise `ConfigurationError` (wrapped) at load time — fail fast, never run with silently broken config.

## Secret Safety

- API keys are stored as `SecretStr` and never appear in `str(settings)`.
- The logging layer additionally applies a `SecretRedactionFilter` that masks `api_key`, `token`, `secret`, and `Bearer` patterns in emitted log records.