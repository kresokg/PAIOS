# Library architecture and maintenance

The new library service is an additive layer over the existing asset-reference registry, not a replacement. Canonical project metadata, session history, assets, knowledge and vector schemas remain unchanged. The library catalog is canonical, not a rebuildable index. Its immutable-by-convention file copies provide stable snapshots independent of later project changes. Keep both catalog and copies backed up.

```mermaid
flowchart TD
  A[Registered project asset] --> B[Propose version and SHA-256]
  B --> C[Human review of current source]
  C -->|reject| R[Rejected proposal]
  C -->|approve exact hash| D[Approved proposal]
  D --> E[Promotion: verify source and dependencies]
  E --> F[Global library file and catalog record]
  F --> G[Metadata search and verified reuse]
  F --> H[Authorized global text indexing]
  G --> I[New project copy and reuse record]
```

`paios_core.library` composes `assets`, `projects`, `knowledge` exclusion helpers, `storage` and `common`. CLI controls locking. The knowledge scanner loads a committed-path/hash map before scanning global roots; retrieval verifies managed hashes on each live read. `doctor` checks catalog readability, `library verify` checks content. Existing v3.2 clients are unaware of managed library rules; do not use them to index this subtree. `library search` is metadata-only, not a semantic search over code. `library verify` is read-only and can observe intermediate state if another CLI is writing; stop writers for consistency.

## Storage and failure handling

Copies are created exclusively, never overwritten; catalog writes are atomic JSON replacement. Copy and catalog update are not one transaction. Normal catalog-write failures attempt to remove the newly created copy; a killed process, power failure, full disk or concurrent uncooperative editor can leave orphan/partial files. Promotion never overwrites an occupied path. Fresh indexing skips uncommitted/tampered managed artifacts; the old index may still contain stale copies until refreshed. A reuse interrupted before event commit may leave an unrecorded destination file (not scanned as an orphan by library verify). Never assume reuse history is complete after a crash.

Recovery: stop all writers; back up workspace; run `doctor`, `library verify`, inspect catalog and reported paths. Compare digest to the approved version, source, and known backup. For orphan copies, manually move them to a private quarantine outside the reserved subtree after review; retry a still-approved proposal only if source and dependencies match. For damaged committed versions, restore exact reviewed bytes and matching catalog from backup. Do not edit catalog to make an unreviewed file appear approved. For interrupted reuse inspect destination and move the unrecorded copy aside if appropriate, then retry with a new filename. Index refresh and optional semantic cache rebuild must use an authorized scope. No automatic deletion or garbage collection is implemented. No guaranteed crash durability or distributed transactions.

## Limits and safety

One UTF-8 regular file, 1–256 KiB; supported suffixes include Markdown/text/reStructuredText, common source code/config/data formats (see `EXTENSIONS` in `library.py`). Binary archives, hidden paths, symlink descendants, common sensitive names and secret-pattern matches are refused. User-defined ignore rules apply to sources and destinations. Up to 10,000 catalog items and 100,000 reuse records; intended for small local workspaces, not benchmarked at those limits. No encryption or strong DLP. Excluding an original source later does not retract a separately promoted copy; explicitly exclude the library destination and review existing exports/backups/indexes. `library list/show` intentionally expose historical metadata; keep the catalog private. File names, requirements and review notes can themselves be sensitive. The approval is a workflow state, not an authentication/authorization boundary. Any local actor with CLI/write access can bypass or forge it. Enforce user approval outside the CLI, OS permissions, and provider tool boundaries. Never execute copied code merely because it was reviewed; inspect and test in the target environment. License notes are self-reported, not legal verification.
