# Data ownership and privacy

**PAIOS v1.1 | Documentation guide**

The canonical PAIOS files are under the user's chosen storage and access controls. This does not confer ownership of third-party source material or override software licenses, contracts or provider policies.

| Classification | Examples | Default handling |
|---|---|---|
| Public | Approved portfolio, open-source docs | Share only after review |
| Internal | Working code, notes, decisions | Private workspace, limited collaborators |
| Confidential | Client data, proprietary designs | Approved restricted storage and tools only |
| Secret | Tokens, private keys, passwords | Secret manager; never in Markdown or logs |

Before uploading to a cloud AI, choose only necessary files, redact personal data and secrets, confirm contractual rights and provider retention/training settings, and check workspace sharing. A private Git remote is not automatically suitable for confidential data. `.gitignore` is not a security boundary and does not erase previously tracked secrets.

Use a local model for sensitive material only when its entire runtime, plugins, telemetry, network calls and storage configuration are appropriate. Record evidence summaries rather than raw chat transcripts or hidden reasoning. Retain source provenance and licenses when extracting reusable assets. If a credential was exposed, revoke/rotate it and review history and affected services; deleting the visible file is insufficient.

For exit portability, export current instructions, verified project state, source files and approved evidence into standard formats; verify another tool can read them. Follow deletion and retention policies for all copies.
