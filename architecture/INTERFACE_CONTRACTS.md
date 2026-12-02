# Interface contracts

## Supported public interface

`python paios.py [--workspace PATH] [--json] [--lock-timeout SECONDS] COMMAND ...` and `python -m paios_core` from the distribution directory. Existing v2.0 subcommands, flags and response keys are retained. The version field is 3.3.0; config's creation-version field is historical. Successful commands return JSON on stdout and exit 0. Domain/OS failures return a diagnostic on stderr and exit 1. Parser usage failures exit 2. `doctor` returns JSON and exits 1 if checks fail. Help/version produce text. `--json` controls compactness, not content.

## Internal boundary (provisional)

Services take `workspace: Path` and a request object with command fields; return a dict or raise `common.Error` / OS exceptions. They do not acquire locks independently: the CLI dispatch boundary acquires `workspace_lock` before mutations. Calling services directly requires equivalent locking and validation. `ObjectStore.read(path) -> dict` and `write(path, data) -> None` define path-keyed JSON persistence; `JsonStore` implements them. This is not a general database abstraction or plug-in loader.

## Retrieval contract (current and proposed)

Implemented CLI equivalents of `index(scope, options) -> IndexReport` and `search(query, filters, limit) -> SearchHit[]` where each hit includes source path, stable document ID, excerpt, rank, indexed timestamp and content hash. `retrieve_context(task, budget, scope) -> ContextBundle` with provenance and omissions. No external API access by default; validate scopes and enforce limits. Future workflow contracts require explicit run IDs, idempotency keys, step state, approval records and cancellation semantics. Version contracts before exposing a stable API.

The actual v3.0 public contract is [knowledge CLI](../13-knowledge/KNOWLEDGE_CLI.md). The v3.1 CLI implements the task-specific context contract: [context CLI](../14-context/CONTEXT_CLI.md). Internal service APIs are provisional.

The v3.2 additive [semantic CLI contract](../15-semantic/SEMANTIC_CLI.md) defines cache, search, related, evaluation and optional context modes. HTTP provider operations are explicit exceptions to the offline default.


The additive [library contract](../16-library/LIBRARY_CLI.md) defines version identity, review state and structured reuse records. `library verify` returns JSON and exits 1 on failed integrity checks.


## v4.0 update

Workflow schema 1 and CLI contract: [workflow CLI](../17-workflows/WORKFLOW_CLI.md). Workflow steps use existing service interfaces; external agent adapters are not implemented.

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v6.0 dashboard update

The local dashboard uses a fixed operation schema and `cli.execute` shared dispatch. See [dashboard architecture](../19-dashboard/DASHBOARD_ARCHITECTURE.md). `confirm: true` is required for writes; existing digest checks remain authoritative. The UI API is private to the local application, not a stable public integration contract.


## v7.0 update

Factory mutation calls hold workspace lock. Workflow `factory.delegate` takes name, expected stage and optional agent; task insertion reserves an ID first. `factory inspect` and review bind source evidence and accepted report hash.
