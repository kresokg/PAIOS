# Knowledge CLI reference (3.0.0)

All commands use `python3 paios.py [--workspace PATH] [--json] [--lock-timeout SECONDS] knowledge ...`. The options before `knowledge` are global. Use `--help` to inspect arguments. JSON stdout on success, error diagnostic on stderr and nonzero exit on failure. Old commands remain supported.

| Command | Behavior |
|---|---|
| `index --project NAME` | Index one registered project; repeat flag to include more |
| `index --global` | Index workspace knowledge, library, research, content, portfolio, business |
| `index --all` | Include both global roots and every registered project |
| `rebuild SCOPE_FLAGS` | Build a new index in a temporary file and replace the old database only on successful scan and integrity check |
| `status` | Show whether index exists, selected scope, latest successful run, counts, backend |
| `search QUERY [--project NAME] [--kind document/asset] [--limit N]` | Search indexed text/metadata; all query words required |
| `show ID` | Show bounded preview and source provenance of an indexed record |

Scope flags can be combined; `--all` includes other scopes. Every index/rebuild requires explicit scope. A refresh removes records outside the new scope, deleted files, and newly excluded files. If a scan fails, the previous completed snapshot is retained. The source files are never altered by indexing. Reads do not create an index. See [privacy](INDEX_PRIVACY.md) for what is and is not included.

## Query behavior

Queries are plain words or numbers, not raw SQL or FTS syntax. Input is split into Unicode alphanumeric words, punctuation is treated as separators, and all 1–16 words must match. Limit: 256 query characters; 1–100 results (default 10). FTS5 uses Unicode tokenization and BM25 ranking (lower score is better). Without FTS5, a SQLite substring fallback uses built-in `lower()` (primarily ASCII case folding), deterministic path/kind order, and a null rank. Fallback excerpts are initial previews, not guaranteed match-centered. Quoted phrases, prefix, negation, semantic similarity and Boolean operators are not supported. Search returns an excerpt capped at 800 characters; `show` returns up to 2,000 characters, not the full document.

## Result schema

Every hit has `id` (SHA-256 of record kind and relative path), `kind`, `path` (workspace-relative), `project` (null for global), `category`, `title`, `hash` (document source bytes SHA-256 or asset metadata fingerprint), `size` (document bytes or asset description UTF-8 bytes), `indexed_at`, `asset_id` (null for documents), `excerpt`, and `rank`. IDs are stable across content edits at the same path, but change on rename. `show` includes `preview` and `characters` instead of ranking. Output is a snapshot, not verification of current content or validity. The `counts` object reports added, updated, unchanged, removed and any skip reason counts observed during scanning. Rebuild starts from an empty index; its counts refer to that fresh database, not the previous index.
