# Knowledge index maintenance and recovery

The database is `.paios/knowledge.sqlite3` under the selected workspace. It is derived and can be recreated. The authoritative project files and schema-1 JSON files remain unchanged. Preserve source files, session history, asset registry and exclusion file in backups. Do not synchronize an open SQLite database or its journal; rebuild independently on each device from synchronized source files and metadata. No distributed sync or automatic migration is provided.

## Refresh and integrity

`knowledge status` reports the latest successful snapshot and its scope. Run `knowledge index` with the desired explicit scope to refresh. It reads supported text files and uses content hashes rather than relying on modification times. It applies changes transactionally; any traversal/budget/database failure aborts and retains the prior snapshot. Files can change while a scan runs; this is not a point-in-time filesystem snapshot. Refresh after work settles. SQLite uses its local rollback journal; workspace writers cooperate with the existing lock. Readers use read-only connections. Concurrent non-PAIOS edits, distributed locks and hostile filesystems are outside the contract.

## Recover a corrupt index

1. Stop PAIOS processes (including readers) and backup the canonical workspace and index if needed.
2. Check the actual selected workspace and exclusion rules. If the index has `-journal`, `-wal` or `-shm` sidecars, do not remove them blindly; recover the database or move the index and its sidecars together to a private backup after stopping all processes.
3. Run `python3 paios.py knowledge rebuild --project NAME` (or another approved scope). Rebuild creates a temporary database and replaces only the derived index after successful scanning and SQLite integrity check. Rebuild explicitly authorizes replacing the file at the known index path, including an unreadable index.
4. Check status and search for a known term. The original source documents and project/session metadata should be unaffected.

If the current Python SQLite lacks FTS5, a new/rebuilt index selects the fallback automatically. An existing FTS5 index may need rebuilding when moved to such a system. No external package is required, but Python must include `sqlite3`. Roll back by running the prior distribution against the same canonical workspace after stopping all new processes; old releases simply ignore the new derived index. Back up before any upgrade.

## Removing the local index

Stop all PAIOS processes and verify the exact workspace path. If you no longer want any indexed copies, manually remove only `.paios/knowledge.sqlite3` and any associated SQLite sidecars after proper shutdown/recovery. Do not delete the whole `.paios` directory: it contains your configuration and asset registry. Remove private backups as appropriate and remember this is not a guaranteed secure erase. Future indexing needs new explicit authorization.
