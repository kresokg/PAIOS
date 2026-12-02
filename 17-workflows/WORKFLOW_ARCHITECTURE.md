# Workflow engine architecture

Current implementation is `paios_core/workflows.py`, exposed through `paios_core/cli.py`. It invokes existing services in-process via a fixed allowlist, without subprocesses, shell commands, or network requests. Future orchestrators should call the same application boundary, not bypass authorization or storage.

```mermaid
flowchart TD
  D[Definition JSON] --> V[Validate and bind inputs]
  V --> P[Dry-run plan]
  V --> S[Persistent run snapshot]
  S --> G{Approval required?}
  G -->|Waiting| H[Operator reviews digest]
  H --> S
  G -->|Ready| I[Persist running intent]
  I --> A[Allowlisted service]
  A --> R[Persist result or failure]
  R --> S
```

## State machine

Run states: paused, running, waiting_approval, blocked, succeeded, cancelled. Step states: pending, waiting_approval, running, succeeded, skipped, failed, uncertain, operator_completed. A successful run can contain skipped or operator-completed steps; inspect them rather than claim independently verified success. Run progress is persistent and resumable across invocations. An immutable-by-CLI definition name can be revised by registering a new name (e.g. `kickoff-v2`). Every run snapshots the definition and bound inputs; later edits to the registered definition are not picked up mid-run.

## Data layout

```
workspace/.paios/workflows/
  definitions/<name>.json
  runs/<32-hex-id>.json
```

These are canonical records, not rebuildable indexes. Run snapshots contain definition and hash, inputs, resolved args, timestamps, step attempts, gate/reconciliation records and bounded outputs. Existing project/session/library/knowledge schemas are unchanged. Atomic replacement protects each JSON update. A workspace-wide cooperative lock serializes workflow writes and service calls. Read-only status sees the last complete snapshot; separate processes cannot concurrently advance via the supported CLI. The lock is held for an invocation, so long local indexing can delay other writers. No parallel steps or distributed locks are implemented.

## Safety boundaries

Inputs and paths use existing service validators plus an action allowlist and schema validation. Every mutating service is gated. A hash binds the requested operation, not the current contents of the workspace or authenticated reviewer identity. After approval and before resume, another permitted actor can change state. Inspect the target again, especially for session ending and index scope changes. Files are user-owned and can be altered outside PAIOS; hashes detect some inconsistencies but do not defend against a malicious local account. Do not treat run files as signed audit logs.

Persistence of workflow state and persistence of a service's own effects are separate transactions. A crash or error after an intended write makes the step uncertain. Explicit reconciliation is required; no automatic replay or rollback is claimed. Output limits bound stored results, not service runtime, memory usage or total history size. Read retries are immediate and limited to three additional attempts per execution after an explicit run/resolution.

No autonomous background work, timed scheduling, agent execution, arbitrary command execution, live cancellation, authentication or sandbox is included. This is the deterministic foundation for v5.0 agent coordination.
