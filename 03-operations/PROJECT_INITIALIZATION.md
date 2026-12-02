# Project initialization

## Inputs

User objective, target user (if relevant), workspace path, current constraints, budget and first useful deliverable. For unclear or low-stakes details, propose defaults. Confirm permission for filesystem work.

## Procedure

1. Inspect the workspace and available project templates. Check whether a directory or repository with the proposed name already exists.
2. Define the problem, first milestone, acceptance criteria, scope exclusions and risk. Capture in a project brief.
3. Choose the simplest appropriate template. Use native framework scaffolding where needed. Present a plan before consequential changes.
4. After authorization, initialize README.md, AGENTS.md and STATUS.md; create necessary folders. Include a reference to PAIOS or attach relevant instructions if the agent cannot reach the global directory.
5. Set up version control if appropriate and authorized; create an ignore policy before committing. Do not create a remote or publish by default.
6. Build a minimal test or first research sample, record the results and set the next task.

## Acceptance criteria

The project has a unique location, objective, small first milestone, clear scope, known run or research procedure, and a way to resume. No existing files are overwritten without approval. The agent reports what it actually created, tested and could not verify.

## Prompt

> Initialize a new project for [objective] using PAIOS. First inspect my workspace and propose a minimal layout, milestone, acceptance criteria and constraints. After I approve the scope, create the starting files and verify what you can. Do not publish, spend money or overwrite an existing project.
