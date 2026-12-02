# PAIOS v4.0 quickstart

PAIOS now runs declarative, local workflows using its existing services. No AI API keys, additional packages, shell execution or daemon are needed. Python 3.9+ is the target; this release was tested on Linux/Python 3.13.5 only.

## Install or upgrade

Extract the complete ZIP into a new directory. From the extracted `PAIOS/` folder:

```bash
python3 paios.py --version
python3 paios.py init
python3 paios.py doctor
```

Expected version: `4.0.0`. On Windows use `py -3` in place of `python3`, adjusting shell quoting; macOS/Linux use `python3`. `--workspace PATH` must precede the command. The default is `~/workspace` (or `PAIOS_WORKSPACE`).

For an existing workspace, stop old PAIOS processes and back up the entire workspace including `.paios`, project metadata and library. Point the new distribution at the existing workspace:

```bash
python3 paios.py --workspace ~/workspace doctor
python3 paios.py --workspace ~/workspace project list
```

No existing metadata migration is required. The workflow runtime adds `.paios/workflows/definitions/` and `runs/` lazily. Do not mix writers from old and new distributions. To roll back, stop the new runtime and use the old distribution; it will not understand or resume workflow records. Reconcile any pending/uncertain run before further changes.

## First workflow: start a project

Review `examples/workflows/project-kickoff.json`, then register it once:

```bash
python3 paios.py workflow register examples/workflows/project-kickoff.json
python3 paios.py workflow list
python3 paios.py workflow plan project-kickoff --inputs '{"project":"demo-intelligence","objective":"Design a reusable collector"}'
```

`plan` binds inputs and validates the definition without executing services, reading project content or creating run state. It is not a guarantee of success. Use a project name that does not yet exist.

```bash
python3 paios.py workflow run project-kickoff --inputs '{"project":"demo-intelligence","objective":"Design a reusable collector"}'
```

The result includes a run `id`, `waiting_approval`, and `approval_sha256` for step `create`. Copy the actual identifiers; the following are placeholders:

```bash
python3 paios.py workflow status RUN_ID --full
python3 paios.py workflow approve RUN_ID create --sha256 APPROVAL_SHA256 --reviewer "Owner" --notes "Reviewed exact project creation arguments"
python3 paios.py workflow resume RUN_ID
```

Approval does not execute anything. `resume` performs the approved step and pauses at the next gate, `start`. Inspect the current workspace and bound arguments, approve the new digest, then resume again. The context and asset-discovery steps are read-only and execute after successful dependencies. Inspect the result:

```bash
python3 paios.py workflow status RUN_ID --full
python3 paios.py workflow runs
```

The project remains open with an active session. Do actual development with your agent; end the session with the ordinary `session end` command using verified results. This workflow does not build the application or call an LLM.

## Refresh project knowledge

Register `examples/workflows/knowledge-refresh.json`. The project must exist. Replace the example project and task as needed.

```bash
python3 paios.py workflow register examples/workflows/knowledge-refresh.json
python3 paios.py workflow plan knowledge-refresh --inputs '{"projects":["demo-intelligence"],"project":"demo-intelligence","task":"collector design"}'
python3 paios.py workflow run knowledge-refresh --inputs '{"projects":["demo-intelligence"],"project":"demo-intelligence","task":"collector design"}'
```

Review and approve the `index` gate, then resume. Indexing replaces the previous selected scope, not merely adds to it. Inspect the bounded context in the final run. Do not index confidential material without authorization.

## Stop, pause or recover

`--max-steps 1` on `run` or `resume` pauses after one executed step, unless a gate or error occurs first. Use `workflow cancel RUN_ID --notes "reason"` between invocations; completed effects are not undone. A blocked run needs inspection, not blind repetition. See [recovery](WORKFLOW_RECOVERY.md) and [CLI reference](WORKFLOW_CLI.md).

All input, review notes, step results and excerpts may be stored locally in the run history. Do not put credentials in arguments; use a private workspace, protect backups, and review before exporting to AI providers.
