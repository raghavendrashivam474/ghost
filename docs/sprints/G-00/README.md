# Sprint G-00: Repository & Engineering Foundation

| Attribute | Details |
| :--- | :--- |
| **Sprint ID** | `G-00` |
| **Sprint Name** | Repository & Engineering Foundation |
| **Target Release** | `v-0.0.0` |
| **Type** | Foundation Engineering |
| **Status** | Implementation Complete & Verified |
| **Primary Branch** | `main` |
| **Feature Branch** | `feature/G-00-engineering-foundation` |

## 1. Sprint Documentation Index

```text
docs/sprints/G-00/
├── README.md               # Sprint context, workstream map, and index
├── HANDOVER_REPORT.md      # Formal engineering handover report (Section 12) & AC matrix
└── SPRINT_CLOSEOUT.md      # Sprint completion & closeout report (Section 13 DoD & governance)
```

## 2. Workstream Summary

- **`G00-01` Python Project Foundation:** Package structure, `pyproject.toml`, Python 3.11+ support.
- **`G00-02` Configuration Management:** Centralized settings via `pydantic-settings`, environment validation, and secret masking (`SecretStr`).
- **`G00-03` Logging & Exception Foundation:** Scoped `ghost.*` loggers, `SecretRedactionFilter`, and structured `GhostError` hierarchy.
- **`G00-04` Core Interfaces & Boundaries:** Explicit `typing.Protocol` contracts for storage, knowledge graph, container isolation, and LLM providers.
- **`G00-05` SQLite Foundation:** Operational source of truth, WAL mode, schema version tracking, session persistence.
- **`G00-06` RushDB Foundation:** Knowledge graph client adapter, Bearer token authentication, timeout handling, non-crashing health checks.
- **`G00-07` Docker Foundation:** Local compose infrastructure for RushDB (`7687:3000`), container isolation security boundaries documented.
- **`G00-08` Testing, CI & Documentation:** 22 unit & integration tests, GitHub Actions multi-version matrix (Python 3.11, 3.12, 3.13), full documentation suite.