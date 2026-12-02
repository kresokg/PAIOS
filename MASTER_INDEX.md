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

# Master index

Use `AGENTS.md` as the AI entry point and `QUICKSTART.md` as the human entry point. `PAIOS_HANDBOOK.md` provides a standalone explanation. Load only relevant modules to conserve context.

| Layer | Document | Use when |
|---|---|---|
| Cognitive | [EHAIP](00-foundations/EHAIP.md) | Learning, exploring, continuing, designing |
| Strategic | [PCVC](00-foundations/PCVC.md) | Turning project work into multiple assets |
| Instruction | [Global AI instructions](01-instructions/GLOBAL_AI_INSTRUCTIONS.md) | Configuring or transferring an assistant |
| Organizational | [Workspace protocol](01-instructions/PROJECT_WORKSPACE_PROTOCOL.md) | Creating or maintaining directories |
| Organizational | [Workspace organization](02-organization/WORKSPACE_ORGANIZATION.md) | Designing the overall environment |
| Structural | [Project templates](02-organization/PROJECT_TEMPLATES.md) | Selecting a project layout |
| Operational | [Lifecycle](03-operations/PROJECT_LIFECYCLE.md) | Moving from idea to release |
| Operational | [Initialization](03-operations/PROJECT_INITIALIZATION.md) | Starting a new project |
| Operational | [Migration](03-operations/PROJECT_MIGRATION.md) | Integrating existing repositories |
| Knowledge | [Asset extraction](04-knowledge/ASSET_EXTRACTION_PROTOCOL.md) | Promoting reusable assets |
| Knowledge | [Collaboration trace](04-knowledge/AI_COLLABORATION_TRACE.md) | Recording decisions and handoffs |
| Knowledge | [Knowledge accumulation](04-knowledge/KNOWLEDGE_ACCUMULATION.md) | Maintaining a cross-project library |
| Economic | [Content extraction](05-value-creation/CONTENT_EXTRACTION_PROTOCOL.md) | Writing or showcasing real work |
| Economic | [Project evaluation](05-value-creation/PROJECT_EVALUATION.md) | Selecting and reviewing projects |
| Automation | [Agent orchestration](06-automation/AGENT_ORCHESTRATION.md) | Coordinating tools and agent roles |
| Evolution | [Continuous improvement](07-evolution/CONTINUOUS_IMPROVEMENT.md) | Revising the methodology |
| Evolution | [Implementation roadmap](07-evolution/IMPLEMENTATION_ROADMAP.md) | Introducing PAIOS in stages |

## Templates

- [Project brief](templates/PROJECT_BRIEF.md)
- [Project instructions](templates/PROJECT_AGENTS.md)
- [Session status](templates/STATUS.md)
- [Decision record](templates/DECISION.md)
- [Trace entry](templates/TRACE.md)
- [Reusable asset record](templates/ASSET.md)
- [Project review](templates/PROJECT_REVIEW.md)

The full foundation documents are preserved from the previous discussion. Operational rules are more specific and should be used in preference to general examples when applying the starter system. Higher-priority tool policies and current authorized project constraints still apply.

## v1.1 documentation

### Portability

- [Backup and recovery](08-portability/BACKUP_AND_RECOVERY.md)
- [Cross-device synchronization](08-portability/CROSS_DEVICE_SYNC.md)
- [Data ownership and privacy](08-portability/DATA_OWNERSHIP.md)
- [Design principles](08-portability/DESIGN_PRINCIPLES.md)
- [Platform independence](08-portability/PLATFORM_INDEPENDENCE.md)

### Platform guides

- [Android usage](09-platform-guides/ANDROID.md)
- [Cloud development environments](09-platform-guides/CLOUD.md)
- [iOS and iPadOS usage](09-platform-guides/IOS.md)
- [Linux setup (including Ubuntu)](09-platform-guides/LINUX.md)
- [macOS setup](09-platform-guides/MACOS.md)
- [Remote server setup](09-platform-guides/REMOTE_SERVER.md)
- [Windows setup](09-platform-guides/WINDOWS.md)

### AI integrations

- [ChatGPT integration](10-ai-integrations/CHATGPT.md)
- [Claude chat integration](10-ai-integrations/CLAUDE.md)
- [Claude Code integration](10-ai-integrations/CLAUDE_CODE.md)
- [Codex integration](10-ai-integrations/CODEX.md)
- [Gemini integration](10-ai-integrations/GEMINI.md)
- [Generic AI integration contract](10-ai-integrations/GENERIC_AGENT.md)
- [Local LLM integration](10-ai-integrations/LOCAL_LLM.md)

### Usage guides

- [Daily operating workflow](11-usage-guides/DAILY_WORKFLOW.md)
- [Your first PAIOS project: startup intelligence prototype](11-usage-guides/FIRST_PROJECT.md)
- [Multi-device workflow](11-usage-guides/MULTI_DEVICE_WORKFLOW.md)
- [Switching AI agents](11-usage-guides/SWITCHING_AI_AGENTS.md)
- [Troubleshooting](11-usage-guides/TROUBLESHOOTING.md)

## v2.1 architecture documents

- [Architectural Principles](architecture/ARCHITECTURAL_PRINCIPLES.md)
- [Data Architecture](architecture/DATA_ARCHITECTURE.md)
- [Development Roadmap](architecture/DEVELOPMENT_ROADMAP.md)
- [Interface Contracts](architecture/INTERFACE_CONTRACTS.md)
- [Master Architecture](architecture/MASTER_ARCHITECTURE.md)
- [Module Specifications](architecture/MODULE_SPECIFICATIONS.md)
- [Security Architecture](architecture/SECURITY_ARCHITECTURE.md)
- [System Vision](architecture/SYSTEM_VISION.md)
- [Technical Decisions](architecture/TECHNICAL_DECISIONS.md)
- [Testing Strategy](architecture/TESTING_STRATEGY.md)
- [Versioning Strategy](architecture/VERSIONING_STRATEGY.md)

## v3.0 knowledge engine

- [Quickstart](13-knowledge/QUICKSTART_V3.md)
- [Commands and output](13-knowledge/KNOWLEDGE_CLI.md)
- [Scope and privacy](13-knowledge/INDEX_PRIVACY.md)
- [Maintenance and recovery](13-knowledge/KNOWLEDGE_MAINTENANCE.md)
- [AI retrieval workflow](13-knowledge/AI_RETRIEVAL.md)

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
