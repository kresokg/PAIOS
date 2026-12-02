# Security architecture

Trust boundary: the local operator and authorized AI tooling. PAIOS is not a sandbox and does not enforce the AI tool's permission model. Do not run as administrator just to bypass errors. Use a private workspace, limited OS permissions and inspect files before sharing.

Current controls: slug validation; relative path checks and refusal of symlink descendants; non-overwriting project adoption; atomic per-file JSON writes; cooperative OS writer lock with bounded timeout and release on process exit. Read-only commands do not create lock files. The lock protects only participating v2.1 CLI writers on a suitable local filesystem. Old clients, editors, sync tools and direct service calls can bypass it. It is not a defense against hostile local processes, hard links, junctions or time-of-check races. Avoid simultaneous sync writers and network filesystems without validation. Never delete or replace the lock file during use.

Threats and handling: corrupted metadata -> stop writes, preserve evidence and restore backup; prompt injection in indexed files (future) -> treat retrieved content as data, not authority; secret exposure -> exclude sensitive files, review before context export; external provider leakage -> explicit scoped consent; unauthorized task execution -> future workflow approvals and capability-limited adapters; disk exhaustion/interruption -> inspect partial project directories, restore if needed. No automatic secret scanner or encryption is shipped. Context export contains paths and user-reported session data. Keep it private unless reviewed.

## v3.0 knowledge data

The SQLite index contains copies of text and asset descriptions. It is not encrypted by PAIOS. Apply explicit scope, built-in exclusions, user ignore rules and bounded reads; these are safeguards, not secret-detection guarantees. Treat indexed text as untrusted data. See [index privacy](../13-knowledge/INDEX_PRIVACY.md).


v3.1 task context defaults to the current project; cross-project/global scope requires explicit flags. Live document hashes are checked before inclusion. Session reports may be excluded; basic pattern redaction is not guaranteed confidentiality. Treat evidence as data; review before sharing. See [context privacy](../14-context/CONTEXT_ARCHITECTURE.md).

## v3.2 provider boundary

HTTP embedding operations require explicit per-command consent and endpoint, HTTPS except loopback, no redirects and no implicit proxies. Approved chunks or queries may leave the machine; cached vectors are sensitive and not encrypted. Local adapter is not a sandbox. See [privacy and limits](../15-semantic/SEMANTIC_ARCHITECTURE.md) and [provider contract](../15-semantic/EMBEDDING_PROVIDERS.md).


## v3.3 library boundary

Explicit hash-bound approval and version verification are workflow controls, not authentication. No code execution. Non-overwriting copy, basic exclusions, cooperative lock and orphan reporting. Privacy and crash recovery limits: [library architecture](../16-library/LIBRARY_ARCHITECTURE.md).


## v4.0 update

Workflow mutation requires hash-bound per-attempt approval. No arbitrary command/network execution. Trust local OS access; approval records are not authenticated and do not bind current workspace state. See [workflow architecture](../17-workflows/WORKFLOW_ARCHITECTURE.md).

## v5.0 implementation update

The cooperative agent registry and leased task queue are implemented in `paios_core/agents.py`. See [orchestration architecture](../18-agents/ORCHESTRATION_ARCHITECTURE.md), [CLI](../18-agents/ORCHESTRATION_CLI.md) and [recovery](../18-agents/LEASES_AND_RECOVERY.md). The additive JSON catalog uses the existing writer lock. Scope and capabilities are cooperative, not OS authorization; no model runner, sandbox, authenticated identity or distributed scheduling. The workflow bridge enqueues tasks only after approval. No existing data conversion.


## v6.0 dashboard update

The dashboard binds IPv4 loopback only, validates exact Host and Origin plus random per-server token for API calls, and serves fixed static routes with CSP and no-store headers. It does not authenticate users or sandbox workers. See [local security](../19-dashboard/LOCAL_SECURITY_AND_TROUBLESHOOTING.md).


## v7.0 update

Stage review is an operator attestation, not authenticated identity or test runner. Private/symlink/ignored evidence is refused; source bytes are hashed, not copied. No external transmission or publication by factory.
