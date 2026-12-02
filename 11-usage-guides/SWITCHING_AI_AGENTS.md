# Switching AI agents

**PAIOS v1.1 | Documentation guide**

Use a handoff instead of assuming providers share memory.

## Export from source agent
- Current objective and scope; user-approved decisions and constraints.
- Relevant files or revision identifiers; actual changes and tests (commands/results where safe).
- Open questions, blockers, next action, PAIOS version.
- Relevant source references and data classification; redact secrets and irrelevant personal material.

Save the handoff in project STATUS.md or a separate trace using [STATUS template](../templates/STATUS.md) and [trace template](../templates/TRACE.md). Include links rather than full logs where accessible.

## Import into destination agent
Provide PAIOS entry point/handbook, project rules, README, status and relevant evidence. Use the [generic integration guide](../10-ai-integrations/GENERIC_AGENT.md). Ask the destination agent to summarize its understood scope, inspect actual state if permitted, identify missing context and propose the next action. Resolve discrepancies before changing files.

## Example
> Resume from the supplied handoff. Treat it as a claim to verify against current files, not proof that tests passed. Do not redo completed work or change scope. Report missing access and continue only the next authorized action.

## Completion check
The destination can explain the objective and next action, correctly identify unverified claims, and produce a new handoff readable by the source. Provider-specific memory, tool permissions and credentials are not transferred by copying Markdown.
