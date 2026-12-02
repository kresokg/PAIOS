# Versioning and migration strategy

Use one Git repository; main stays releasable, feature branches carry bounded changes, tags mark released snapshots. Runtime version uses major/minor/patch; storage schema uses its own integer. Breaking public CLI or data changes require migration documentation and release review. Preserve old entry points where practical.

Upgrade v2.0 -> v2.1: stop all writers, back up the runtime and workspace including hidden `.paios` directories; extract the new runtime to a separate directory; run its tests, then `python paios.py --workspace PATH doctor` and `config`; compare project lists and context. No schema conversion is required. New writes create `.paios/runtime.lock`. Existing config may retain 2.0.0 as creation version. Keep v2.0 available for rollback, but never run old and new writers simultaneously. To roll back, stop all clients and use the prior distribution; restore a workspace backup if data integrity is uncertain. This release adds no schema fields required by older clients.

Future migrations must be explicit, validated on a copy, idempotent where possible, backed up, version-gated, and able to roll back or provide a documented restore path. Never silently destroy unknown fields. Git tags do not replace backups of user data.

V3.1 to v3.2 requires no canonical or keyword-index migration. Stop clients, back up, extract separately and verify `doctor` and existing keyword search/context. The separate optional cache is ignored by v3.1; clear it if no longer needed. Rebuild cache when provider/model/revision changes. See [upgrade guide](../15-semantic/QUICKSTART_V32.md).


v3.3 adds a separate catalog, no mandatory migration. New reserved subtree `library/promoted/` must be reviewed before indexing. Keep old clients away from new managed library indexing; back up catalog plus files. See [upgrade guide](../16-library/QUICKSTART_V33.md).


## v4.0 update

v4.0 adds schema-1 workflow records without migration. Stop writers and back up before upgrade. Older releases cannot resume new workflow records.

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v7.0 update

v7 is additive; back up all workspace data and stop old writers before upgrading. v6 cannot interpret factory records; roll back to a consistent backup if required.
