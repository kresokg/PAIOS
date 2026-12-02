# Cross-device synchronization

**PAIOS v1.1 | Documentation guide**

## Choose a method
| Method | Best for | Limitations |
|---|---|---|
| Git with an approved private remote | Versioned text and code | Manual commit/pull/push; not a backup by itself |
| Encrypted or approved cloud file storage | Markdown and mobile access | Provider access, conflict copies, offline availability |
| Peer-to-peer folder sync | Local-first device-to-device transfer | Devices need connectivity; deletions can propagate |
| Manual encrypted archive | Occasional offline transfers | Manual version tracking |

Choose one authoritative copy or workflow for each folder. Keep source repositories separate from the methodology repository; avoid placing a live Git repository in a competing automatic sync system. Never sync credentials, caches, virtual environments, databases being actively written, or client files without permission.

## Git example (existing configured repository)
Before switching devices, review `git status`, stage only approved files, commit locally, and push to your configured private remote if authorized. On the other device, check for uncommitted changes before running `git pull --ff-only`. If this fails, inspect the divergence; do not force-push or reset to discard work. Use separate branches for parallel edits and merge deliberately. A remote is optional; local Git alone provides history.

## File-sync example
Select a dedicated notes folder, enable the sync client on both devices, wait for the first transfer to finish and open a sample file on each. Edit on one device at a time; when a conflict appears, keep both copies, compare changes and merge manually. Do not assume sync equals backup.

## Switching devices
1. Save STATUS.md with next action, tests, blockers and branch/commit if applicable.
2. Close writers and sync/transfer the approved files.
3. Check timestamp or commit and actual contents on the destination.
4. Reconfigure local paths and agent permissions; credentials are provisioned separately.
5. Load project instructions and status; verify before resuming.

See [backup and recovery](BACKUP_AND_RECOVERY.md) and [multi-device workflow](../11-usage-guides/MULTI_DEVICE_WORKFLOW.md).
