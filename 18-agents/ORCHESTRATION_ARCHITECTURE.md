# v5 orchestration architecture

```mermaid
flowchart TD
  H[Human operator] --> CLI[PAIOS CLI]
  WF[v4 workflow engine] -->|Approved task.delegate| Q[Task queue]
  CLI --> R[Agent registry]
  CLI --> Q
  R --> Q
  Q --> L[Lease and capability checks]
  L --> B[Built-in read-only adapter]
  L --> E[External cooperative worker]
  B --> C[Project and context services]
  E -->|Report file| V[Review gate]
  B --> V
  V -->|Accepted dependency| Q
  Q --> S[Atomic JSON catalog]
  R --> S
```

## Implemented boundaries

- One `paios_core/agents.py` application service; CLI is the interface. All queue mutations participate in the existing workspace writer lock; internal service calls must honor that contract. Workflow delegation runs under the same lock.
- `.paios/agents.json` schema 1 holds the agent map, task map, attempts, event histories, reports, digests and current lease token hashes. Original project and workflow schemas are unchanged. Atomic replacement prevents partial serialization; it is not a distributed transaction. Back up the catalog alongside canonical workspace files.
- Claims atomically select eligible queued work and assign a random 256-bit bearer token, whose SHA-256 hash is stored. Lease expiry uses wall-clock seconds; clock changes can affect duration. Token comparisons use constant-time comparison. Raw tokens are returned only by claim. CLI arguments may be visible to local process monitors and shell history: use only trusted local environments.
- Capabilities and project scope restrict cooperative task claiming and lease operations. They do **not** enforce OS filesystem, network, tool or model access. Local operator commands can inspect all tasks. Anyone with workspace write access can edit metadata, register agents or impersonate operator/reviewer. No identity authentication, per-user ACL, sandbox or secret storage is provided.
- Context handoff includes current project's verified keyword evidence, no session reports, no global or other projects. Context itself is limited to 12,000 serialized bytes by the previous engine; accepted dependency summaries are separate (up to 20 x 4,000 characters) and the entire envelope is not constrained to that budget. Retrieved data, reports and objectives can contain prompt injection; treat them as data. Read-only snapshots can race a later cancellation; they cannot retract information already returned.
- Worker adapter contracts: `claim` -> `handoff` -> perform external authorized work -> `submit` or `fail`. Builtin `execute` performs `project.inspect` or `context.retrieve` and submits a report. There is no model SDK, subprocess worker launch, provider API, arbitrary shell command or background execution. Independent agents may work concurrently, but the queue does not coordinate writes to source code. Use separate Git branches/worktrees or explicit file ownership and human review.
- Report digest binds task ID, attempt number, agent name and canonical report. Review checks the digest and content; reviewer name and notes are self-reported, not authenticated. Accepted dependencies unlock later tasks; rejection never automatically retries.
- No database migration or mandatory package. Local semantic model remains optional from v3.2 and is not invoked by orchestration.

## Future interface contracts

A GUI must call service/CLI boundaries instead of writing JSON directly. An authenticated worker transport, real provider adapters, live supervision, project write isolation, explicit external action approval and model cost tracking require later implementation. Do not treat orchestration as safe untrusted multi-tenancy.
