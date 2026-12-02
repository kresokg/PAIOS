# PAIOS v7.0 — personal software factory

**Current release:** 7.0.0. Start with the [factory quickstart](20-factory/QUICKSTART_V7.md), [command reference](20-factory/FACTORY_CLI.md), [architecture](20-factory/FACTORY_ARCHITECTURE.md), [production methodology](20-factory/PCVC_PRODUCTION.md) and [AI operations](20-factory/AI_FACTORY_OPERATIONS.md). The new Factory page and CLI coordinate evaluated ideas, nine production stages, accepted task reports, hash-bound evidence gates and PCVC progress. The workflow engine can delegate an explicitly named stage after approval. No new mandatory dependencies or migration of existing schemas. No automatic AI worker launch, test execution, publication or payment. Older release notes below are historical.

---

# PAIOS v6.0 — graphical management environment

**Current release:** 6.0.0. The local browser command center adds ten pages and 50 curated operations on top of existing services and CLI. Start with the [dashboard quickstart](19-dashboard/QUICKSTART_V6.md), [user guide](19-dashboard/DASHBOARD_USER_GUIDE.md), [operation reference](19-dashboard/DASHBOARD_OPERATIONS.md), [architecture](19-dashboard/DASHBOARD_ARCHITECTURE.md) and [security and troubleshooting](19-dashboard/LOCAL_SECURITY_AND_TROUBLESHOOTING.md). Launch with `python3 paios.py dashboard`. No new mandatory runtime dependencies or persisted schema. Older release notes below are historical.

The UI is a single-user local interface with explicit confirmation and existing hash-bound approvals; not full CLI parity, a hosted service, an AI runner, an authentication system or sandbox. The existing CLI remains available. HTTP integration tests passed; the browser smoke test could not navigate localhost due to the managed test environment's browser policy. Real-browser and real-project validation remain outstanding.

---

# PAIOS v5.0 — cooperative multi-agent orchestration

**Current release:** 5.0.0. Start with [orchestration quickstart](18-agents/QUICKSTART_V5.md), [CLI reference](18-agents/ORCHESTRATION_CLI.md), [architecture](18-agents/ORCHESTRATION_ARCHITECTURE.md), [lease recovery](18-agents/LEASES_AND_RECOVERY.md) and [AI agent operations](18-agents/AI_AGENT_OPERATIONS.md). v5 adds a local agent registry, scoped leased tasks, reviewed reports and approval-gated workflow delegation. The external adapter is a manual/cooperative pull-and-report protocol, not an autonomous model runner. The built-in adapter runs two read-only operations. Older release notes below are historical.

---

# PAIOS v4.0 — workflow automation engine

**Current release:** 4.0.0. Start with [workflow quickstart](17-workflows/QUICKSTART_V4.md), [workflow CLI](17-workflows/WORKFLOW_CLI.md), [architecture](17-workflows/WORKFLOW_ARCHITECTURE.md), [recovery](17-workflows/WORKFLOW_RECOVERY.md) and [AI workflow operations](17-workflows/AI_WORKFLOW_OPERATIONS.md). All previous capabilities are preserved. Workflow definitions and run histories are additive local JSON; mutating steps require hash-bound approval. Earlier release descriptions below are historical where superseded.

---

# PAIOS v3.3 — cross-project knowledge accumulation

**Current release:** 3.3.0. Start with [library quickstart](16-library/QUICKSTART_V33.md), [library CLI](16-library/LIBRARY_CLI.md), [library architecture](16-library/LIBRARY_ARCHITECTURE.md), [asset review and reuse](16-library/ASSET_REVIEW_AND_REUSE.md), [AI library workflow](16-library/AI_LIBRARY_WORKFLOW.md) and [master architecture](architecture/MASTER_ARCHITECTURE.md). The additive library catalog records reviewed, hash-bound versions and reuse events. Existing schemas and commands remain compatible; keyword mode remains offline, optional semantic retrieval still requires a model. Older descriptions below are historical where superseded.

---

# PAIOS v1.1 quickstart

