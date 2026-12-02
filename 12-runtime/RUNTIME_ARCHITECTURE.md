# Runtime architecture

PAIOS 2.1 is a local executable workspace manager built on the documentation-first core of 1.1. The runtime is deliberately a modular Python standard-library program. No database server, dependency installation, network service, LLM or credentials are required.

```mermaid
flowchart TD
  U[User or authorized AI agent] --> C[CLI / paios.py]
  C --> M[Workspace configuration]
  C --> P[Project manager and templates]
  C --> S[Session state and handoffs]
  C --> A[Asset registry]
  C --> D[Read-only doctor]
  P --> F[Local filesystem]
  S --> F
  A --> F
  K[PAIOS 1.1 methodology documents] --> U
```

## Storage contract

```text
workspace/
  .paios/
    runtime.lock            # persistent lock target
    config.json
    assets.json             # created on first asset registration
  projects/
    example/
      .paios/
        project.json
        sessions.json       # created on first session start
      README.md
      AGENTS.md
      STATUS.md
      src/                  # depends on chosen template
  knowledge/
  library/
  templates/
  research/
  content/
  portfolio/
  business/
  archive/
```

All metadata JSON is UTF-8, schema 1. Config stores creation timestamp and version. Project metadata stores name, origin, template and description. Session state stores one active session (or null) and a history array; each completed record includes an ID, objective, timestamps, reported results and next action. Asset registry stores IDs, project-relative paths, type, description and unreviewed status. Paths in the registry are relative; context output contains resolved absolute paths for the current machine. STATUS.md is a human-editable starter document; the runtime does not overwrite it. CLI session metadata is authoritative for CLI session state.

## Safety and consistency

Writes of JSON use a temporary file in the same directory and atomic replacement where the filesystem supports it. A single command may still leave partial directories if interrupted. Initialization is repeatable; inspect an interrupted project creation before adopting it. Existing project documents are not replaced. Unsafe relative paths and symlink descendants are refused; this is a basic guardrail, not a sandbox against hostile local processes, hard links, junctions or races. Cooperative cross-process writer locking now serializes participating CLI mutations. Read-only commands do not lock; multi-file transactions are not implemented. Do not mix v2.0 writers, direct metadata writes or simultaneous sync clients. Back up files before migration.

## Boundaries

The CLI does not interpret natural-language prompts, automatically load an AI provider, generate code, audit secrets, execute tests on behalf of projects, index knowledge semantically, orchestrate agents or perform monetization. Agents may use CLI commands with user-granted tool permissions and the accompanying instruction files. Cross-platform design uses pathlib and standard Python; actual tests are reported separately. Future runtime additions should maintain local-first operation, portable data formats, backward-compatible schemas where practical, and explicit permissions.

See [master architecture](../architecture/MASTER_ARCHITECTURE.md) for the module boundaries and future design.
