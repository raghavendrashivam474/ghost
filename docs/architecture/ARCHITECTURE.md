# GHOST — System Architecture & Foundation Boundaries

## 1. System Mission & Philosophy
GHOST is an Autonomous Debugging Engineer designed to investigate software failures in Python and Rust repositories using an **evidence-first engineering philosophy**. GHOST never assumes repository state or AI-generated fixes are valid without reproducible, verified proof.

Human authority is mandatory: no code changes are merged or applied to production without explicit developer approval.

---

## 2. Investigation Lifecycle

```text
RECON ---> TRACE ---> HYPOTHESIS ---> EXPERIMENT ---> PATCH ---> VERIFY
(Repo Intel) (Diagnostics) (Root Cause) (Controlled) (Minimal) (Validation)
```

---

## 3. Storage Architecture: SQLite vs. RushDB Hybrid Division
To ensure strict separation of concerns, GHOST enforces a dual-persistence strategy:

```text
+-------------------------------------------------------------------------+
           | GHOST CORE |
+-------------------------------------------------------------------------+
            |        |
            v        v
[ SQLiteStorage ] [ RushDBAdapter ]
```

### Operational Source of Truth Knowledge Graph Storage

- Investigation sessions & state - Repository AST & entity graph
- Step checkpoints & execution logs - Module & import dependencies
- Human approvals & rejections - Failure-to-code relationships
- Patch metadata & audit trails - Evidence-to-component graph
- ACID guarantees, local file-backed - Rebuildable from repository scan


---

## 4. Architectural Boundaries & Protocols
All infrastructure dependencies are encapsulated behind strict Python `typing.Protocol` contracts in `ghost.core.interfaces`:

* `OperationalStorageProtocol`: Contract for operational persistence (SQLite).
* `KnowledgeGraphProtocol`: Contract for repository knowledge graph operations (RushDB).
* `ExecutionBoundaryProtocol`: Contract for container isolation and secure sandboxing (Docker).
* `LLMProviderProtocol`: Contract for hybrid inference providers (Ollama / Hosted APIs).