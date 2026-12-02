# Factory command reference

All commands return JSON (the `markdown` field in `factory report` is an exportable draft). Use `python3 paios.py factory COMMAND --help` for flags. Existing CLI operations remain unchanged.

| Command | Input and operation |
|---|---|
| `idea-add NAME` | `--objective`, `--audience`; captures idea, no project created |
| `ideas` | list idea registry and evaluation history |
| `evaluate NAME` | seven 1–5 integers: `--learning --software --reuse --portfolio --content --demand --revenue`, plus `--notes` |
| `create NAME` | `--idea IDEA --project PROJECT`; existing registered project, evaluated idea, one production per project |
| `list` | production summaries, reviewed-stage counts |
| `show NAME` | stage template, task states, review history |
| `delegate NAME` | optional `--agent`, `--stage`; current stage only; reserves ID then enqueues exactly one task on cooperative retry |
| `inspect NAME` | repeat `--evidence PROJECT_RELATIVE_PATH` (1–12); requires accepted task; yields exact SHA-256 review fingerprint |
| `review NAME` | same evidence list, `--sha256`, `--decision accept\|hold`, `--reviewer`, `--notes`; verify also `--tests-outcome passed\|failed\|not-run` |
| `rework NAME` | `--notes`; only current unreviewed stage, no live or queued task replacement; reconcile external effects first |
| `report NAME` | draft evidence record, stage provenance, current-source verification and pillar progress |

Idea score = weighted mean; demand and revenue each weight 2, other dimensions each weight 1. This is a subjective estimate, not predicted revenue or statistical measurement. Production snapshots the latest evaluation at creation; subsequent evaluations do not rewrite history.

## Workflow bridge

Register `examples/workflows/factory-stage.json` with `workflow register`, then `workflow plan factory-stage --inputs '{"production":"radar","stage":"discover"}'`. Use `workflow run` with identical inputs, review the exact pending approval, approve and resume using existing workflow commands. The action `factory.delegate` takes required `name` and `stage` and optional `agent`; a changed current stage refuses execution. It enqueues or returns the reserved task, not a completed stage. Do not claim completion until the task and evidence gate are reviewed.

## Browser

Factory page exposes all eleven factory commands with confirmation for writes. Inspect a stage and use the review action; review source files locally before accepting. Task claim/renew/handoff/submit remain CLI operations. Dashboard requires the local host, origin and per-server token. No remote access or multi-user authentication.
