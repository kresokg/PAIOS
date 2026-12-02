# AI collaboration trace

A trace records meaningful observable collaboration events, not private reasoning or a complete transcript. Capture a concise record that explains what was tried, why a documented choice was made, and what happened.

## When to capture

At a significant decision, surprising result, failed experiment, completed milestone, transfer to another agent or end of session. Avoid logging every trivial command.

## Entry fields

Date and project; objective; instructions and inputs; actions and files affected; evidence or test output; decision and short rationale; failures or unknowns; reusable lesson; next action. Use `../templates/TRACE.md`.

## Evidence conventions

Mark outcomes as `verified`, `observed`, `inferred`, `proposed` or `not tested`. A command shown in a response is not a command executed. A generated code file is not proof of working functionality. Link to safe source artifacts rather than reproducing private or voluminous output.

## Session handoff

Update STATUS.md with goal, milestone, changes, tests, current blockers, next action, scope boundaries and relevant references. Another agent reads it, checks the actual project and reconciles discrepancies before continuing. Save only if filesystem access is authorized; otherwise provide a copyable handoff.

## Privacy

Redact secrets, tokens, private personal details and confidential client data. Avoid raw prompts or logs if they contain sensitive content. Keep sensitive traces outside public repositories and only share necessary excerpts. Never request hidden chain-of-thought; record public-facing explanations and verifiable actions instead.
