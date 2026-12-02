# Dashboard user guide

The command center is a browser interface for a single local workspace. It uses actual runtime results, not simulated progress. The side navigation exposes ten pages and the top bar displays the selected path. Every page includes operation buttons and appropriate forms; read-only list operations run when all required inputs are available. Refresh reloads the current view and resets the operation form. There is no live background polling. Use the full JSON record for exact IDs, source paths, results and provenance. All workspace-changing forms require explicit confirmation; approvals also require the existing exact digest and reviewer notes.

| Page | Tasks |
|---|---|
| Overview | Real counts, health, project/task activity and approval inbox |
| Projects | List, inspect, create or adopt; no project deletion |
| Sessions | Status, start/end, task context with explicit cross-project/global options and byte budget |
| Knowledge | Index status, explicitly scoped refresh, keyword search and record inspection, semantic cache status |
| Library | Asset references, proposals, version catalog, search, promotion, reuse, integrity verification |
| Workflows | Definitions, dry-run planning, run history, full status, start, resume, cancel, reconcile |
| Agents | Register, list, inspect, disable and view queue metrics |
| Tasks | Task queue, grouped state board, delegation, report inspection, retry/recover/cancel |
| Approvals | Pending workflow gates, submitted tasks and library proposals; exact-hash review forms |
| Settings | Read configuration, diagnostics and explicit initialization |

## Review practices

Use the pending review inbox to find a task, library proposal or workflow gate. Inspect its actual data and original sources outside the dashboard when necessary. Review buttons can prefill identifiers and fingerprints from inspected results, but do not execute approval. Enter a truthful reviewer name and review notes and confirm. A workflow approval is not execution; resume separately. A task report is not necessarily true; evaluate the evidence and tests. A library proposal requires checking the source bytes, confidentiality, reuse rights, requirements and dependencies. A hash binds the decision to exact content, not the identity or competence of the reviewer.

## Working with agents

The dashboard is a human-operated UI. Keep coding agents in their existing authorized terminal/chat environments. Use `context` to create a bounded task package; review the data before external sharing. Register agents and delegate tasks through the UI, then have external workers claim, retrieve handoffs and submit using the v5 CLI. Lease tokens are deliberately not exposed by the UI. Do not place secrets in objectives, reports, screenshots or browser notes. Use project-specific Git branches/worktrees or explicit file ownership. PAIOS is cooperative and does not sandbox agents.

## CLI-only operations

The interface is a curated subset, not full CLI parity. The CLI remains the authoritative fallback for workflow registration, semantic build/search/evaluation/clear and model configuration, worker lease claim/renew/execute/handoff/submit/fail, knowledge rebuild and additional command options. There is no arbitrary file browser, upload, shell runner, network provider execution, project deletion or direct storage editing in the GUI. A failed operation may have partial effects: inspect actual state before retrying. Workflow and task recovery use the existing explicit reconciliation rules.

## Accessibility and display

The UI is responsive and uses labelled native forms, keyboard focus outlines, a skip link, status announcements and text status labels. Tables can scroll horizontally within their panels. These are implementation choices; browser accessibility conformance and real mobile-device testing have not been independently verified. Do not infer agent intelligence or project completion percentage from queue metrics.

See [quickstart](QUICKSTART_V6.md) and [security guide](LOCAL_SECURITY_AND_TROUBLESHOOTING.md).
