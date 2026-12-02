# PAIOS v3.1 — task-specific context quickstart

PAIOS v3.1 adds local task-driven context assembly. It retains all v3.0 commands and workspace formats. Python 3.9+ is the intended runtime; no third-party packages, model downloads, subscriptions or API keys are required. Linux has been tested; other platforms are intended to work but not independently verified.

## Install or upgrade

1. Stop PAIOS processes and back up your workspace, including private metadata and your customized PAIOS instructions. Extract this distribution to a separate directory; do not overwrite existing projects.
2. Open a terminal in the extracted `PAIOS/` folder. Run `python3 paios.py --version` (expected `3.1.0`). On Windows use `py -3` or the appropriate installed Python command instead of `python3`.
3. For a fresh workspace, run `python3 paios.py init`. For an existing workspace, run `python3 paios.py --workspace ~/workspace doctor` and `python3 paios.py --workspace ~/workspace project list`. Substitute your actual root. No metadata or index migration is required. Keep v3.0 as a rollback option; never operate competing versions as writers simultaneously.

## First project

If `startup-intelligence` does not already exist:

```bash
python3 paios.py project new startup-intelligence --template agentic
```

Create useful documents in its `docs/` or `architecture/` directory, for example a Markdown note about data collector design. Explicitly approve the indexing scope:

```bash
python3 paios.py knowledge index --project startup-intelligence
python3 paios.py context startup-intelligence --task "Design a reusable data collector"
```

The second command prints compact JSON with the current task, project state, latest session handoff when available, instruction file references, index status and relevant evidence. It does not execute the task or contact AI. Sources must be unchanged since indexing to be included. Read the resulting package before supplying it to an agent.

## Use cross-project knowledge

Only if all those sources are approved, index the selected projects and global knowledge together:

```bash
python3 paios.py knowledge index --project startup-intelligence --project osint-platform --global
python3 paios.py context startup-intelligence --task "Design a reusable data collector" --include-project osint-platform --include-global --budget 12000 --limit 8
```

The example assumes `osint-platform` is already registered. Each indexing operation replaces its previous scope. Context retrieval never expands the index or authorizes data sharing. It defaults to the current project, even if an all-project index exists.

## Save a reviewed handoff

```bash
python3 paios.py context startup-intelligence --task "Design a reusable data collector" --no-session --budget 8000 > context-review.json
```

Redirection can overwrite the named file; choose a fresh private destination. Review the output and remove confidential details before uploading or pasting it into a chat. A chat-only model cannot automatically access referenced source files. A coding agent with authorized filesystem access can open those files itself. `--no-session` omits session reports, not the task or project description. Do not send sensitive data to external providers without approval.

## Check and maintain

- `python3 paios.py context startup-intelligence` still gives the legacy session-oriented context without task retrieval.
- `python3 paios.py knowledge status` reports the latest index scope.
- After source edits or exclusion changes, explicitly refresh the intended scope before building context.
- `python3 paios.py context --help` displays all retrieval flags.
- Run `python3 -m unittest discover -s runtime-tests -v` from the distribution root to repeat the regression suite.

No background indexer, semantic model, provider integration, automatic agent invocation or token counter is included. See [context CLI](CONTEXT_CLI.md), [AI workflow](AI_CONTEXT_WORKFLOW.md) and [architecture and privacy](CONTEXT_ARCHITECTURE.md) for precise behavior.
