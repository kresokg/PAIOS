# PAIOS v3.0 quickstart — persistent knowledge

Requires Python 3.9+ with its standard-library `sqlite3` module; no API keys, Python packages or internet connection required. Linux was tested; Windows/macOS instructions are portable but not independently tested. Extract the complete PAIOS distribution, keeping `paios.py`, `paios_core/` and documentation together. Run the following in the extracted directory. On Windows substitute `py -3` or the appropriate Python executable for `python3`.

## Install or upgrade

```sh
python3 paios.py --version
python3 paios.py init
python3 paios.py doctor
```

Expected version is `3.0.0`. Default workspace is `~/workspace`; pass `--workspace PATH` before commands to select another. For an existing v2.0/v2.1 workspace, stop old writers, back up your data, extract v3.0 separately, and run `doctor` and `project list` with the existing path. No migration of schema-1 JSON metadata is needed. No index is built automatically. Keep the prior distribution and backup until satisfied. Older runtime versions cannot operate the new search index; do not run old and new writers concurrently.

## First searchable project

If `demo` does not already exist:

```sh
python3 paios.py project new demo --template standard
```

Use your text editor to create `~/workspace/projects/demo/docs/architecture.md` with `# Data collection` and a short explanation of your actual project. Review the [privacy guide](INDEX_PRIVACY.md) before indexing. Scope is explicit.

```sh
python3 paios.py knowledge index --project demo
python3 paios.py knowledge status
python3 paios.py knowledge search "data collection" --project demo
```

Use an actual ID from search output to inspect a bounded preview: `python3 paios.py knowledge show ID`. Results contain workspace-relative path, project, category, hash, and indexed timestamp. Verify the current file before relying on it.

## Cross-project discovery

Index multiple registered projects with repeated `--project` flags, include the global library with `--global`, or opt into all registered projects and approved global roots with `--all`. **Each index run replaces the previous selected scope**; it does not add scope implicitly. Choose `--all` only after reviewing all included material. No unregistered projects or arbitrary home folders are scanned.

```sh
python3 paios.py knowledge index --project demo --global
python3 paios.py knowledge search "collector" --kind asset
```

Registered assets are searched by reference metadata, not source code contents. For example, after creating `projects/demo/src/collector.py`:

```sh
python3 paios.py asset register demo src/collector.py --kind code --description "HTTP collector prototype"
python3 paios.py knowledge index --project demo --global
python3 paios.py knowledge search "collector" --kind asset
```

Registration is not approval for reuse or evidence that the file works. Check provenance, licensing, quality and project-specific dependencies before reuse.

## Keep knowledge current

Rerun the same indexing scope after editing, moving, deleting or registering files. The engine reads selected text files and hashes their contents; unchanged records stay unchanged. `knowledge status` reports the most recent successful scope and snapshot. Search does not refresh automatically. Edit the workspace `.paios/knowledge-ignore.txt` before indexing private material; changed ignore rules block search until refresh. Use `knowledge rebuild` with explicit scope for corruption recovery or to start a fresh index. Read [maintenance](KNOWLEDGE_MAINTENANCE.md) first.

## AI workflow

Ask your agent to read the project instructions, use `context PROJECT` for session state, and run a scoped `knowledge search` for relevant previous work. Review excerpts before sharing them with an external model. The CLI itself never sends anything over a network. This is keyword search, not semantic search or an automatic context assembler. See [AI retrieval guide](AI_RETRIEVAL.md).

Full command definitions: [knowledge CLI](KNOWLEDGE_CLI.md).
