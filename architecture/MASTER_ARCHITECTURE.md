# PAIOS master architecture

Status: v3.3 local knowledge, bounded context, optional semantic retrieval and reviewed reusable library implemented; v4.0 workflow runtime implemented; v5.0 cooperative orchestration implemented; v6.0 local dashboard implemented; v7+ capabilities proposed.

PAIOS is a local-first, provider-neutral working environment. The foundations EHAIP and PCVC remain the policy layer; executable modules implement only authorized operations. Human operators retain control over project objectives, sharing and destructive changes.

```mermaid
flowchart TD
  U[Human / authorized agent] --> I[CLI and local browser dashboard]
  I --> A[Application services]
  A --> P[Workspace / project / session / asset]
  A --> K[Knowledge index and keyword search]
  A --> C[Task context assembly]
  C --> K
  C --> P
  A --> W[Workflow and agent engine]
  P --> S[JSON object store and filesystem]
  K --> D[SQLite derived index]
  W --> E[Cooperative worker adapters]
  S --> F[User-owned workspace]
```

## Dependency rules

`paios.py` delegates to `paios_core.cli`. CLI handles arguments, mutation dispatch and output. Services work on a resolved workspace root and command parameters; they return data, not terminal output. `common` provides path safety, constants and domain errors. `storage` implements JSON object read/write. `locking` provides a cooperative workspace write lock. `diagnostics` and `context` compose services. A future API must invoke the same guarded command boundary, not bypass it. Existing services accept argparse-like objects; typed request/response models can be introduced when a second interface needs them. Project display has a lazy import of session state to preserve the existing response.

## Invariants

- Markdown and original project files are canonical; derived indexes can be rebuilt.
- Schema 1 metadata remains authoritative in v3.0. No forced migration or hidden network calls.
- All mutating CLI operations take one workspace writer lock; reads may see intermediate multi-file state. No claims of transactional project creation.
- Interfaces expose structured JSON and explicit error codes. Future adapters must preserve permission boundaries.
- No UI, provider, embedding model or database server is mandatory.

Read [module specifications](MODULE_SPECIFICATIONS.md), [interface contracts](INTERFACE_CONTRACTS.md), [data architecture](DATA_ARCHITECTURE.md), [security](SECURITY_ARCHITECTURE.md), [roadmap](DEVELOPMENT_ROADMAP.md) and [technical decisions](TECHNICAL_DECISIONS.md).

The knowledge service scans explicitly approved workspace scope and stores a derived SQLite index. See [knowledge CLI](../13-knowledge/KNOWLEDGE_CLI.md) and [privacy](../13-knowledge/INDEX_PRIVACY.md). The legacy context command remains session-oriented; `context NAME --task TEXT` adds task-driven assembly. See [context architecture](../14-context/CONTEXT_ARCHITECTURE.md).

The optional semantic service adds an independent rebuildable vector cache and two explicit embedding adapters. Default keyword retrieval needs no model. See [semantic architecture](../15-semantic/SEMANTIC_ARCHITECTURE.md). Related-document lookup is not a persistent graph.


The library service adds a canonical review catalog, immutable-by-convention snapshots, version-pinned dependencies and reuse records. See [library architecture](../16-library/LIBRARY_ARCHITECTURE.md).


## v4.0 update

v4.0 now implements a local declarative workflow service above existing application services. The allowlist, approval gates and persistent run snapshots are implemented; agent orchestration, GUI and software factory remain proposed. See [workflow architecture](../17-workflows/WORKFLOW_ARCHITECTURE.md).

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.

## v6.0 interface adapter

The local dashboard invokes the same `cli.execute` dispatch as the CLI through an explicit allowlist. It never directly writes persistence files. See [dashboard architecture](../19-dashboard/DASHBOARD_ARCHITECTURE.md) and [security](../19-dashboard/LOCAL_SECURITY_AND_TROUBLESHOOTING.md). No schema migration, remote service, worker execution or full CLI parity. The HTTP boundary and backend integration were verified; actual browser interaction remains unvalidated due to a test-environment navigation restriction.


## v7.0 update

Factory service coordinates the PCVC production lifecycle over existing project/agent/workflow services; no autonomous execution. See [factory architecture](../20-factory/FACTORY_ARCHITECTURE.md).
