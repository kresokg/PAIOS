# Maintenance, testing and limitations

## Local verification

From the distribution directory:

```bash
python3 -m unittest discover -s runtime-tests -v
python3 paios.py --version
python3 paios.py --workspace ~/workspace doctor
```

The tests use temporary workspaces and do not touch your own projects. A symlink test skips if the OS does not permit symlink creation. Python 3.9+ is the intended baseline; consult the release test report for the environment actually tested.

## Back up and recover

Back up the PAIOS distribution (including customized instructions) and workspace separately. Include hidden `.paios` directories; preserve them even if source repositories ignore them. Treat session reports and registry data as potentially confidential. Keep an independent backup and test restoration to an alternate location. If JSON is corrupt, stop writes, preserve the corrupt file, restore a known-good backup, then run doctor. Do not blindly delete metadata to make an error disappear. Keep secrets out of version control; use selective synchronization and avoid simultaneous writers.

## Common errors

- Python command missing: install a supported Python runtime using your platform's documented method or use documentation-only PAIOS.
- Workspace not initialized: check `--workspace` then run `init` if authorized.
- Project directory already exists: use `project adopt` if it is an appropriate existing direct-child directory.
- Active session already exists: run `session resume` and continue or close it with a truthful report.
- Asset missing: inspect the file path; it must be project-relative and exist. A stale registry entry is reported, not automatically removed.
- Unsafe path/symlink: use a regular directory or file within the managed root. Do not bypass checks blindly.
- Permission error: check actual OS permissions; don't default to sudo or administrator privileges.
- Concurrent edits: stop other writers and reconcile from backups; the cooperative writer lock does not cover editors, old clients, sync tools or direct service calls; no merge engine exists.

## Future work

Configuration profiles, search/indexing, asset promotion with provenance, registry cleanup, project archival, portable handoff import, distributed locking, provider adapters and richer interfaces are future possibilities. None is required to use the current runtime. Prioritize improvements based on real project use.

For upgrade and rollback see [versioning strategy](../architecture/VERSIONING_STRATEGY.md). Never remove the runtime lock file while writers may be active.
