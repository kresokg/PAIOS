# Cloud development environments

**PAIOS v1.1 | Documentation guide**

Use a cloud IDE, hosted development workspace or approved remote AI tool only if its filesystem and storage model match your needs.

1. Create a private workspace/repository under your account or organization. Import only authorized project and PAIOS files. Keep them separate logically, even if the environment exposes a single root.
2. Extract PAIOS into a persistent directory, or attach a minimal instruction bundle within the project if access is sandboxed. Record actual paths and versions.
3. Confirm whether storage survives restarts, whether outbound network is allowed, and which actions require approval. Configure project-specific secrets with the platform's secret mechanism, not Git.
4. Load AGENTS.md and project status; run a small read-only check, then an approved smoke test. Verify which changes are local to the cloud.
5. Commit/export reviewed files and handoff before closing an ephemeral environment. Confirm retrieval from a second session.

Cost, compute limits, data residency and retention vary by service. Set budget limits before enabling paid compute or API calls. Do not assume a cloud agent sees your local disk or that it can persist project state without a save/export step.

See [data ownership](../08-portability/DATA_OWNERSHIP.md) and [backup](../08-portability/BACKUP_AND_RECOVERY.md).
