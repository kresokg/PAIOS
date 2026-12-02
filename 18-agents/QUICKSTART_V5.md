# PAIOS v5.0 quickstart — multi-agent orchestration

PAIOS coordinates tasks for local cooperative workers. It does not launch a coding agent, connect to an AI API, grant OS permissions or provide a secure multi-user service. The included built-in adapter runs two read-only local operations; the external adapter is a pull/report protocol usable by a human or authorized AI coding agent.

## Install or upgrade

Extract the full ZIP into a fresh directory, keeping the old installation for rollback. Open a terminal in `PAIOS/`. Python 3.9+ is the intended baseline; see the test report for the actual tested version. On Windows use `py -3` in place of `python3` if appropriate.

```bash
python3 paios.py --version
python3 paios.py --workspace ~/paios-demo init
python3 paios.py --workspace ~/paios-demo doctor
```

Expected version: `5.0.0`. All commands below use the disposable `~/paios-demo` workspace; change its path if it already exists. The global `--workspace` option precedes the command. For existing workspaces: stop older writers, back up the entire workspace including `.paios`, extract v5 into a new directory, then run `doctor`, `project list`, `workflow runs`, `agent list` and `task list` with your actual workspace. The agent catalog is additive and is only created on first mutation. No conversion of previous data is needed. Old versions do not understand v5 task records or workflows using `task.delegate`; do not run old and new writers together.

## First two-agent example (no model or keys)

```bash
python3 paios.py --workspace ~/paios-demo project new demo --template agentic
python3 paios.py --workspace ~/paios-demo agent register inspector --role 'Project inspection' --adapter builtin --project demo --capability project.inspect
python3 paios.py --workspace ~/paios-demo agent register context-worker --role 'Context preparation' --adapter builtin --project demo --capability context.retrieve
python3 paios.py --workspace ~/paios-demo task delegate --project demo --capability project.inspect --objective 'Inspect project metadata' --acceptance 'Return current project metadata' --agent inspector
```

Copy the returned task ID into `TASK_ID` below. Claim returns a private, one-time-displayed lease token. Use the actual token for `LEASE_TOKEN`; never paste it into public logs or messages. Commands in this guide are examples, not shell variables unless you set them yourself.

```bash
python3 paios.py --workspace ~/paios-demo task claim --agent inspector --id TASK_ID --seconds 900
python3 paios.py --workspace ~/paios-demo task execute TASK_ID --agent inspector --token LEASE_TOKEN
python3 paios.py --workspace ~/paios-demo task show TASK_ID
```

Inspect the report, then approve its exact digest (replace `REPORT_SHA256`). Acceptance is a human judgment, not a software test.

```bash
python3 paios.py --workspace ~/paios-demo task review TASK_ID --sha256 REPORT_SHA256 --decision accept --reviewer Owner --notes 'Inspected the actual metadata'
python3 paios.py --workspace ~/paios-demo task delegate --project demo --capability context.retrieve --objective 'Prepare project context' --acceptance 'Return scoped context' --agent context-worker --depends-on TASK_ID
```

Claim the second task with `--agent context-worker` and its own ID. Use `task handoff` with its token to see the accepted predecessor summary and task context. Execute using `task execute`, review the report as above. No cross-project or global retrieval occurs through these built-in operations.

For an automated **disposable demonstration**, run `python3 examples/agents/demo.py` from the extracted repository. It creates a temporary workspace, performs both built-in operations, and uses clearly labeled synthetic demo reviews. Do not copy its demo acceptance behavior into real approvals.

## External AI workers

Register an external agent for a concrete role and scope, e.g.:

```bash
python3 paios.py --workspace ~/paios-demo agent register researcher --role 'Technical research' --project demo --capability research
python3 paios.py --workspace ~/paios-demo task delegate --project demo --capability research --objective 'Compare two local database approaches' --acceptance 'List evidence, tradeoffs and gaps' --agent researcher
```

Give your authorized AI coding agent the task ID and instructions in [AI_AGENT_OPERATIONS.md](AI_AGENT_OPERATIONS.md). It claims the task, retrieves a handoff, performs the authorized work in its own environment, and submits a report. Review the report yourself. Never expose tokens or private context to a provider without permission. A chat-only AI can receive a manually reviewed handoff and produce a report for you to submit.

## Next

Read [ORCHESTRATION_CLI.md](ORCHESTRATION_CLI.md), [ORCHESTRATION_ARCHITECTURE.md](ORCHESTRATION_ARCHITECTURE.md) and [LEASES_AND_RECOVERY.md](LEASES_AND_RECOVERY.md). Use one real project before adding further complexity.
