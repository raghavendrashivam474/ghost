# ADR-001: Hybrid Persistence Strategy (SQLite & RushDB)

## Status
Accepted

## Context
GHOST requires persistence for two distinct data modalities:
1. **Operational and Workflow Data**: Linear investigation state, step checkpoints, configuration metadata, human approval decisions, and audit history.
2. **Repository Knowledge Graph**: High-dimensional structural entities (files, functions, modules, import relationships, failure traces) and dynamic evidence linkages.

## Decision
We enforce a strict separation of storage responsibilities:
* **SQLite** is the **operational source of truth**. All lifecycle state, approvals, configuration, and audit logs are stored in SQLite using WAL mode.
* **RushDB** is the **repository knowledge graph**. It stores code entities, relationships, and failure links. The graph must always remain rebuildable from repository analysis artifacts.

## Consequences
* **Positive**: Operational state has zero dependency on external network services and remains fully ACID-compliant. Graph query complexity does not pollute operational database schemas.
* **Positive**: RushDB can be wiped or reconstructed from repository re-scans without losing investigation session history or human approval audits.
* **Negative**: Requires maintaining two persistence adapters, managed via clean interface boundaries (`OperationalStorageProtocol` and `KnowledgeGraphProtocol`).