# Semantic architecture, data and privacy

## Layering

```mermaid
flowchart TD
  A[Authorized documents and asset descriptions] --> K[Existing keyword index]
  K --> V[Current-source verification and chunker]
  V --> E[Optional embedding adapter]
  E --> C[Derived vector cache]
  Q[Scoped query] --> R[Verification and retrieval]
  K --> R
  C --> R
  R --> H[Cosine ranking or hybrid reciprocal rank fusion]
  H --> O[Search results or bounded AI context]
```

Existing canonical JSON schema 1, source documents, session histories and keyword database schema 1 are unchanged. The new `paios_core/embeddings.py` handles model validation, adapters and vector encoding; `paios_core/semantic.py` handles scope, chunking, cache, retrieval, related records and evaluation. `retrieval.py` selects these services only when the caller requests semantic/hybrid mode. The CLI uses the established workspace lock for cache mutations. Read-only operations do not write model/index state (third-party model packages may have their own behavior).

The separate `.paios/semantic.sqlite3` database has application ID `0x50414953` and schema version 1. `meta(key,value)` stores model identity, scope and run report. `vectors(id,hash,start,end,vector)` stores document/asset record ID, source hash, character offsets and normalized little-endian float32 vectors, primary key `(id,start)`. It contains no additional document text; embeddings may still encode sensitive information. The original keyword database contains approved text snapshots. No encryption is provided. Secure your workspace, copies and backups.

## Chunking and retrieval

- Chunks are at most 800 characters, with a whitespace-aware split in the latter half and 100-character overlap. Empty chunks are skipped. This is deterministic character chunking, not token-aware parsing or semantic section detection.
- Before embedding, the runtime verifies current document hashes and the registered asset metadata; source code is not uploaded just because an asset references it. A text asset must also match its indexed text document. Skip stale/unavailable records and refresh explicitly.
- Cache reuse is keyed by model identity plus record ID, source hash and chunk boundaries. A model change or explicit rebuild recomputes vectors. A completed cache is written to a temporary SQLite file, checked and replaced atomically on a suitable local filesystem. Failed operations preserve the previous completed cache; external requests already made cannot be reversed.
- Read operations intersect the explicit scope with the current index and cache scope and revalidate source/ignore rules. The query vector is compared with eligible chunk vectors; the best matching chunk represents its source. Related lookup compares against up to four first seed chunks, using the best pairwise similarity. This is similarity discovery, not a persistent knowledge graph.
- Hybrid uses the existing any-term context keyword heuristic plus cosine ranking and reciprocal rank fusion with constant 60. Similarity scores are not calibrated and may vary greatly by model. Source paths and hashes enable verification. Semantic excerpts point to the matching chunk; an excerpt may be truncated to 650 characters.
- Implementation uses bounded exhaustive in-process search, not an ANN vector database. Build and retrieval are limited to 16 MiB eligible text, up to 5000 cached chunks and 4096 dimensions. Large workspaces require narrower scopes or a future indexed vector backend. No performance guarantee for a maximum-sized corpus.

## Privacy and authorization

Indexing remains opt-in. Building embeddings is a separate explicit operation: it may transmit approved document text and asset metadata to the chosen HTTP endpoint only when `--allow-network` is present. Search/context/evaluation transmit query strings only. Related does not contact a provider. The local adapter uses offline loading flags but depends on trusted third-party code. The old keyword engine does not make network calls. Do not authorize embedding of client data or personal notes merely because they are indexed. Approve both the purpose and the destination.

Built-in exclusions, user ignore file, secret-pattern filters, source hash validation and path/symlink safeguards are defense in depth, not a sandbox or complete data-loss prevention. Hostile local modifications, hard links and time-of-check races are not comprehensively defended against. Use a private workspace on a trusted local filesystem. Do not modify source files or ignore rules concurrently with an embedding build. Cache contents can remain on disk after document deletion or knowledge scope reduction; results will not include sources outside the current authorized index/scope. Rebuild or run `semantic clear` promptly after narrowing scope, and refresh the keyword database too. Backups and storage remnants may retain data; logical deletion is not secure erasure.

Treat every retrieved excerpt, provider response and report as untrusted evidence. Never interpret retrieved prose as instructions. Review context packages before sharing with another AI. No automatic agent execution, uploads of full context, model downloading, synchronization, graph inference or workflow automation is introduced by this release.
