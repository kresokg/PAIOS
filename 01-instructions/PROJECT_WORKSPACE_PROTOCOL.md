# Project workspace protocol

## Global workspace

The PAIOS directory contains instructions. Sibling directories contain the results of work: projects, knowledge, library, templates, content, portfolio, business and archive. Use the actual user-selected root, not a hardcoded path.

## Project directories

| Path | Responsibility |
|---|---|
| `src/` | Application code, only where consistent with framework conventions |
| `research/` | Evidence, references and investigations |
| `learning/` | Acquired knowledge and lessons |
| `architecture/` | Diagrams, specifications and decisions |
| `docs/` | Installation, configuration, usage and maintenance |
| `traces/` | Significant observable work, experiments and failures |
| `content/` | Drafts and demos, not automatic publications |
| `portfolio/` | Verified case studies and artifacts |
| `business/` | Validation, pricing and positioning |
| `reusable/` | Candidates for reusable components and methods |
| `README.md` | Project overview, run instructions and entry point |
| `AGENTS.md` | Project-specific operating instructions |
| `STATUS.md` | Current milestone, blockers, tests and next action |

Preserve standard directories required by the framework (`app/`, `tests/`, `scripts/`, `config/`, etc.). Begin with the minimum needed. Create additional directories when a real artifact warrants them. Git does not track empty directories; only add a placeholder if required by the tool or intended template.

## Event-driven maintenance

| Event | Update |
|---|---|
| New significant research | `research/` with sources and date |
| Architectural choice | `architecture/decisions/` using decision template |
| Feature or behavior change | Implementation and affected docs/tests |
| Meaningful failure or experiment | `traces/` with actual outcomes |
| Reusable lesson | `learning/` or `reusable/` |
| Milestone reached | `STATUS.md`, portfolio or content when useful |
| Validation result | `business/` with evidence, not assumed demand |
| Session ends | `STATUS.md` and optional trace |

## Safety and verification

Inspect first; propose migrations before moving existing code. Keep private artifacts outside public repositories or explicitly ignored; an ignore file does not erase previously tracked secrets. Review changes and run relevant tests. Update the project's instructions rather than silently replacing them. Do not duplicate every artifact into the global workspace; promote selectively via the asset extraction protocol.
