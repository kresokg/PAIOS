# Project templates

Choose the lightest structure that supports the outcome. These are layout specifications, not runnable applications or framework scaffolds. Actual copyable Markdown starter files live in `../templates/`.

## Minimal experiment

```text
project/
├── README.md
├── AGENTS.md
├── STATUS.md
└── src/ (or a single script)
```

Use for a small utility or experiment. Add tests when implementation is nontrivial.

## Standard application

```text
project/
├── src/ (or native framework layout)
├── tests/
├── docs/
├── architecture/decisions/
├── README.md
├── AGENTS.md
└── STATUS.md
```

## Agentic application

```text
project/
├── src/ (agents, tools, orchestration, interfaces)
├── tests/ (unit, integration, evaluation cases)
├── architecture/decisions/
├── docs/
├── traces/ (redacted, bounded)
├── README.md
├── AGENTS.md
└── STATUS.md
```

Specify tool permissions, retry limits, cost caps, output validation and human approval points. Avoid introducing a multi-agent framework until a single-agent baseline is measured.

## Commercial application

Start with the standard or agentic layout and add `business/`, `portfolio/`, `content/` and `reusable/` only as needed. Document buyer, problem, pricing hypothesis, validation evidence, costs, privacy obligations and support expectations before launch.

## Research project

```text
project/
├── research/ (sources, evidence, analysis)
├── learning/
├── docs/ (report or deliverable)
├── README.md
├── AGENTS.md
└── STATUS.md
```

Define evidence quality and research question. No source directory is needed without code.

## Starting files

Copy PROJECT_BRIEF.md into the project as a brief or incorporate it into README.md. Adapt PROJECT_AGENTS.md as AGENTS.md; replace all placeholders. Copy STATUS.md. Use DECISION.md, TRACE.md, ASSET.md and PROJECT_REVIEW.md when relevant. Never assume a template overrides the project's existing build conventions.
