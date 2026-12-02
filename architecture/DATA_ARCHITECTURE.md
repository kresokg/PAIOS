# Data architecture

## Current canonical data (schema 1)

| File relative to workspace | Contents |
|---|---|
| `.paios/config.json` | schema, created_at, paios_version (creation version) |
| `.paios/assets.json` | schema, assets array; each has ID, project, path, kind, description, registered_at, review_status |
| `projects/<slug>/.paios/project.json` | schema, name, template, description, created_at, origin |
| `projects/<slug>/.paios/sessions.json` | schema, active or null, history array with objectives, timestamps, reported tests, blockers, next action |
| `.paios/runtime.lock` | OS locking target; not project data; never delete while any runtime may be active |

JSON is UTF-8. IDs are UUID hex; timestamps UTC ISO format; asset paths project-relative. Absolute context paths are machine-local output. Missing session and asset files represent empty state. JSON writes replace a same-directory temporary file after flushing. Multi-file operations are not transactions. Metadata and actual project files require separate backups. v2.1 does not rewrite existing schema 1 merely to update a version label.

## Implemented v3 derived index (SQLite schema 1)

`.paios/knowledge.sqlite3` is a rebuildable SQLite database with independent `application_id` and `user_version`. `meta(key,value)` stores backend and last successful scope/run report; `documents` stores ID, kind, path, project, category, title, body, SHA-256 fingerprint, byte size, indexed timestamp and optional asset ID. FTS5 indexes title/path/body/category when available; otherwise substring search over documents is used. Each document is a single bounded record, not a chunk/vector index. Source documents and registered assets remain canonical. Search previews are bounded; the database contains full approved text. Refresh uses a transaction and rebuild uses a replacement file. No metadata conversion required. See [privacy](../13-knowledge/INDEX_PRIVACY.md) and [recovery](../13-knowledge/KNOWLEDGE_MAINTENANCE.md). Future embeddings, chunks, tags and relationship tables require separate contracts and versioning.


v3.1 context packages are transient structured JSON, schema 1. No persistent schema changes. The logical compact output is bounded; source hashes refer to documents or asset metadata, as labeled. No package is automatically persisted.

## v3.2 vector cache

Independent `.paios/semantic.sqlite3` (application ID `0x50414953`, schema 1) stores model identity, scope and float32 vectors by record ID, hash and chunk offsets. Canonical and keyword schemas unchanged. See [semantic data architecture](../15-semantic/SEMANTIC_ARCHITECTURE.md).


## v3.3 canonical library

`.paios/library.json` schema 1 holds reviewed version metadata and reuse events. Copies are stored at `library/promoted/NAME/vN/artifact.EXT`. Back up both; the catalog is not derived. Legacy schema unchanged. See [library architecture](../16-library/LIBRARY_ARCHITECTURE.md).


## v4.0 update

Workflow definitions and runs reside under `.paios/workflows/`. Canonical snapshots, not derived indexes; back up with project/session/library state. See [workflow architecture](../17-workflows/WORKFLOW_ARCHITECTURE.md).

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v6.0 dashboard update

v6 adds no persisted schema. Dashboard data is a projection over existing services and catalogs. No token is stored in the workspace; read-only overview results are independent snapshots. See [dashboard architecture](../19-dashboard/DASHBOARD_ARCHITECTURE.md).


## v7.0 update

Additive canonical `.paios/factory.json` schema 1; task IDs reference `agents.json`. Source files remain canonical. Preserve both catalogs in consistent backups.
