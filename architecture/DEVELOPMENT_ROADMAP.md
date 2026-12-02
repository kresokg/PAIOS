# Development roadmap and release gates

| Release | Scope | Exit criteria |
|---|---|---|
| 2.1 | Modular runtime, writer lock, contracts | Legacy CLI regressions, concurrency checks, old workspace read/write, documented boundaries |
| 3.0 (implemented) | Local knowledge index and full-text search | Explicit index scope, incremental update/delete, provenance, corrupt-index recovery, no external API |
| 3.1 (implemented) | Context retrieval | Bounded output, source references, task relevance tests, no secret inclusion by default |
| 3.2 (implemented; model validation pending) | Optional semantic/hybrid retrieval | Provider adapter, explicit consent, offline keyword fallback, evaluation harness; learned-model quality must be validated on real data |
| 3.3 (implemented) | Reviewed cross-project reuse | Asset provenance, duplicate handling, review/promotion workflow |
| 4.0 (implemented) | Workflow engine | Declarative step schema, state transitions, cancellation, retry policy and approvals |
| 5.0 (implemented; real-agent validation pending) | Agent orchestration | Capability-scoped workers, task leases, concurrency tests, human approval gates |
| 6.0 (implemented; browser validation pending) | Graphical interface | Shared service dispatch, curated local UI, guarded access, HTTP integration tests; real browser and accessibility validation pending |
| 7.x | Personal software factory | End-to-end project lifecycle, actual usage metrics and failure recovery |

Do not start a later phase solely because AI can generate it quickly. First dogfood the current release on a real project and record blockers. v3.2 implements optional semantic/hybrid retrieval and an evaluation harness; real-model validation and workflows remain outstanding. Review these gates before merging changes; preserve a releasable main branch.


v3.3 implements explicit review, provenance, versioning, exact duplicate detection and cross-project reuse. Real-project validation remains required. Next v4.0: declarative workflow runtime with explicit steps, approval boundaries, persistent run state, bounded retries and cancellation.


## v4.0 update

v4.0 is implemented with sequential workflows, scope-bound local operations, approval gates, run persistence and recovery. No live cancellation, scheduling, parallel execution or AI worker dispatch. Next planned v5.0: capability-scoped multi-agent orchestration, leases, worker handoffs and approval controls. Validate v4.0 in real projects first.

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.

Next v6.0: local graphical management environment over existing services, with no direct state writes, local-only defaults, explicit approvals, safe access and GUI/CLI parity tests. Real-agent and real-project validation remains a release-quality goal, not a completed test.

## v6.0 implementation update

The local command center is implemented. See [quickstart](../19-dashboard/QUICKSTART_V6.md) and [operation reference](../19-dashboard/DASHBOARD_OPERATIONS.md). Next planned v7.0: integrated project lifecycle and PCVC software factory, using existing workflows, knowledge and cooperative agent queue; retain human approvals and distinguish delegation from execution. Before that release, exercise v6.0 on a real project, test actual browser interactions, and validate external worker and semantic-model integrations.


## v7.0 update

v7.0 implements the deterministic factory lifecycle. Next: v7.1 validation and reliability, real-project dogfooding, browser/accessibility verification, real external worker and semantic-model integration. Do not treat further version increments as a substitute for real usage.
