# Gemini integration

**PAIOS v1.1 | Documentation guide**

## Gemini chat or Gem
Use a normal chat with attached files or create a custom Gem in the web interface if available. Add a concise activation instruction and relevant knowledge files. Supply the actual project status and ask for a read-only context summary. Export useful drafts to your local workspace; chat access does not imply local file writes.

## Gemini CLI
Gemini CLI supports `GEMINI.md` context files. In the target project, preserve existing context and add a short reference to the PAIOS entry point and actual accessible root. Example:

```markdown
## PAIOS context
Use PAIOS v1.1 from the user-supplied root. Read its AGENTS.md and MASTER_INDEX.md and the current project status. Report inaccessible files; use a local approved bundle if needed. Verify any authorized change and save a handoff.
```

Confirm the installed tool's discovery and permission behavior; do not assume `AGENTS.md` is loaded automatically without configuration. Test in a fresh session. Keep project context separate from secrets and minimize cloud uploads.

Official references (checked 2026-12-02): [Gems](https://support.google.com/gemini/answer/15146780), [Gemini CLI context files](https://geminicli.com/docs/cli/gemini-md/).
