# PAIOS v7.0 quickstart

PAIOS is a local, human-directed production coordinator, not an operating-system kernel or an autonomous AI model runner. Python 3.9+ is the intended baseline; this release was tested on the available Linux Python runtime. No mandatory external dependencies. Semantic models remain optional and separately configured.

## Install or upgrade

Extract the complete ZIP into a fresh directory. Stop older PAIOS processes and back up your workspace including hidden `.paios` metadata, project metadata and promoted assets. Do not mix old and new writers. In the extracted `PAIOS/` folder:

```bash
python3 paios.py --version
python3 paios.py init
python3 paios.py doctor
python3 paios.py dashboard
```

Expected version: `7.0.0`. `init` preserves existing files. Default workspace: `~/workspace` (or `PAIOS_WORKSPACE`). On Windows use `python` if `python3` is unavailable. Use `--workspace PATH` before the command to select another workspace. Dashboard: `http://127.0.0.1:8765/`. Keep terminal running; Ctrl+C stops it. Select **Factory**. CLI remains available. Do not expose this single-user loopback server externally. See the existing v6 dashboard and platform guides in the repository. Browser interaction and non-Linux platforms have not been independently validated.

## Start a real production

Choose a new project slug or substitute an already registered project (skip `project new` if already registered).

```bash
python3 paios.py project new startup-intelligence --template commercial
python3 paios.py factory idea-add opportunity-radar --objective "Build a startup intelligence tool" --audience "Independent software builders"
python3 paios.py factory evaluate opportunity-radar --learning 5 --software 4 --reuse 5 --portfolio 4 --content 4 --demand 3 --revenue 3 --notes "Initial estimates; customer demand unverified"
python3 paios.py factory create radar --idea opportunity-radar --project startup-intelligence
python3 paios.py factory show radar
python3 paios.py agent register researcher --role "Research specialist" --project startup-intelligence --capability research
python3 paios.py factory delegate radar --stage discover --agent researcher
```

The returned task is queued, not completed. The worker claims it, obtains a handoff, performs actual authorized work, and submits a report. See the v5 agent guide for the full protocol. Use the actual IDs and keep lease tokens private.

```bash
python3 paios.py task claim --agent researcher --id TASK_ID
python3 paios.py task handoff TASK_ID --agent researcher --token LEASE_TOKEN
# External worker performs authorized research and saves evidence in the project.
python3 paios.py task submit TASK_ID --agent researcher --token LEASE_TOKEN --file report.json
python3 paios.py task show TASK_ID
python3 paios.py task review TASK_ID --sha256 REPORT_HASH --decision accept --reviewer Owner --notes "Reviewed actual evidence and limitations"
```

A report is JSON with nonempty `summary`, an `evidence` array of strings and optional `output`. Create real evidence files in the project, for instance `docs/discovery.md`. Inspect the actual file and the task report before stage review:

```bash
python3 paios.py factory inspect radar --evidence docs/discovery.md
python3 paios.py factory review radar --evidence docs/discovery.md --sha256 STAGE_HASH --decision accept --reviewer Owner --notes "Reviewed source and evidence gaps"
python3 paios.py factory show radar
```

Replace hashes with exact values; review notes above are examples, not evidence. Repeat for learn, design, build, verify, document, distribute, monetize, accumulate. Register workers with the relevant capability and scope, or delegate without `--agent` for any eligible worker. The verify stage additionally requires `--tests-outcome passed` to accept, based on actual test logs and human review. For failed/unrun tests use `--decision hold --tests-outcome failed` or `not-run`. A hold does not advance. Use `factory rework radar --notes "..."` after reconciling the old task to replace it; prior task history remains.

```bash
python3 paios.py factory report radar
```

The output is JSON with a Markdown evidence record, stage progress and current-source checks. Save the Markdown field manually or extract it with Python after saving the JSON. Review and redact before sharing; there is no publication or payment automation.

## Try a disposable example

```bash
python3 examples/factory/demo.py
```

This runs a tiny actual Python test and demonstrates the entire stage protocol with clearly labeled synthetic project/business evidence. It does not access the network, invoke AI models or make commercial claims. Do not reuse its automatic fixture reviews in real work.
