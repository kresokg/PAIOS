# Workflow recovery and maintenance

1. Inspect `workflow status RUN_ID --full`. Check actual project/session/index state using the existing commands. Do not assume a `blocked` run made no changes.
2. If a process was interrupted and a step is still recorded as `running`, invoke `workflow resume RUN_ID` to classify the interrupted step as `failed` (read) or `uncertain` (write); the runtime will stop at that step.
3. For an uncertain write, reconcile the target files and service metadata before acting. If the operation definitely did not happen, use `workflow resolve RUN_ID STEP --decision retry --notes "verified absent; evidence ..."`. Resume will ask for a new approval for a gated step. If it did happen, `--decision complete` records operator completion with notes, not a fabricated service output. A later conditional step cannot read a missing output and will block.
4. If you cannot establish what happened, stop. Cancel with an explanation or restore a consistent backup. Cancellation does not roll back prior steps, and is only effective between invocations; if another process holds the lock, the command may wait or time out.
5. For read errors, fix the problem first, then resolve as `retry`. The configured retry allowance applies per explicit retry execution. No retries occur after a gate without fresh approval.

Example: project creation was interrupted after creating directories but before metadata registration. Inspect the directory and determine whether it should be adopted using the normal `project adopt` command, or recovered from backup. Only then record operator completion. Never remove an existing project merely to make a workflow appear successful.

Back up the complete workspace, including `.paios/workflows/`, while writers are stopped. Keep workflow state and service data from the same backup point. Run histories may contain private data, are not encrypted, and grow over time. Do not publish them by default. There is no automatic garbage collection, tamper-proof audit system or retention command. Use deliberate offline backup/retention policies; never edit a running state file. Restore a trusted backup if a record fails validation.

Use [security architecture](../architecture/SECURITY_ARCHITECTURE.md) for broader boundaries and [CLI contract](WORKFLOW_CLI.md) for exact arguments.
