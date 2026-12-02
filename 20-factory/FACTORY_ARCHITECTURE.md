# Factory architecture and persistence

```mermaid
flowchart TD
  A[Idea registry and evaluation] --> P[Production pipeline]
  P --> D[Stage delegation]
  D --> T[Existing leased task queue]
  T --> R[Accepted task report]
  R --> G[Evidence fingerprint and human quality gate]
  G -->|accept| P
  G -->|hold or rework| D
  P --> E[Evidence and PCVC progress report]
  K[Knowledge, context and reusable library] --> T
  W[Approval-gated workflow engine] --> D
  UI[CLI and local browser] --> P
```

The additive canonical `.paios/factory.json` schema 1 holds `ideas` and `productions` maps keyed by slug. Each production snapshots an evaluated idea, references one registered project and a fixed `pcvc-v1` template with nine ordered stages. Stages hold reserved task IDs, assignment, review history and rework history. No project, session, library, workflow, index or orchestration schema conversion. Existing task queue remains authoritative for task execution and reviews. No factory catalog is created by read-only commands.

All mutating entrypoints hold the existing cooperative workspace writer lock. Factory delegation reserves a UUID in its catalog before inserting the task in the agent catalog. If the task insertion fails, retry with the same assignment; if the task exists it is returned rather than duplicated. This is a reservation protocol, not a transaction spanning two files. If the catalog is lost/corrupt, restore a consistent backup; do not hand-edit task IDs. Other operations use atomic JSON replacement. External actors can bypass cooperative locks; no hostile-filesystem protection or authenticated reviewer identities.

Each gate fingerprints production/project/stage, task ID, accepted report digest, sorted evidence paths, file lengths and SHA-256 hashes. Acceptance rechecks the digest and source bytes. Evidence is not copied into the factory catalog. Use ordinary nonempty UTF-8 project-relative files (max 1 MiB per file, 12 per review); hidden, symlink, ignored, common secret and private paths are refused. Basic secret heuristics are not complete DLP. Evidence paths and review notes can themselves be sensitive. Local review never transmits data; external workers remain separately authorized.

`factory report` checks historical evidence against current files and task report. `complete` means all stages accepted historically, not production release certification. Changed or missing evidence is flagged, not silently rewritten. There is no automatic reopening of an accepted stage; start a separate project for another production or use normal tasks outside this pipeline. Rework of the current stage preserves prior task records. Verify acceptance requires an operator-attested passed outcome, not a test runner or automatic proof. Human review must check substantive correctness and scope.

Back up factory.json along with agents.json, other canonical metadata, and source files. Stop all PAIOS writers first. To roll back use the original release against a backup; v6 ignores factory metadata but cannot understand it. Do not use v6 to mutate active factory task state. Existing knowledge index is derived and can be rebuilt using approved scopes. Existing v3.3 library promotion remains separately reviewed and is never implicit.
