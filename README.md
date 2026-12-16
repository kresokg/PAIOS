# PAIOS — Personal AI-Native Operating System

**Version 7.0.0** · local, documentation-driven project workspace and personal software factory

PAIOS organizes AI-assisted learning, development, research and entrepreneurship around projects that accumulate working software, knowledge, reusable assets and opportunities. It combines a methodology (instructions, procedures and templates that any AI agent can read) with a local Python runtime (`paios.py`) for workspaces, projects, sessions, knowledge retrieval, workflows, agent coordination, a browser dashboard and a software factory.

PAIOS is **not** a Linux replacement, a hosted service or an autonomous AI runner. It never launches AI workers, runs tests, publishes or pays on its own; mutating steps require explicit, hash-bound human approval.

## Requirements

- Python 3.9+ (tested on Linux)
- No mandatory third-party dependencies
- Optional: `sentence-transformers`, only for semantic retrieval (keyword retrieval works offline without it)

## Quick start

```bash
python3 paios.py --version      # 7.0.0
python3 paios.py init           # create or repair a workspace
python3 paios.py doctor         # read-only health check
python3 paios.py dashboard      # local browser command center
python3 paios.py --help         # all commands
```

Commands: `init`, `doctor`, `config`, `project`, `session`, `context`, `asset`, `knowledge`, `semantic`, `library`, `workflow`, `agent`, `task`, `factory`, `dashboard`. Use `--workspace PATH` (or `PAIOS_WORKSPACE`) to pick the workspace and `--json` for compact machine-readable output.

For the methodology side, read [QUICKSTART.md](QUICKSTART.md), load [AGENTS.md](AGENTS.md) into your AI agent's context, and use [MASTER_INDEX.md](MASTER_INDEX.md) to load only the procedure a task needs.

## Tests

```bash
python3 -m unittest discover -s runtime-tests -v
```

149 tests across 10 suites (agents, architecture, cli, dashboard, factory, knowledge, library, retrieval, semantic, workflows). `pytest runtime-tests` also works if pytest is installed.

## Repository layout

| Path | Contents |
| --- | --- |
| `paios.py` | CLI entry point |
| `paios_core/` | Runtime package (CLI, storage, knowledge, semantic, library, workflows, agents, dashboard, factory) |
| `runtime-tests/` | Unit and integration tests |
| `00-foundations/` – `11-usage-guides/` | Methodology: foundations, instructions, organization, operations, knowledge, value creation, automation, evolution, portability, platform guides, AI integrations, usage guides |
| `12-runtime/` – `20-factory/` | Per-module documentation for the runtime (see below) |
| `architecture/` | Master architecture, principles, data, security, interfaces, testing and versioning |
| `templates/` | Reusable document templates |
| `examples/` | Example agents, dashboard, factory and workflow definitions |
| `docs/release/` | Release handbook and quickstart |
| `PAIOS_HANDBOOK.md` | Full explanation of the system |
| `CHANGELOG.md` | Release history from 1.0.0 to 7.0.0 |

## Module documentation

| Module | Start with |
| --- | --- |
| Factory | [Quickstart](20-factory/QUICKSTART_V7.md) · [CLI](20-factory/FACTORY_CLI.md) · [Architecture](20-factory/FACTORY_ARCHITECTURE.md) · [Production methodology](20-factory/PCVC_PRODUCTION.md) · [AI operations](20-factory/AI_FACTORY_OPERATIONS.md) |
| Dashboard | [Quickstart](19-dashboard/QUICKSTART_V6.md) · [User guide](19-dashboard/DASHBOARD_USER_GUIDE.md) · [Operations](19-dashboard/DASHBOARD_OPERATIONS.md) · [Security](19-dashboard/LOCAL_SECURITY_AND_TROUBLESHOOTING.md) |
| Agents | [Quickstart](18-agents/QUICKSTART_V5.md) · [CLI](18-agents/ORCHESTRATION_CLI.md) · [Leases and recovery](18-agents/LEASES_AND_RECOVERY.md) |
| Workflows | [Quickstart](17-workflows/QUICKSTART_V4.md) · [CLI](17-workflows/WORKFLOW_CLI.md) · [Recovery](17-workflows/WORKFLOW_RECOVERY.md) |
| Library | [Quickstart](16-library/QUICKSTART_V33.md) · [CLI](16-library/LIBRARY_CLI.md) · [Review and reuse](16-library/ASSET_REVIEW_AND_REUSE.md) |
| Semantic search | [Quickstart](15-semantic/QUICKSTART_V32.md) · [CLI](15-semantic/SEMANTIC_CLI.md) · [Embedding providers](15-semantic/EMBEDDING_PROVIDERS.md) |
| Context | [Quickstart](14-context/QUICKSTART_V31.md) · [CLI](14-context/CONTEXT_CLI.md) |
| Knowledge | [Quickstart](13-knowledge/QUICKSTART_V3.md) · [CLI](13-knowledge/KNOWLEDGE_CLI.md) · [Privacy](13-knowledge/INDEX_PRIVACY.md) |
| Runtime core | [12-runtime/](12-runtime/) |
| Portability | [Platform independence](08-portability/PLATFORM_INDEPENDENCE.md) · [Design principles](08-portability/DESIGN_PRINCIPLES.md) |

## Known limits

- The dashboard is a single-user local interface, not full CLI parity, an authentication system or a sandbox.
- The external agent adapter is a manual pull-and-report protocol, not an autonomous model runner.
- Platform and AI-provider guides are instructions, not installed or tested adapters.
- Real-browser and real-project validation are still outstanding.

## Privacy

Keep personal notes, private research, confidential client data and raw AI conversations out of this repository. Runtime state and caches (`.paios/`, `*.sqlite`, `*.db`) are git-ignored. Review all files before sharing with another provider or making the repository public. Cloud AI usage may involve data transfer.

## License

PAIOS and its documentation are free to use, modify, and redistribute under the [MIT License](LICENSE), including for commercial purposes. Include the copyright and permission notices in all copies or substantial portions of PAIOS.

Record meaningful changes in [CHANGELOG.md](CHANGELOG.md).
