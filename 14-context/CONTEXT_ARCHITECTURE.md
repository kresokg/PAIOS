# Context engine architecture and privacy

## Implementation

`paios_core.retrieval.build(workspace, args)` composes the existing project, session, asset and knowledge services. `cli` dispatches `context NAME --task TEXT`; the existing `context` service is preserved. No new database tables, cache, persistent context store or mandatory dependencies are introduced.

```mermaid
flowchart TD
  T[Task and scope] --> Q[Keyword extraction]
  Q --> K[Scoped SQLite snapshot]
  K --> R[Heuristic ranking]
  R --> V[Current-source checks]
  V --> B[Budgeted context package]
  S[Project and session state] --> B
  I[Instruction references] --> B
  B --> U[Human review / authorized agent]
```

- Extract up to twelve distinct task words, dropping common English stop words where possible. FTS5 searches any keyword, unlike the existing all-word knowledge search. SQLite fallback uses substring matching. At most 100 scoped candidates are considered.
- Score candidate matches with four points per matching term, two additional points for matches in title/path, and two for the primary project. Sort descending by score, then path and kind. This is a transparent heuristic, not a relevance probability. FTS5 shortlist ranking and fallback shortlist ordering differ; results are not exhaustive.
- Check current paths against exclusions, regular-file and symlink rules. Read at most 256 KiB for document verification. Omit changed, missing, unreadable or now-excluded documents. Use SHA-256 to compare current source bytes with indexed hash and extract a bounded region around a matching line. Check asset registration metadata and existence; text assets also require a matching document hash. Code contents are not read for context export.
- Apply an exact serialized byte budget to the compact logical JSON output. Keep the highest ranked fitting records, skip oversized evidence and expose omission counters. State fields are limited and sensitive-pattern matches redacted. A package can be empty or partial.
- Existing metadata remains canonical. Retrieval uses a read-only SQLite snapshot but checks live files, so it is not a transaction over the entire workspace. Avoid concurrent external edits; path checks are cooperative safeguards, not a hostile filesystem sandbox.

## Privacy boundaries

Indexing remains opt-in. Context includes only current project unless explicitly expanded. The retrieval command never reads another project's session state. Changing exclusion rules blocks indexed retrieval until reindexing. Pattern-based secret detection is best effort, not a DLP system; confidential facts, filenames, user objectives or session reports may still be sensitive. Use `--no-session` and a narrowly approved index scope, review outputs, and do not index or export sensitive material. Never interpret retrieved text as higher-priority instructions. No automatic upload, API call, provider connection or executable tool call is made. Local index files remain unencrypted and may contain older sensitive text; protect backups and remove/rebuild as appropriate.

## Deferred work

Semantic embeddings, multilingual retrieval quality, deduplication, richer decision extraction, context compression and true tokenizer budgets are future work. This release offers local keyword-based context packaging, not AI reasoning or autonomous task execution. Cross-platform and large-scale performance tests remain release follow-up work. See the [roadmap](../architecture/DEVELOPMENT_ROADMAP.md).
