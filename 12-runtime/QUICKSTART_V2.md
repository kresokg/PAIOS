> v2.1 users: consult [current quickstart](QUICKSTART_V2_1.md). Historical v2.0 instructions remain applicable except for version and locking details.

# PAIOS 2.0 — executable quickstart

PAIOS now includes a local Python CLI. It does not install an AI model, call an API, run autonomously, or require a subscription. All v1.1 methodologies and platform guides remain available. Python 3.9 or newer is required; no third-party packages are needed.

## 1. Extract and locate

Extract the ZIP to a directory you control. Keep the PAIOS distribution separate from the workspace it manages. The examples below assume the terminal is open in the extracted PAIOS directory (where `paios.py` is located). Use `cd` with the actual path. On Windows PowerShell, use `py -3` in place of `python3`, or `python` if that is how Python is installed. On macOS/Linux use `python3`. On Android/iOS/cloud, execution requires a Python-capable environment with persistent writable storage; otherwise use the documentation-only workflow.

```bash
python3 --version
python3 paios.py --version
python3 paios.py --help
```

## 2. Initialize the workspace

```bash
python3 paios.py --workspace ~/workspace init
python3 paios.py --workspace ~/workspace doctor
```

PowerShell equivalent:

```powershell
py -3 .\paios.py --workspace "$HOME\workspace" init
py -3 .\paios.py --workspace "$HOME\workspace" doctor
```

The default is `~/workspace` (your user home on any supported OS). For a different workspace, supply `--workspace` before the command or set `PAIOS_WORKSPACE`. Linux/macOS shell: `export PAIOS_WORKSPACE="$HOME/my-workspace"`; PowerShell: `$env:PAIOS_WORKSPACE = "$HOME\my-workspace"`. The environment setting applies to that shell session and its child processes. Explicit flags win.

## 3. Start a project and work

```bash
python3 paios.py project new startup-intelligence --template agentic --description "Discover business opportunities from permitted data sources"
python3 paios.py session start startup-intelligence --objective "Build and test the first data collector"
python3 paios.py context startup-intelligence
```

Examples without `--workspace` assume the default workspace or the environment variable above. The CLI creates folders and starter documents, not application code. Open the generated project in your editor and use your AI coding agent to implement the actual application.

After working, record only what actually occurred:

```bash
python3 paios.py session end startup-intelligence --summary "Defined collector interface" --next "Implement and test the collector" --tests "Not run; no implementation yet" --changed-file README.md
python3 paios.py session resume startup-intelligence
```

`resume` is read-only. If no session is active, start one explicitly with `session start` and a new objective. `context` produces a JSON handoff for your AI. Review and redact before sharing; it contains local paths and your recorded text.

## 4. Register an asset

Once an actual file exists (the generated README is used here as an example):

```bash
python3 paios.py asset register startup-intelligence README.md --kind knowledge --description "Project brief; review before reuse"
python3 paios.py asset list --name startup-intelligence
```

Registration creates a reference in the local registry, not a copy or publication. Review licensing, provenance, secrets and generality before manually promoting any asset to the global library.

## 5. Adopt an existing project

If `~/workspace/projects/legacy-app/` already exists, back it up and run:

```bash
python3 paios.py project adopt legacy-app --description "Existing application"
python3 paios.py project show legacy-app
```

Adoption adds only `.paios/project.json`. It does not move source code, replace project instructions, or automatically migrate an external directory. For projects outside the managed root, plan and verify relocation separately or keep using v1.1 instructions in place.

## 6. Use with an AI agent

Give the agent the actual distribution and workspace paths, then ask it to read `AGENTS.md`, `MASTER_INDEX.md`, this guide and the CLI reference. Ask it to run `context PROJECT` before continuing work and to save a truthful handoff at the end. See [agent integration](AI_RUNTIME.md).

## 7. Upgrade from 1.1

Back up the old distribution and the workspace independently. Extract v2.0 next to v1.1 rather than overwriting customized documents. Use the new CLI with the existing workspace root; `init` adds missing directories and a config, without replacing existing files. Adopt existing projects individually. Compare and merge customized methodology documents manually. Rollback: use the older distribution and keep the workspace metadata backed up; v1.1 does not consume the CLI state.

Read [CLI reference](CLI_REFERENCE.md), [runtime architecture](RUNTIME_ARCHITECTURE.md) and [maintenance and testing](MAINTENANCE.md) for details.
