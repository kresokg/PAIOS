# v5 orchestration CLI reference

Prefix all commands with `python3 paios.py --workspace PATH` (or use PAIOS_WORKSPACE). Output is JSON; `--json` selects compact formatting. All IDs, tokens and hashes are returned by previous operations. Placeholders are not literal values.

| Command | Options / behavior |
|---|---|
| `agent register NAME` | `--role TEXT --project SLUG --capability CAP` (repeat project/capability); `--adapter external` (default) or `builtin`. Immutable permissions, explicit registered projects only. |
| `agent list` | List agent records. |
| `agent show NAME` | Inspect role, scope and capabilities. |
| `agent disable NAME` | Disable future claims and cooperative access, including current lease operations. Cancel/reconcile old tasks; register a new name for revised scope. |
| `agent metrics` | Counts of claims, submitted, accepted, rejected, failed, expired events by agent; not productivity or quality measurements. |
| `task delegate` | `--project SLUG --capability CAP --objective TEXT --acceptance TEXT`; optional `--agent NAME`, repeatable `--depends-on ID`. |
| `task list` | Optional `--project SLUG --agent NAME --status STATE`; dependency readiness reported. |
| `task show ID` | Full report and history; no lease token or hash. Local operator use. |
| `task claim` | `--agent NAME [--id ID] [--seconds 900]`; first eligible ready queued task if ID omitted. Returns private token. |
| `task renew ID` | `--agent NAME --token TOKEN [--seconds 900]`; renew an active lease from current wall clock. |
| `task handoff ID` | `--agent NAME --token TOKEN`; current-project keyword context, role, objective, acceptance, accepted dependency summaries/digests. No implicit indexing. |
| `task execute ID` | `--agent NAME --token TOKEN`; builtin only, read-only local operation; produces submitted report. |
| `task submit ID` | `--agent NAME --token TOKEN --file REPORT.json`; external only. |
| `task fail ID` | `--agent NAME --token TOKEN --notes TEXT`; release lease, mark failed. |
| `task review ID` | `--sha256 HASH --decision accept\|reject --reviewer NAME --notes TEXT`; review exact submitted attempt. |
| `task recover ID` | `--notes TEXT`; reconcile expired lease; marks expired, does not requeue. |
| `task retry ID` | `--notes TEXT`; requeue failed, rejected or reconciled expired task; max five claims. |
| `task cancel ID` | `--notes TEXT`; invalidate lease and cancel future cooperative execution; no external process termination or rollback. |

Capabilities for external workers: `research`, `architecture`, `development`, `testing`, `documentation`, `business`, `project.inspect`, `context.retrieve`. The built-in adapter allows only the last two. Role strings describe responsibilities, not enforced instructions or access rights. Built-in inspection reads project metadata (not active session reports); context retrieval uses current-project keyword context with session reports disabled.

Lease duration 1–86,400 seconds. Dependencies: up to 20 existing tasks in the same project, all accepted before claim. No automatic retry, DAG mutation, batch/parallel executor or scheduler. Multiple independent cooperating workers may claim concurrently.

## External report contract

```json
{
  "summary": "Compared approaches; no code was changed.",
  "evidence": ["Observed source: docs/database.md; verify before relying on it"],
  "output": {"recommendation": "Use SQLite for the prototype", "tests": "Not run"}
}
```

Required: summary and evidence array (up to 30 strings of up to 1,000 characters); optional JSON output. Report limited to 32,768 bytes in input and canonical JSON, nesting depth limited to 16. Summary up to 4,000 characters. Evidence is not independently verified. Common secret-pattern detection is only a heuristic. Avoid all private data and credentials. Use the file option to avoid shell quoting and keep reports outside the searchable workspace unless deliberately saved there.

## Workflow bridge

Add a `task.delegate` action to a v4 workflow, with mandatory `approval: true`. Required args: `project`, `capability`, `objective`, `acceptance`; optional `agent`, `depends_on` (list of task IDs). Inputs follow the existing workflow binding format. A successful step means a task was enqueued, **not** completed. Inspect `workflow status RUN_ID --full` for the step output / task ID; then monitor the task separately. Approval/recovery rules for mutations remain unchanged. The example [delegate-research.json](../examples/workflows/delegate-research.json) requires a registered project. Do not approve on behalf of the operator. Use `workflow plan` first.
