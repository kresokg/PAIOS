# Your first PAIOS project: startup intelligence prototype

**PAIOS v1.1 | Documentation guide**

## Goal
Build a small, verifiable tool that imports a handful of public Hacker News items from an authorized source or local sample file, stores them and displays a filterable list. This is a tutorial scenario, not an already implemented product or validated business.

## Step-by-step
1. Establish the workspace and load the PAIOS entry point. Choose the minimal template; use the [project brief](../templates/PROJECT_BRIEF.md).
2. Define acceptance: a sample of at least five records imports; each has title/source URL; duplicates are handled; list can be filtered; tests or a reproducible smoke check demonstrate this. Use synthetic fixtures if external data access is not available. Respect data terms and avoid unnecessary scraping.
3. Ask the agent to propose a small stack, directory tree and test approach. Approve only the chosen scope. Do not add a multi-agent framework, payments, login or deployment yet.
4. Create `README.md`, `AGENTS.md`, `STATUS.md`, application source and test files as appropriate. Record key choices in `architecture/` only if useful.
5. Implement the importer, storage and list incrementally. Run tests and inspect output. Label any failures; do not invent pass results.
6. Document how to run it and what you learned. Prepare a screenshot or demo only after it exists; redact private data. Extract a reusable parser only after review.
7. Consider one audience and talk to potential users before building commercial features. Save a handoff and decide whether to continue, pivot or archive.

## Activation prompt
> Initialize a minimal startup intelligence prototype using PAIOS. First present a project brief, directory tree, scope and acceptance criteria. No paid services, publication, scraping outside permitted sources or existing project changes. After approval, implement the smallest working milestone, test it and record a handoff.

## Example end-state (illustrative, not evidence)
`STATUS.md` might say: milestone = import/filter; tests = pending until run; next action = implement duplicate check; blocker = source access not confirmed. Replace with actual verified results.
