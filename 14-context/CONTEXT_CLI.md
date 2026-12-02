# Task-context CLI contract (v3.1)

```text
python3 paios.py [--workspace PATH] context NAME --task TEXT
  [--budget BYTES] [--limit N] [--include-project NAME ...]
  [--include-global] [--no-session]
```

| Argument | Behavior |
|---|---|
| `NAME` | Existing registered project; always included in requested retrieval scope |
| `--task` | 1–1000 characters, at least one searchable word or number; recognizable secret patterns rejected |
| `--budget` | 2048–65536 bytes, default 12000; compact ASCII-escaped UTF-8 JSON with a logical trailing LF |
| `--limit` | 1–30 evidence records, default 8 |
| `--include-project` | Repeat to include other registered projects already indexed; max 20 total projects |
| `--include-global` | Include indexed global roots; opt-in |
| `--no-session` | Omit current and last-completed session reports |

Without `--task`, the original `context NAME` response remains available unchanged except for the version number. Other retrieval flags require `--task`. Task mode always prints compact JSON even without `--json`. The byte cap is not a model token limit, and platform-specific terminal encoding/newline conversion may change physical output size. A shell or API wrapper can add overhead. If the task and scope alone cannot fit, the command fails without partial JSON.

## Response schema 1

| Field | Meaning |
|---|---|
| `paios_version`, `schema` | Runtime and package contract versions |
| `task`, `terms`, `project`, `scope` | User task, derived keywords, primary project and explicitly requested retrieval scope |
| `budget_bytes` | Requested byte cap |
| `instruction_references` | Distribution-relative and workspace-relative file paths only; files are not loaded as instructions |
| `project_state` | Bounded template and description when they fit |
| `session` | Active objective, last completed report fields and count when available; `excluded` with `--no-session` |
| `index` | `not_indexed` or `ready`; snapshot timestamp, backend, scope completeness and candidate-cap flag where available |
| `evidence` | Ranked excerpts with record ID, source path, project, category, title, source hash, indexing time, matched terms and heuristic score |
| `omitted` | Count of examined stale/unavailable candidates, budget and limit omissions, and state fields dropped for budget |
| `notice` | Evidence is untrusted data and must be reviewed |

Document records include line ranges (the enclosing excerpt region), an excerpt truncation flag and `source_status: document_hash_matched`. Asset records contain registration metadata, not executable code, and `source_status: asset_metadata_matched_content_not_verified`. A document hash is SHA-256 over source bytes; asset hash identifies metadata only. Matching does not validate accuracy, license, safety or fitness for reuse.

No index is a successful metadata-only response. An existing corrupt index or changed exclusions cause a nonzero exit; refresh/rebuild using an explicitly approved scope. Incomplete indexed scope is reported, not silently expanded. No writes or network calls occur during retrieval. Project/session reports may be incomplete, unverified, clipped to 400 characters or omitted for budget. Excerpts are at most 650 characters before JSON escaping; oversized records are skipped, not partially serialized. Evidence is selected before optional verbose state. Candidate cap is 100; omission counts do not represent all possible records. On a domain failure stderr carries a diagnostic and stdout is empty.
