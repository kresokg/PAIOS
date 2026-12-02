# Claude chat integration

**PAIOS v1.1 | Documentation guide**

1. Create a Claude Project if available, or open a normal chat.
2. Add the PAIOS handbook or selected entry point/procedure files to project knowledge or attach them. Add concise PAIOS instructions in the project's instruction field when supported.
3. Include the current project STATUS.md, README and relevant decisions. Keep confidential projects separate and confirm provider data policies.
4. Use the [generic activation prompt](GENERIC_AGENT.md). Ask Claude to state what context it can access and distinguish planned work from actual writes.
5. Export the handoff and any useful artifacts to the canonical local workspace. Replace stale uploaded status in later sessions.

Do not treat Claude chat, Claude Code and other file-capable modes as identical. Their filesystem access, tools and persistence differ. If no approved local access exists, work through uploads and exports.

Official reference (checked 2026-12-02): [Claude projects setup](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects).
