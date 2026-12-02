# Technical decision records

## ADR-001 — Split the monolith (accepted, v2.1)
Extract cohesive services and preserve CLI behavior. Alternative: extend the single file; rejected due to future search and workflow complexity. Tradeoff: additional imports and provisional internal service contracts.

## ADR-002 — Retain JSON schema 1 (accepted)
Avoid unnecessary migration. Introduce a narrow ObjectStore protocol, not a premature universal database API. Future search uses a derived SQLite index. Tradeoff: JSON history may grow and multi-file writes remain nontransactional.

## ADR-003 — Cooperative workspace writer lock (accepted)
Use fcntl on POSIX and msvcrt on Windows; persistent lock file, bounded wait, OS release on exit. Alternative: exclusive sentinel files, which require stale-lock recovery. Tradeoff: all participating writes serialize, no distributed guarantees; Windows not yet directly validated.

## ADR-004 — Compatibility shim (accepted)
Keep `paios.py`, add `python -m paios_core`, keep standard library only. Tradeoff: not yet a pip-installed command or published package.

## ADR-005 — Defer AI, search and UI (accepted)
Maintain release boundaries and test foundation before adding v3 functionality. No API credentials, embedding downloads or background tasks. Future proposals need actual acceptance tests and user authorization.

## v3.0 — separate derived SQLite index

Keep JSON canonical; use local SQLite for search. Select scope explicitly on every indexing run, replace prior scope, use content hashes, and preserve the previous completed index on failure. FTS5 is optional; substring fallback avoids a mandatory dependency. Asset references index metadata, not source code. No AI or network calls. See [privacy](../13-knowledge/INDEX_PRIVACY.md).


## v3.1 — bounded local context

Use the existing SQLite index, local keyword heuristics, live source hash checks, explicit retrieval scope and compact byte-bounded JSON. Retain the legacy session context. No vector database, new storage schema or provider dependency until measured need justifies it.

## ADR-006 — Separate optional embedding cache (v3.2)

Use a distinct rebuildable SQLite cache, explicit model revision, bounded exhaustive cosine search and reciprocal rank fusion rather than replacing the keyword index or adding a mandatory model/database dependency. HTTP operations require explicit per-command consent; ordinary keyword operations stay offline. Evaluate real models before selecting defaults.


## v3.3: reviewed file copies and separate catalog

Keep canonical JSON and files for portability; use hash-bound versions rather than overwriting assets. No automatic inference, package management or execution. Tradeoff: multiple-file writes are not transactional; orphan detection and backup recovery are necessary. See [library architecture](../16-library/LIBRARY_ARCHITECTURE.md).


## v4.0 update

v4.0 decision: sequential, allowlisted in-process workflow execution instead of shell or agent execution; atomic JSON snapshots and explicit reconciliation of uncertain writes. Approval is separate from execution.

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v6.0 dashboard update

v6 uses the standard-library loopback HTTP server and static JavaScript instead of a framework or separate API backend. This preserves portability and minimizes mandatory dependencies. The interface is curated and single-user, not an externally exposed API. Browser runtime validation remains pending.


## v7.0 update

ADR: fixed PCVC-v1 template and additive JSON catalog over the existing cooperative agent queue. Chosen to avoid introducing another scheduler or database. One production per project; review gates and rework preserve histories.
