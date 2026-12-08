# Infrastructure & Execution Isolation

## 1. Local RushDB Development Service

A Docker Compose scaffold is provided in `docker/docker-compose.yml`:

```powershell
docker compose -f docker/docker-compose.yml up -d
```

Verify connectivity through the GHOST adapter (never assume the container is healthy):

```powershell
python scripts/verify_foundation.py
```

> **Honest limitation note (G-00):** The compose file establishes the local development pattern (service, volume, healthcheck, port mapping). The exact RushDB image reference and endpoint port must be verified against the official RushDB deployment documentation for your chosen deployment mode (self-hosted vs. RushDB cloud). The adapter reads its endpoint purely from `GHOST_RUSHDB_URL`, so switching between local and hosted RushDB requires a configuration change only — no code change (per the replaceability requirement).

## 2. RushDB Availability & Failure Handling

- `RushDBAdapter.health_check()` returns a standardized `HealthCheckResult` and never raises on unavailability — callers decide how to degrade.
- Connection failures, timeouts, and HTTP errors are wrapped in `KnowledgeGraphError` with structured details.
- The graph is treated as a rebuildable cache of repository analysis — never as operational state (see `ADR-001`).

## 3. Execution Security Boundaries (Future Requirement — Documented Now)

GHOST treats repository code and diagnostic execution as untrusted. The complete secure execution engine is explicitly out of scope for G-00; it is developed in subsequent sprints. The following requirements are locked in as the design baseline for that engine:

| Requirement | Target |
| :--- | :--- |
| **User context** | Non-root UID/GID inside execution containers |
| **Network** | Disabled by default (`network_mode: none`) — opt-in only |
| **Filesystem** | Controlled, read-only mounts; no host path exposure |
| **Resources** | CPU / memory limits enforced per container |
| **Secrets** | Host credentials and `.env` never mounted or forwarded |
| **Host access** | No privileged containers, no host PID/IPC namespaces |

**G-00 delivers:** The compose scaffold, this documented boundary contract, and the `ExecutionBoundaryProtocol` interface.
**G-00 does not deliver:** Sandboxed diagnostic execution. Docker running for RushDB development is not a security guarantee.