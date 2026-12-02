# Testing strategy

Run `python -m unittest discover -s runtime-tests -v` from the distribution. Tests use disposable workspaces. See `TEST_REPORT.txt` for release evidence. Test the public CLI separately from service internals.

Release gates: all original v2.0 tests; version and entry-point smoke checks; simultaneous session starts permit exactly one active session; simultaneous asset registrations retain every successful record; duplicate project races reject extra creators; lock timeout is bounded and does not mutate state; process exit releases the lock; invalid/symlink paths fail without touching targets; existing schema 1 data survives the upgrade. Check archive and local Markdown links.

Future CI matrix: Linux, Windows, macOS; Python 3.9 minimum and current supported Python. Test local filesystems before claiming compatibility. Include interruption, missing files, corrupt state, empty and large projects, resource limits and migration rollback. Indexing tests should cover deleted/changed files, private exclusions and provenance; workflow tests should cover cancellation, retries and denied approvals. Manual real-project use remains a separate release signal. Do not claim unrun tests passed.


v3.1 adds regression cases for relevance, scope, stale sources, budget including Unicode escaping, privacy, asset provenance, fallback retrieval and read-only behavior. Test real agent usage separately.

V3.2 adds deterministic provider tests for synonym ranking, cache reuse, source checks, scope, privacy, vector bounds, failure recovery, context budget, labeled evaluation and HTTP loopback transport. Real model inference and hosted endpoints must be tested separately; mock ranking scores do not establish learned-model quality.


v3.3 adds library lifecycle, digest mismatch, exclusion, duplicate, no-overwrite, dependency closure, catalog-write failure, stale context and orphan tests. Real-world multi-device use remains unvalidated.


## v4.0 update

v4.0 adds workflow tests for input validation, gates, retry, conditions, interruption, cancellation, and context integration. Real-project usage and cross-platform tests remain outstanding.

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v6.0 dashboard update

v6 requires HTTP boundary tests, shared-dispatch parity, approval and mutation checks, and real-browser smoke tests. The 15 HTTP tests passed; a Playwright smoke test is bundled but local navigation was blocked by the managed browser policy during this build. Do not claim UI interaction or accessibility certification until independently verified.


## v7.0 update

Factory tests cover full synthetic lifecycle, scope, hash-bound gates, review hold/rework, failed/unrun verification, reservation recovery and workflow integration. Real-project evidence and production user acceptance remain required.
