# Troubleshooting

**PAIOS v1.1 | Documentation guide**

| Symptom | Likely cause | Resolution |
|---|---|---|
| Agent ignores PAIOS | Instructions not loaded or conflict | Explicitly attach/read entry point; fresh session; confirm scope |
| Cannot access external folder | Sandbox / OS permission | Use approved in-project bundle; avoid unrestricted access |
| Agent says it saved but file absent | Chat-only or write failure | Check actual file; request copyable Markdown |
| Wrong path | OS or remote mismatch | Resolve actual root; replace example path |
| Context too long | Too many files loaded | Use handbook or selected procedure + status |
| Duplicate or stale documents | Multiple authoritative copies | Choose canonical source, merge reviewed changes, remove duplicates only after backup |
| Sync conflict | Parallel edits | Pause writers, preserve both copies, compare and merge |
| Source code breaks after reorganization | Moved imports/config | Stop migration, inspect diff, restore from known good revision without losing user edits |
| Test status unclear | No tool or unrun test | Mark unverified; run appropriate checks in authorized environment |
| Mobile cannot edit repository | App sandbox or missing tool | Use a notes handoff or approved remote environment |
| Secret found in trace | Unsafe capture | Restrict access, rotate exposed credential, review history; sanitize future logs |
| Too much documentation | Protocol over-applied | Use minimal template and capture only meaningful outputs |
| Upgrade conflict | Local customization | Keep old copy; compare, merge and verify; don't overwrite |

## Diagnostic prompt
> Inspect the current PAIOS and project setup read-only. Report actual accessible paths, instruction versions, project status, permissions, missing files, conflicts and the smallest safe corrective action. Do not claim to fix anything unless authorized and verified.

For platform issues use the appropriate guide in [master index](../MASTER_INDEX.md); for data loss see [recovery](../08-portability/BACKUP_AND_RECOVERY.md).
