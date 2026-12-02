# Codex integration

**PAIOS v1.1 | Documentation guide**

Codex supports repository-level `AGENTS.md` instructions. The PAIOS entry point is not automatically discovered from an unrelated sibling directory.

1. Open a supported Codex environment in the target project. Inspect existing AGENTS.md and preserve its build, test and architecture rules.
2. Add a short PAIOS section, without replacing existing constraints:

```markdown
## PAIOS workflow
Use the PAIOS entry point and master index from the user-supplied accessible root.
Read STATUS.md and relevant project decisions before resuming work.
If external paths are blocked, use the approved local instruction bundle.
Do not expand task scope, publish, or perform destructive changes without authorization.
Run appropriate checks and report verified results; update status when permitted.
```

3. For global loading, consult the instruction discovery behavior for your installed Codex version and environment. Project-level instructions may be more specific; the agent's security and sandbox rules still apply.
4. Start a new session and explicitly supply the PAIOS path or approved bundled files. Ask which instructions are loaded and request a read-only inspection. In cloud environments, ensure the files are actually present there.
5. Review the diff, run project tests as applicable and save the handoff. Separate proposed from completed actions.

Official reference (checked 2026-12-02): [Codex workflow guidance](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex).
