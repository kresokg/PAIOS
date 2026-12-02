# Leases, review and recovery

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> leased: claim, dependencies accepted
  leased --> leased: renew before expiry
  leased --> submitted: execute or submit
  submitted --> accepted: operator accepts digest
  submitted --> rejected: operator rejects digest
  leased --> failed: worker reports failure
  leased --> expired: elapsed lease + operator recovery
  rejected --> queued: operator retry
  failed --> queued: operator retry
  expired --> queued: operator retry
  queued --> cancelled
  leased --> cancelled
  submitted --> cancelled
  accepted --> [*]
  cancelled --> [*]
```

A task stays `leased` after its expiration until explicitly recovered. `task show` reports `lease_expired`. Expired tokens cannot renew, submit, execute or retrieve a new handoff. No replacement worker is assigned until the operator inspects effects, records recovery notes, then explicitly retries. Retry creates a fresh lease on the next claim and retains history. Failed or rejected tasks also require explicit retry notes and inspection of any external effects. Up to five claims per task. If you need a materially changed task, cancel it and delegate a new one; existing dependencies are immutable.

Before accepting a report, inspect changed files, actual test output, sources and limitations. Read `task show`, compare the reported hash, and review the exact attempt. An accepted report may still contain mistakes; independent evidence matters. Downstream tasks only become claimable when all dependencies are accepted. If a dependency is cancelled, cancel/recreate blocked downstream tasks with corrected prerequisites.

Cancellation invalidates a lease in PAIOS. It does not stop a running external AI process, undo edits, prevent network calls or revoke already delivered context. Stop the worker separately and inspect side effects. Disabling an agent has similar limitations. An assigned task for a disabled worker should be cancelled and re-delegated if needed.

If a process dies before the catalog commit, inspect state with `task show`. If a lease token is lost, wait for the lease to expire (or cancel) and reconcile before retry. Do not print tokens in reports. If a workflow delegation fails or is interrupted, inspect `task list` and the run snapshot before `workflow resolve` to avoid duplicate task creation; workflow and task catalog are separate commits.

Backup: stop participating writers, back up all workspace data including `.paios/agents.json` and workflow records. If catalog corruption occurs, preserve the damaged file and restore a verified backup, then inspect external effects before resuming. No automatic rollback or distributed coordination. A stale backup may resurrect old leases; never trust old lease tokens after restore, cancel/reconcile affected work.
