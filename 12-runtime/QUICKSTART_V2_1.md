# PAIOS v2.1 — Quickstart and upgrade

**Version 2.1.0.** Architectural foundation release. Requires Python 3.9+ (standard library). Extract the entire archive; keep `paios.py` beside `paios_core/` and the documentation. Do not copy just the entry-point script.

## New installation

From the extracted PAIOS directory on Linux/macOS:

```bash
python3 paios.py --version
python3 paios.py init
python3 paios.py doctor
python3 paios.py project new demo --template agentic
python3 paios.py session start demo --objective "Design the first feature"
python3 paios.py context demo
python3 paios.py session end demo --summary "Outlined requirements" --next "Implement and test" --tests "Not run"
python3 paios.py session resume demo
```

On Windows use `py -3 paios.py` in place of `python3 paios.py` (or your installed Python command). Use `--workspace PATH` before the command to select another workspace; quote paths with spaces. Default is `~/workspace` unless `PAIOS_WORKSPACE` is set. Verify platform support on your machine before using real data.

## Upgrade from 2.0

1. Stop PAIOS, agents and sync writers; back up workspace including hidden metadata and any customized runtime instructions.
2. Extract v2.1 separately; keep the old distribution for rollback. Merge customized instructions manually rather than replacing them blindly.
3. Run `python3 -m unittest discover -s runtime-tests -v` and `python3 paios.py --version`.
4. Run `python3 paios.py --workspace /path/to/workspace doctor`, `config`, and `project list` (same workspace path for each). Compare with previous outputs. No schema conversion or re-adoption is needed.
5. Resume a known project and check its saved handoff. New writes use `.paios/runtime.lock`. Never delete that file while any process may be using it. Do not use v2.0 and v2.1 writers together.

## AI activation

Tell your coding agent: Read PAIOS `AGENTS.md`, `MASTER_INDEX.md`, `12-runtime/QUICKSTART_V2_1.md` and `architecture/MASTER_ARCHITECTURE.md`. Identify the distribution and workspace, verify the CLI version, then run doctor. Retrieve project context before authorized changes. Use CLI operations rather than editing runtime metadata directly. Save truthful session results and next actions. Do not start knowledge indexing or agent orchestration; these are future releases.

## Writer lock

Mutating commands serialize per workspace; `--lock-timeout 5` sets maximum wait in seconds (default 10). A timeout returns exit 1. Retry after the competing writer finishes. Read-only commands do not lock or change files and can observe intermediate multi-file state. Locking applies to participating CLI processes on suitable local filesystems only; it does not prevent outside edits, sync conflicts or old runtime writes. Stop other writers for backups and upgrades.

## What is new / what is not

Modular runtime, JSON storage interface, cooperative write locking, architecture and release contracts. Existing commands and schema 1 are retained. No knowledge index, semantic search, AI calls, automatic workflows, transactional multi-file writes or graphical UI yet. See the release test report for verified environments. If anything fails, stop writing, preserve files, inspect error output and restore a verified backup if necessary.
