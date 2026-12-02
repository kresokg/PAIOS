# Library CLI and data contract (v3.3)

All commands use `python3 paios.py [--workspace PATH] [--json] library COMMAND`. Output is JSON; errors exit 1, parser usage errors exit 2. `verify` returns JSON with `ok: false` and exits 1 on integrity failures. Read-only operations do not create the catalog. CLI mutations acquire the existing workspace writer lock. Internal APIs are provisional.

| Command | Required arguments / options | Behavior |
|---|---|---|
| `discover` | `--project NAME` | Inspect registered references, digest, candidate availability, promoted exact duplicate IDs. No unregistered traversal. |
| `propose` | `ASSET_ID --name NAME --description TEXT --license TEXT --requirements TEXT [--depends-on ITEM_ID]...` | Allocate version, record source hash and self-reported metadata. No file copied. |
| `approve` | `ITEM_ID --sha256 HASH --reviewer TEXT --notes TEXT` | Explicitly approve proposed version; source and dependencies verified. |
| `reject` | same as approve | Reject proposed/approved version; no source read needed. |
| `promote` | `ITEM_ID` | Copy exact bytes after approval and revalidation; refuse occupied path. |
| `list` | `[--name NAME] [--status proposed\|approved\|rejected\|promoted]` | Return all selected metadata records; no file body. |
| `show` | `ITEM_ID` | Record and reuse events; historical metadata, not freshness proof. |
| `search` | `QUERY [--limit N]` | Case-insensitive all-word metadata substring search of current promoted items with verified dependency closure. Sorted name then descending version; 1–100 results. |
| `reuse` | `ITEM_ID --project NAME --path RELATIVE_PATH` | Copy reviewed bytes into registered project at new path with matching extension; record event and dependency requirements. |
| `verify` | none | Verify promoted file hashes and dependencies, report orphan files. No deletion, automatic repair or code execution. |

## Object schema

Catalog `.paios/library.json`: `schema: 1`, `items: [...]`, `reuse: [...]`. Item fields: `id` (UUID hex), `name` (slug), `version` (positive integer, monotonically allocated per name including rejected proposals), `extension`, `kind`, `status`, `source` (`asset_id`, `project`, workspace-relative `path`), `sha256`, `bytes`, `destination`, `description`, `license`, `requirements`, `dependencies` (exact promoted item IDs), `created_at`, `review` (reviewer, notes, hash, decision, at), `promoted_at`. Reuse event fields: ID, item ID/name/version/hash, destination project/path, timestamp. Review notes are self-reported, not cryptographic signatures or authenticated identities. Versions are intentionally not SemVer; a name identifies a family of candidate versions, not an inferred compatibility guarantee.

Allowed state transitions: proposed -> approved or rejected; approved -> promoted or rejected. Rejected/promoted are terminal. Approval can be rejected until promotion. No deletion or editing of catalog entries via CLI. A changed source requires rejecting the stale proposal and creating a new one. A new approved version does not replace the old one; reuse requires exact item ID. Exact duplicate bytes across pending or promoted catalog entries are rejected; rejected entries do not block resubmission. Detection is not semantic and does not inspect unrelated files outside catalog. Same bytes with different requirements are not a separate library artifact; use documentation or future metadata editing. Direct dependencies must exist at proposal; the pinned transitive closure must be available at approval, promotion, search and reuse. No automatic dependency discovery/install; copy dependencies separately after review.

Managed artifact location: `library/promoted/NAME/vN/artifact.EXT`; extension preserved, original filename recorded as provenance. Only approved content matching a committed hash is eligible for new global document indexing; code remains searchable through `library search` metadata, not automatically embedded. Context/hybrid retrieval checks the current managed hash. Legacy `knowledge search/show` is a snapshot; refresh after changes. `library verify` is the authoritative integrity check for library files.
