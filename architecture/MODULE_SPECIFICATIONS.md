# Module specifications

| Current module | Owns | Does not own |
|---|---|---|
| common | Version, paths, layouts, errors, safe file creation | Business operations |
| workspace | Initialization and config | Project logic |
| projects | New/adopt/list/show, schema validation | Session mutation |
| sessions | One active session and history per project | Running project tasks |
| assets | Register references and report presence | Copying, publication or review automation |
| context | Compose project metadata and current handoff | LLM calls or retrieval ranking |
| retrieval | Assemble task-scoped, bounded evidence and state | Mutations, network calls, autonomous task execution |
| diagnostics | Read-only health checks | Automatic repair |
| storage | ObjectStore protocol and JSON adapter | Schema migration or transactions |
| locking | OS advisory lock, timeout and release | Distributed locking |
| knowledge | Explicit scope scanning, SQLite derived index, keyword search and bounded previews | Source rewriting, AI calls, semantic search |
| cli | Parse, dispatch with lock, JSON output, exit status | Domain persistence implementation |

Knowledge service owns indexing and search only; it must not rewrite source notes. The retrieval service composes scoped, source-checked evidence under a user-defined byte budget. Workflow service owns run state and approval transitions. Agent adapters expose capabilities and execute authorized tasks; they never own authoritative project metadata. UI and API call application services through a guarded boundary. Add modules only when a release implements their responsibilities; no empty placeholder services.

## v3.2 modules

| Module | Owns | Does not own |
|---|---|---|
| embeddings | Optional provider protocol, vector validation/normalization, transport | Model selection, user approval, canonical state |
| semantic | Explicit scope, chunking, derived cache, verified hybrid ranking, related lookup, evaluation | Canonical storage, autonomous decisions, graph or asset promotion |
| retrieval | Bounded context; delegates optional semantic mode | Provider defaults or source modifications |


`library`: registered asset discovery, proposal state, approval, promotion, metadata search, pinned dependency checking and non-overwriting reuse. CLI locks mutations; all operations local. See [library CLI](../16-library/LIBRARY_CLI.md).


## v4.0 update

Workflow module `paios_core/workflows.py`: validate and bind definitions, plan, snapshot, advance, gate, reconcile and cancel; invoke only approved application services. See [workflow CLI](../17-workflows/WORKFLOW_CLI.md).

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v6.0 dashboard update

`dashboard.py` serves local HTML/CSS/JS and maps 50 explicit operations through shared dispatch. `dashboard_static/` implements presentation only. The existing CLI remains available for operations not exposed in the UI. See [operations](../19-dashboard/DASHBOARD_OPERATIONS.md).


## v7.0 update

`paios_core/factory.py` manages idea evaluation, production state, stage delegation, evidence review, rework and reports. The browser and CLI share service dispatch.
