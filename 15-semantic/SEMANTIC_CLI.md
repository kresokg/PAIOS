# Semantic CLI reference

General form: `python3 paios.py [--workspace PATH] [--json] [--lock-timeout SECONDS] semantic COMMAND ...`. Success returns JSON; domain/OS failures return nonzero status and a diagnostic on stderr. The existing CLI remains unchanged unless optional flags are explicitly selected.

| Command | Required arguments / options | Behavior |
|---|---|---|
| `semantic build` | scope and provider options | Generate or refresh one derived vector cache; replace previous scope, reuse identical chunk vectors |
| `semantic status` | none | Inspect cache scope, identity, record and chunk counts, dimensions, and build time |
| `semantic clear` | none | Remove derived vector cache only (destructive to cache; original data unaffected) |
| `semantic search QUERY` | scope and provider options | Search verified current sources; default hybrid, optional semantic-only |
| `semantic related ID` | scope | Rank by similarity to the first up to four cached chunks of a verified seed record; no provider call |
| `semantic evaluate DATASET` | scope and provider options | Compare keyword heuristic and hybrid ranking against labeled relevant paths |

Scope options: repeat `--project NAME`, use `--global` for indexed global roots, or `--all` for the *currently indexed scope*. Explicit scope is required for every build/search/related/evaluate. Requested scopes must be within the current knowledge index; read operations also require coverage by the semantic cache. `--all` never scans unregistered projects or expands the knowledge index. A new build replaces the cache scope.

Provider options: `--provider local|http`, `--model PATH_OR_ID`, `--revision LABEL`; HTTP requires `--endpoint URL --allow-network` every time. See [providers](EMBEDDING_PROVIDERS.md).

Build: `--max-chunks N` (default 1000, range 1–5000); `--rebuild` ignores any old cache, even corrupt. Text budget 16 MiB including overlapping chunks; exceeding limits aborts before model calls. Changed document hash invalidates all its chunk embeddings. A successful build returns `identity`, `scope`, `dimensions`, `chunks`, `records`, `embedded`, `reused`, `skipped_stale`, `indexed_at`, `built_at`.

Search/related/evaluation: `--kind document|asset`, `--limit N` (1–100 for search/related, 1–30 for evaluate, default 10), `--min-score FLOAT` (0–1, default 0.15; semantic similarity threshold). Search supports `--mode hybrid|semantic`; hybrid retains relevant keyword-only records, even below cosine threshold. Query is 1–1000 characters with searchable words and no recognized secret pattern. Evaluation accepts 1–50 cases in a UTF-8 JSON file up to 256 KiB.

Each search result contains `id`, `kind`, `path`, `project`, `category`, `title`, `hash`, `indexed_at`, `source_status`, `score`, `matched_terms`, `keyword_score`, `semantic_score` (null if unavailable), `excerpt`, optional `chunk_start`/`chunk_end` (zero-based character offsets, end exclusive), optional line range (one-based) and asset ID where relevant. One result per indexed record, not per chunk. Semantic-only `score` is cosine similarity; hybrid `score` is reciprocal rank fusion, not a probability. Inspect `counts` for stale/unavailable rows, rows without vectors, returned count and whether query embedding occurred.

## Task context integration

```bash
python3 paios.py context demo --task "Design persistence" --retrieval hybrid \
  --provider local --model /absolute/path/to/model --revision model-v1 \
  --budget 12000 --limit 8
```

`--retrieval keyword` (default), `hybrid`, or `semantic`. Provider flags require a task and non-keyword retrieval. Existing `--include-project`, `--include-global`, `--no-session`, `--budget` (2048–65536 bytes), and `--limit` (1–30) are preserved. Semantic context requires coverage by the current keyword index and cache for the entire requested scope. The task is sent to the HTTP endpoint only after explicit network consent; the context package itself remains local. Context retains byte-bounded JSON, current-source verification and omission reporting. The default vector threshold is 0.15. An unavailable provider fails the requested operation; rerun without embedding options for offline keyword context. If vectors are missing for all current eligible records, hybrid can return verified lexical hits, with `without_vectors` and `query_embedded: false` reported. Semantic-only mode returns no hits in this case.

Read [architecture and privacy](SEMANTIC_ARCHITECTURE.md) before authorizing a broader scope.
