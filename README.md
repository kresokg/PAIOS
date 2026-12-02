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

# Personal AI-Native Operating System (PAIOS)

**Version:** 1.1.0 · **Status:** starter documentation and instruction system

PAIOS organizes AI-assisted learning, development, research and entrepreneurship around projects that accumulate working software, knowledge, reusable assets and opportunities. It is not a Linux replacement, a running agent service or a promise of autonomous execution.

## Start here

1. Read [QUICKSTART.md](QUICKSTART.md) and set up your workspace.
2. Load [AGENTS.md](AGENTS.md) into your AI agent's context; configure automatic loading if your tool supports it.
3. Use [MASTER_INDEX.md](MASTER_INDEX.md) to load only the procedure relevant to your task.
4. Begin one small project using [PROJECT_INITIALIZATION.md](03-operations/PROJECT_INITIALIZATION.md).
5. Save a session handoff before stopping. Resume from that handoff next time.

For a complete explanation, see [PAIOS_HANDBOOK.md](PAIOS_HANDBOOK.md). The foundation documents preserve the earlier frameworks. The operational documents and templates are new specifications, not evidence that the procedures have been tested in production.

## Public vs private

Keep this methodology repository separate from application repositories. Personal notes, private research, confidential client data and raw AI conversations belong in access-controlled storage, not a public Git repository. The earlier personal conversation analysis is intentionally excluded from this portable package. Review all files before sharing with another provider or publishing them.

## License and maintenance

No third-party code or license is supplied. Choose an appropriate license before distributing your own modifications. Record meaningful changes in [CHANGELOG.md](CHANGELOG.md); test the workflow on a real project before adding complexity.

## Cross-platform and AI integrations (v1.1)
The core works with any environment capable of reading text. The new [platform independence](08-portability/PLATFORM_INDEPENDENCE.md) and [design principles](08-portability/DESIGN_PRINCIPLES.md) guides define portability requirements. The [master index](MASTER_INDEX.md) lists seven platform guides, seven AI integrations, five usage guides and five portability guides. Use the [quickstart](QUICKSTART.md) for fresh setup or a non-destructive upgrade. Platform and provider guides are instructions, not installed or tested adapters. The canonical files remain user-controlled; cloud AI usage may involve data transfer.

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
