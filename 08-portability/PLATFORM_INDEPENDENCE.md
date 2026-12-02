# Platform independence

**PAIOS v1.1 | Documentation guide**

## Architecture contract
PAIOS is a documentation-based operating framework. Core methods, workflows, templates and instructions do not require a particular OS, programming language, AI model or cloud service. The current directory layout is retained for compatibility. The platform and integration guides are documentation adapters, not executable implementations.

```mermaid
flowchart TD
  A[Core methods and instructions] --> B[Project and workspace conventions]
  B --> C[AI integration adapter]
  B --> D[Platform adapter]
  C --> E[Authorized tools and execution]
  D --> E
  E --> F[Local or approved remote workspace]
```

| Layer | Portable contract | Environment-specific detail |
|---|---|---|
| Core | Markdown, EHAIP, PCVC | None required |
| Workspace | Logical folders and project state | Actual root path and permissions |
| AI integration | Objective, instruction entry point, handoff | How a tool loads context, file limits |
| Execution | Authorized actions, verification, logs | Shell, runtime, filesystem, network |
| Storage | User-owned exportable files | Backup and sync implementation |

## Portability rules
- Store links relative to the document or repository where practical. In prompts, substitute the actual absolute workspace path when the agent needs one.
- Prefer UTF-8 Markdown, LF line endings, lowercase kebab-case for new project names, and filenames without Windows-reserved characters or case-only differences.
- Avoid mandatory symlinks, absolute machine paths, executable bits, shell-specific scripts or provider-specific metadata in the core. Preserve existing framework-specific source layouts.
- Keep credentials in an OS credential store or approved secret manager, never in the portable repository.
- Keep OS/provider instructions thin: reference canonical procedures rather than fork them.
- Portable files do not guarantee identical agent output, direct local filesystem access, cross-session memory, or identical automation. Verify each integration.

## Configuration (manual, v1.1)
Record actual workspace root, PAIOS directory, current project, agent/provider, allowed paths, storage classification and sync choice in a private local note. Do not copy secrets into that note. These settings are descriptive; no runtime reads them automatically.

## Future executable adapter contract (proposed)
A platform adapter would resolve workspace paths, inspect permissions, and implement safe file operations; an AI adapter would load task context and normalize results/handoffs. Both must expose capability checks, dry-run planning where appropriate, and failure reporting. Future automation must not depend on paid services for the core manual workflow.

## Acceptance test
Copy a small project and the core files to another environment. Resolve the actual root, load AGENTS.md and STATUS.md, inspect the next action, make an authorized small change, verify it, save a handoff, and reopen it in the first environment. Record failures instead of claiming compatibility.

See [design principles](DESIGN_PRINCIPLES.md), [platform guides](../MASTER_INDEX.md), and [switching agents](../11-usage-guides/SWITCHING_AI_AGENTS.md).
