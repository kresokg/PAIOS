# Multi-device workflow

**PAIOS v1.1 | Documentation guide**

## Scenario: desktop + phone + remote server
Choose one canonical source for project files (for example a private desktop repository with approved remote). Keep a mobile inbox for notes and a remote checkout for builds, rather than treating every copy as authoritative.

1. Desktop: commit or save current approved changes and update STATUS.md with branch/commit and next action.
2. Phone: sync the approved brief/status or attach it to a chat. Capture new ideas in a separate note labeled with date and project; do not claim changes to the desktop application.
3. Desktop: import the notes, reconcile with project scope, and choose the next task.
4. Remote: fetch the approved revision, configure runtime/secrets locally, run authorized tests, export logs and handoff. Merge only reviewed changes.
5. Switch back: verify current version, unresolved conflicts and test state. Never overwrite another device's unsynced work.

| Artifact | Canonical location |
|---|---|
| PAIOS instructions | Versioned methodology repository |
| Project source and status | Project repository |
| Mobile capture | Inbox until reviewed |
| Confidential data | Approved restricted storage |
| Credentials | Per-environment secret manager |

See [sync](../08-portability/CROSS_DEVICE_SYNC.md). Mobile access does not imply mobile development support; use remote execution if needed.
