# PAIOS v6.0 quickstart — graphical command center

PAIOS now includes a local web dashboard backed by its existing Python services. It is not a hosted website, a remote API, or an autonomous AI model runner. Runtime: Python 3.9+ target, no new mandatory packages, no API key. Python 3.13.5 on Linux was tested; other OS versions and browsers require user validation.

## Install or upgrade

1. Stop older PAIOS writers and back up your complete workspace (including hidden `.paios` directories). Keep the old distribution for rollback.
2. Extract `PAIOS_v6.0.zip` into a separate directory. Open a terminal in the extracted `PAIOS` directory. Do not copy the distribution over workspace data.
3. Run:

```bash
python3 paios.py --version
python3 paios.py --workspace ~/workspace doctor
```

Expected version: `6.0.0`. On a fresh installation, initialize first:

```bash
python3 paios.py --workspace ~/workspace init
```

On Windows use `py -3 paios.py --workspace "$HOME/workspace" ...` in PowerShell; on macOS use the Python 3 command available locally. Paths with spaces must be quoted. The same workspace may be read by the CLI and dashboard. Do not mix older runtime writers.

## Launch

```bash
python3 paios.py --workspace ~/workspace dashboard
```

The terminal prints `http://127.0.0.1:8765/`. Open that exact address if the default browser does not open automatically. Keep the terminal running. To stop the server press Ctrl+C. Use another local port if the default is busy:

```bash
python3 paios.py --workspace ~/workspace dashboard --port 8766 --no-browser
```

Open the printed address; use `127.0.0.1`, not `localhost` (the Host header check is exact). The dashboard always binds IPv4 loopback; no public bind option. Do not proxy or forward it to other devices. Workspace selection is a launch-time CLI option, not a browser setting.

## First working session

- **Overview:** inspect actual project/task counts, workspace health, knowledge status and pending reviews. Unavailable data is not a zero count.
- **Projects:** create a new project with a lowercase slug and a template, or adopt an existing directory directly under `workspace/projects`. Check the confirmation box for each write.
- **Sessions:** enter your project slug and start a session. Use your existing coding tools to work; save actual progress, tests, blockers and next action before ending the session.
- **Knowledge:** choose explicit scope before refreshing the index. The selection replaces the previous scope. Search for a term and inspect the resulting record and source path. Check original files; indexes can be stale.
- **Library:** inspect registered references, propose assets, review exact fingerprints in Approvals, promote approved versions, reuse without overwriting existing files.
- **Workflows:** register the bundled example using the CLI (below); preview the bound inputs in the UI, start, inspect exact gates, approve and resume separately.
- **Agents / Tasks:** register scoped cooperative workers, delegate tasks, inspect reports and state, review reports through Approvals. Workers claim and submit through the CLI; the UI is the operator control surface.
- **Settings:** view configuration and diagnostics. Refresh is manual; no background polling or scheduler.

## First workflow

```bash
python3 paios.py --workspace ~/workspace workflow register examples/workflows/project-kickoff.json
```

In Workflows select **Preview workflow**. Enter `project-kickoff` and JSON inputs `{"project":"dashboard-demo","objective":"Design a small prototype"}`. Choose a new project slug. Inspect the dry-run result. Select Start workflow and enter the same values; confirm. In Approvals inspect the pending run. Open the full run record, review bound arguments, and copy the exact fingerprint (or use the review button). Enter reviewer name and actual notes, explicitly confirm and record the approval. Return to Workflows, select Resume run, enter the run ID and confirm. Review and approve the next gated step separately. Do not use the example review text as evidence for actual work.

See [user guide](DASHBOARD_USER_GUIDE.md), [operation reference](DASHBOARD_OPERATIONS.md), [architecture](DASHBOARD_ARCHITECTURE.md) and [security and troubleshooting](LOCAL_SECURITY_AND_TROUBLESHOOTING.md). The full CLI remains available: `python3 paios.py --help`.
