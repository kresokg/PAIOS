# CLI reference — 3.0.0

Invocation: `python3 /actual/path/to/PAIOS/paios.py [--workspace PATH] [--json] COMMAND`. Windows: `py -3` or `python` as appropriate. Global flags precede commands. `--help` is available on commands and groups. Outputs are JSON (indented by default, compact with `--json`), suitable for tools and agents. Exit code 0 means successful command; 1 means operation failed or doctor found issues; argparse usage errors return 2. Errors go to stderr, except doctor returns structured health results on stdout even on failure.

| Command | Behavior |
|---|---|
| `init` | Create workspace directories and config; preserve existing config and files. |
| `config` | Show effective workspace path, schema and distribution path. |
| `doctor` | Read-only checks for config, standard directories, instruction files, registered project state and asset registry. |
| `project new NAME --template TYPE [--description TEXT]` | Create a new project; refuse existing directory. |
| `project adopt NAME [--description TEXT]` | Register an existing directory directly under projects; add metadata only. |
| `project list` | List registered direct-child projects, including discovered metadata errors. |
| `project show NAME` | Show project metadata and active session. |
| `session start NAME --objective TEXT` | Create active session; refuse a second active session for the same project. |
| `session status NAME` | Show active session, latest completed handoff and completed count. |
| `session resume NAME` | Read-only synonym for status; does not start or reopen sessions. |
| `session end NAME --summary TEXT --next TEXT [--tests TEXT] [--blockers TEXT] [--changed-file PATH]...` | Close active session and save reported summary, next action, tests, blockers and changed files. |
| `context NAME` | Export project metadata, session handoff and paths to instruction files. |
| `asset register NAME RELATIVE_PATH --kind KIND [--description TEXT]` | Register a reference to an existing project file; duplicate references refused. |
| `asset list [--name NAME]` | List references, including whether the file currently exists. |
| `--version` | Print version. |

Project names are lowercase ASCII letters/digits, underscores and hyphens, 1–63 characters, starting with a letter/digit. Reserved Windows device names are rejected. Templates: `minimal`, `standard` (default), `agentic`, `commercial`, `research`. Asset kinds: `code`, `knowledge`, `prompt`, `workflow`, `template`, `content`, `other`.

Quotes around arguments containing spaces are essential. `--changed-file` may be repeated. Session text is a human/agent report, not a test execution or source-code change detector. Register only nonsensitive assets; the CLI does not scan file contents for credentials or verify ownership. No automatic copy to library, deletion, rename, Git operation, installation, sync or network request is performed.

## Project templates

All new projects receive README.md, AGENTS.md, STATUS.md, and metadata. Minimal: src. Standard: src, tests, docs, architecture/decisions. Agentic: standard plus traces. Commercial: standard plus business, portfolio, content, reusable. Research: research, learning, docs (no src). Templates are layout scaffolds, not executable applications; existing framework conventions can supersede them when adapting manually.

## Configuration

Workspace root selection: explicit `--workspace`, then `PAIOS_WORKSPACE`, then home/workspace. `.paios/config.json` records schema and creation version; it is not a full settings engine. Keep schema intact. The CLI resolves the root; managed descendants reject symlinks. Do not use a directory managed by concurrent writers.

## v2.1 additions

Global `--lock-timeout SECONDS` (default 10) goes before the command. Mutating CLI operations acquire the workspace writer lock. `python -m paios_core` is an alternative entry point from the distribution directory. Other command signatures are unchanged.

## v3.0 additions

See [knowledge CLI reference](../13-knowledge/KNOWLEDGE_CLI.md) for `knowledge index`, `rebuild`, `status`, `search`, and `show`. Index and rebuild are mutating commands protected by the workspace writer lock; search, show and status are read-only.

## v3.3

See [library command contract](../16-library/LIBRARY_CLI.md) for all ten additional commands.
