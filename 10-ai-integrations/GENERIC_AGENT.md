# Generic AI integration contract

**PAIOS v1.1 | Documentation guide**

## Select an operating mode
- Chat-only: attach selected files or paste excerpts; request drafts and handoffs, save them yourself.
- File-capable agent: grant read access to PAIOS and project files, then authorize specific writes.
- Tool-capable agent: additionally authorize scoped test/build commands; consequential actions still require permission.

## Minimum context bundle
`AGENTS.md` from PAIOS, `MASTER_INDEX.md`, relevant procedure, project `AGENTS.md`, `README.md`, `STATUS.md` and relevant decisions. Keep same-name files labeled by origin. Load only what the task needs. If the agent cannot browse folders, upload the handbook plus the relevant project files instead.

## Activation prompt
> Apply PAIOS v1.1 to this task. Read the supplied PAIOS entry point and the relevant project instructions and status. State what you actually accessed and which capabilities you have. Do not modify files until authorized. Preserve scope, verify results and provide a handoff on completion.

## Persistent configuration
Use the provider's documented instruction mechanism or add a short project-specific bootstrap referencing the actual accessible path. Do not assume a nested file is auto-loaded. Verify in a new session. If the PAIOS folder is outside a sandbox, provide approved copies rather than broadening permissions indiscriminately.

## Acceptance test
Ask the assistant to distinguish planning from execution, describe the current next action and produce a handoff. Check the actual file or returned draft; do not trust self-reported persistence alone. Model compliance is not guaranteed. Platform and security rules remain authoritative.
