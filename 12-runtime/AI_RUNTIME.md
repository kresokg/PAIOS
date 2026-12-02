> v2.1 users: consult [current quickstart](QUICKSTART_V2_1.md). Historical v2.0 instructions remain applicable except for version and locking details.

# Using the CLI with AI agents

## Activation prompt

Copy and replace both paths:

> Use PAIOS v2.0 as the working methodology. The PAIOS distribution is at [actual distribution path] and the workspace is at [actual workspace path]. Read AGENTS.md, MASTER_INDEX.md, 12-runtime/QUICKSTART_V2.md and 12-runtime/CLI_REFERENCE.md. Check Python and filesystem access; report limitations. Use the CLI to inspect workspace/project state. Run the read-only doctor first. Do not create or adopt projects, change files, synchronize, publish or transfer data without the scope I authorize. When working on a specific project, read its own instructions and use context to retrieve its last handoff. At session end, record actual changes, tests, blockers and next action using session end. Never claim an operation succeeded without checking the result.

## Workflow

1. User identifies a goal and project. Agent confirms the actual environment and reads relevant instructions.
2. If authorized, initialize or create/adopt a project. Use `context NAME` to obtain state.
3. Start a session if none is active. Work in the project using normal development tools, not by trying to make the CLI implement features.
4. Verify actual changes with appropriate tests. Keep secrets out of handoff text and registry descriptions.
5. End the session with a concise, factual report; register verified existing file references only when useful and authorized.
6. A later agent reads context, checks current files, resolves discrepancies and starts the next session.

Coding agents with terminal access can execute commands directly when permitted. Chat-only models can read uploaded Markdown and sanitized context but cannot manipulate the local workspace; ask for commands or copyable handoffs and run them yourself. For provider-specific setup see the existing `10-ai-integrations/` guides. PAIOS does not automatically configure providers or override tool permission prompts. Never expose a full workspace or secret-bearing files merely to provide context.
