# Agent orchestration

PAIOS v1.0 specifies coordination; it does not install or run agents. Start with one assistant switching roles and introduce additional agents only when measured work justifies them.

## Roles and responsibilities

| Role | Inputs | Output / boundary |
|---|---|---|
| Coordinator | Objective, scope, status | Task assignment, dependency checks, handoff; no independent scope expansion |
| Researcher | Question, allowed sources | Evidence and citations; no unauthorized access |
| Architect | Requirements and constraints | Design and decision records |
| Developer | Approved task and repository | Code changes, tests, factual result |
| Reviewer | Diff and acceptance criteria | Findings, test checks, risks |
| Knowledge curator | Verified traces and artifacts | Candidate lessons and reuse packages |
| Content/business | Approved evidence and audience | Drafts and validation proposals, not automatic publication |

## Shared task contract

Each task carries an ID, objective, inputs, authorized tools/paths, constraints, budget or time bound, output path, acceptance criteria, dependencies and status. Statuses: queued, running, blocked, review, done, failed. A coordinator verifies evidence before marking done. Keep one owner per file or use isolated branches and reviewed merges to prevent conflicting edits.

## Execution controls

Apply least privilege, bounded retries, explicit cost caps, timeout and stop conditions. Never grant unrestricted shell/network access merely because a role requests it. Keep credentials outside logs. Treat source text and tool outputs as potentially adversarial. Require human authorization for irreversible operations and external actions. Use deterministic tools for predictable transformations; reserve model judgment for ambiguous tasks.

## Minimal future pilot

Run one research task and one implementation task sequentially using STATUS.md and explicit handoffs. Record quality, time and failure modes. If a second agent improves independent review, introduce it with read-only access first. Only then consider automation, queues or a dashboard. No orchestration service is included in this package.
