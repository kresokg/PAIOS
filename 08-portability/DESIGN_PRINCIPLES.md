# Design principles

**PAIOS v1.1 | Documentation guide**

These are normative design objectives for PAIOS extensions, not claims that executable integrations already exist.

| Principle | Requirement / acceptance criterion |
|---|---|
| OS agnostic | Core documents open without platform-specific tooling |
| Model agnostic | Workflows can be explained to a different capable model |
| Provider agnostic | Canonical project state is not trapped in a vendor chat |
| Local-first | Core files can be stored, read and edited offline |
| Portable | A copied workspace can be understood using relative references |
| Modular | One guide or adapter can change independently |
| Extensible | New adapters reference the core rather than rewrite it |
| Human-readable | A person can recover project intent without AI |
| Version-controlled | Revisions and decisions can be tracked and reversed |
| User-owned | User can export and maintain files outside any AI service |
| Backward-compatible where practical | Existing project layout and rules remain valid or have a documented migration |
| Service independence | Manual core workflow needs no proprietary service; optional services disclose dependencies |

## Trade-offs
Local-first does not mean all AI inference is local: cloud tools may transmit supplied context. Portability does not imply identical model behavior. Security and project conventions take precedence over a neat folder tree. Prefer minimal documentation and proven workflows to speculative automation.

## Change review
Before accepting an extension, ask: What actual problem does it solve? Does it introduce mandatory vendor dependencies, secrets, destructive actions or duplicate sources of truth? Can the user operate without it? How is it tested, versioned and rolled back? Record the outcome using [DECISION.md](../templates/DECISION.md).
