# Claude Code integration

**PAIOS v1.1 | Documentation guide**

Claude Code supports persistent project instructions in `CLAUDE.md`. Use a small bootstrap rather than copying all PAIOS files into it.

1. Install/configure Claude Code according to its official documentation for your OS. Open it in your project directory.
2. Inspect existing `CLAUDE.md` and project `AGENTS.md`. Merge, do not overwrite, existing rules. Add a section such as:

```markdown
## PAIOS
The shared PAIOS root is /replace/with/actual/path.
Read its AGENTS.md and MASTER_INDEX.md when a PAIOS task begins.
Load only the relevant procedure and this project's AGENTS.md and STATUS.md.
If the shared path is unavailable, report it and ask for an approved context copy.
Respect project scope and permissions; verify changes and record a handoff.
```

3. Replace the placeholder. If the agent cannot access the external root, copy the approved minimum bundle inside the repo and point to it with a relative path. Avoid embedding machine-specific absolute paths in shared repos; use a local note or explicitly supplied path instead.
4. Start a fresh session and request a read-only context check. Confirm actual file access and review permissions before authorizing writes or shell commands.
5. After work, inspect diffs, test results and saved STATUS.md. Do not assume auto memory replaces the project handoff.

Official reference (checked 2026-12-02): [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works).