## 1. Select your environment
Use [Linux](09-platform-guides/LINUX.md), [Windows](09-platform-guides/WINDOWS.md), [macOS](09-platform-guides/MACOS.md), [Android](09-platform-guides/ANDROID.md), [iOS/iPadOS](09-platform-guides/IOS.md), [cloud](09-platform-guides/CLOUD.md) or [remote server](09-platform-guides/REMOTE_SERVER.md). No installer is required: extract the ZIP into a fresh staging directory, then put the PAIOS folder in your chosen workspace. Use the actual path, not necessarily `~/workspace`.

Suggested logical layout:

```text
workspace/
  ai-native-operating-system/  # extracted PAIOS documents
  projects/
  knowledge/
  library/
  templates/
  content/
  portfolio/
  business/
  archive/
```

## 2. Upgrade from 1.0 (skip for a new installation)
Back up the existing PAIOS and record its current revision. Extract the v1.1 ZIP to a fresh directory. Compare old and new, especially README, QUICKSTART, AGENTS, master index, handbook and changelog. Keep local customizations, merge deliberately, and do not overwrite existing project files. If using Git, commit reviewed changes on a separate branch. Verify links and agent context before switching the active root. Keep the old copy until acceptance checks pass. Roll back by restoring the previous root or reverting the reviewed upgrade, without discarding unrelated edits.

## 3. Connect the AI
Choose the relevant integration in [MASTER_INDEX.md](MASTER_INDEX.md). A chat-only model can use the standalone handbook; a coding agent needs the actual accessible root and project instructions. No AI provider is required by PAIOS itself.

> Apply PAIOS v1.1. Read the PAIOS AGENTS.md and MASTER_INDEX.md at the path I supply, or use the attached handbook. Load the relevant procedure and the current project's instructions and status. Tell me which files you actually accessed and any limitations. Do not change existing projects until I authorize a specific task.

## 4. Start one small project
Follow [first project](11-usage-guides/FIRST_PROJECT.md), or [project initialization](03-operations/PROJECT_INITIALIZATION.md) for your own idea. Use the smallest template that fits, define acceptance criteria, then authorize implementation and verification.

## 5. End and resume
Use [daily workflow](11-usage-guides/DAILY_WORKFLOW.md). Ask for a handoff with actual changes, tests, blockers and next action. Save it yourself if the agent cannot write. On a new device or provider, verify state before continuing.

## 6. Success checklist
- [ ] Files are accessible and backed up; workspace path recorded privately.
- [ ] Agent loaded the intended PAIOS version and project instructions.
- [ ] One small milestone has a clear deliverable and acceptance criteria.
- [ ] Results are verified or explicitly marked untested.
- [ ] Another session can resume using the handoff.
- [ ] No secrets or unauthorized uploads, writes or publications.

PAIOS v1.1 remains a documentation-based framework. No automated installation, sync or orchestration is included.

## v3.1 context engine

- [Quickstart](14-context/QUICKSTART_V31.md)
- [Context CLI contract](14-context/CONTEXT_CLI.md)
- [Context architecture and privacy](14-context/CONTEXT_ARCHITECTURE.md)
- [AI context workflow](14-context/AI_CONTEXT_WORKFLOW.md)

## v3.2 semantic intelligence

- [Quickstart](15-semantic/QUICKSTART_V32.md)
- [Semantic CLI](15-semantic/SEMANTIC_CLI.md)
- [Embedding providers](15-semantic/EMBEDDING_PROVIDERS.md)
- [Architecture and privacy](15-semantic/SEMANTIC_ARCHITECTURE.md)
- [Evaluation and AI workflow](15-semantic/SEMANTIC_EVALUATION.md)

## v3.3 reviewed reusable library

- [Quickstart](16-library/QUICKSTART_V33.md)
- [Library CLI and data contract](16-library/LIBRARY_CLI.md)
- [Architecture, privacy and recovery](16-library/LIBRARY_ARCHITECTURE.md)
- [Review, consolidation and reuse](16-library/ASSET_REVIEW_AND_REUSE.md)
- [AI workflow](16-library/AI_LIBRARY_WORKFLOW.md)
