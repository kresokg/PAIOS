# AI-Native Workspace Organization

**Version:** 1.0  
**Purpose:** Organize a personal development environment, individual software projects, and AI-assisted development sessions so that knowledge, software, and reusable capabilities accumulate across projects.

## 1. Three levels of organization

Apply the Project Workspace Organization Protocol at three levels, with different responsibilities.

| Level | Scope | Responsibility |
|---|---|---|
| Global | Personal development workspace | Preserve shared methodologies, knowledge, templates, and reusable assets across projects. |
| Project | New and existing projects | Organize project-specific code, documentation, learning, and other outputs. |
| Operational | Individual development sessions | Maintain project organization, capture significant decisions, and extract useful assets during work. |

```mermaid
flowchart TD
    A[Global personal development workspace] --> B[New projects]
    A --> C[Existing projects]
    B --> D[AI-assisted development sessions]
    C --> D
    D --> E[Software, knowledge and reusable assets]
    E --> A
```

The global workspace is the permanent foundation. Individual projects evolve independently while contributing to that foundation.

## 2. Global workspace structure

On Ubuntu, establish a central workspace, for example `~/workspace/`.

```text
workspace/
├── projects/
│   ├── startup-intelligence/
│   ├── osint-platform/
│   └── agent-workspace/
├── protocols/
│   ├── EHAIP.md
│   ├── PCVC.md
│   └── PROJECT_WORKSPACE_PROTOCOL.md
├── templates/
│   ├── minimal-project/
│   ├── web-app/
│   ├── ai-agent/
│   └── saas/
├── knowledge/
│   ├── software-engineering/
│   ├── artificial-intelligence/
│   ├── business/
│   └── marketing/
├── library/
│   ├── components/
│   ├── prompts/
│   ├── workflows/
│   └── scripts/
├── research/
├── content/
├── business/
├── portfolio/
├── archive/
├── README.md
└── AGENTS.md
```

### Directory responsibilities

| Path | Purpose |
|---|---|
| `projects/` | Active software projects, each with its own technical requirements and version control where appropriate. |
| `protocols/` | General AI collaboration, value creation, and workspace organization instructions. |
| `templates/` | Ready-to-use structures for different project types. |
| `knowledge/` | Generalized knowledge accumulated across projects. |
| `library/` | Reusable software components, prompts, workflows, and scripts. |
| `research/` | Research not tied to a particular project. |
| `content/` | General articles, publishing plans, and personal branding assets. |
| `business/` | Overall business strategy, market opportunities, and commercial planning. |
| `portfolio/` | Master portfolio, project summaries, and evidence of capabilities. |
| `archive/` | Completed, inactive, or abandoned projects and materials. |
| `README.md` | Workspace overview and navigation. |
| `AGENTS.md` | Workspace-wide instructions for AI agents, where supported. |

Projects may come and go, but the accumulated knowledge, protocols, and reusable capabilities remain.

## 3. Applying the organization to new projects

Apply the protocol most consistently when initializing new substantial projects.

```text
projects/
└── new-project/
    ├── src/
    ├── research/
    ├── learning/
    ├── architecture/
    ├── docs/
    ├── traces/
    ├── content/
    ├── portfolio/
    ├── business/
    ├── reusable/
    ├── README.md
    └── AGENTS.md
```

| Path | Responsibility |
|---|---|
| `src/` | Application source code. |
| `research/` | Project-specific research and references. |
| `learning/` | Concepts and lessons acquired during development. |
| `architecture/` | System design, diagrams, specifications, and decisions. |
| `docs/` | Installation, configuration, usage, and technical documentation. |
| `traces/` | Development logs, experiments, and AI collaboration summaries. |
| `content/` | Articles, posts, tutorials, and demonstrations. |
| `portfolio/` | Case studies, screenshots, and evidence of capabilities. |
| `business/` | Customer validation, pricing, positioning, and monetization. |
| `reusable/` | Candidate components, prompts, templates, and methodologies for reuse. |
| `README.md` | Project overview and entry point. |
| `AGENTS.md` | Project-specific instructions for AI coding agents. |

### Project templates

| Template | Intended use |
|---|---|
| Minimal | Scripts, experiments, and prototypes. |
| Standard | General software development. |
| Agentic | AI agents and automation systems. |
| Commercial | SaaS and digital products. |
| Research | Investigations and knowledge development. |

Select a template proportionate to the project's complexity. Add conventional directories such as `tests/`, `config/`, `scripts/`, and `assets/` where appropriate. Respect framework-specific layouts rather than forcing everything into `src/`.

### Prompt for new projects

> Initialize a new project within my global development workspace.
>
> Read the master protocols located in the protocols/ directory.
>
> Select the appropriate project template based on the project's purpose, technical requirements and complexity.
>
> Create the project structure, initialize project-specific README.md and AGENTS.md files, and establish the rules for maintaining documentation, learning assets, development traces, reusable components and other relevant outputs.
>
> Keep the structure proportionate to the project's actual needs.

## 4. Applying the organization to existing projects

Migrate existing projects carefully. Moving source files can break imports, dependencies, configuration, and deployment.

1. **Audit:** Understand the existing project structure.
2. **Map:** Identify where existing files belong within the new methodology.
3. **Preserve:** Protect functioning code and framework conventions.
4. **Extend:** Add missing organizational directories where useful.
5. **Extract:** Recover useful knowledge, architecture, and reusable components from existing work.
6. **Verify:** Test that the application still works.
7. **Maintain:** Apply the protocol to future development.

### Prompt for existing projects

> Analyze this existing project and evaluate its structure against my Project Workspace Organization Protocol.
>
> Create a migration plan identifying existing assets, missing organizational components and potential improvements.
>
> Preserve working source code, imports, dependencies, framework conventions and deployment configurations.
>
> Recover useful architectural knowledge, technical decisions, documentation and reusable components from existing project files and available development history.
>
> Distinguish verified information from inferred information.
>
> Introduce the new organizational structure incrementally. Do not delete, overwrite or relocate critical files without approval.
>
> Establish project-specific instructions in AGENTS.md and verify functionality after any structural changes.

## 5. Relationship between global and project assets

**Projects generate assets. The global workspace accumulates them.**

```mermaid
flowchart TD
    A[Project A] --> D[Extract and generalize]
    B[Project B] --> D
    C[Project C] --> D
    D --> E[Global workspace]
    E --> F[Knowledge]
    E --> G[Components]
    E --> H[Prompts]
    E --> I[Workflows]
    E --> J[Templates]
    E --> K[Methods]
    F --> L[Future projects]
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Extract reusable assets from individual projects, remove unnecessary project-specific dependencies, and make them accessible to future projects.

| Project-specific asset | Global reusable asset |
|---|---|
| Reddit collector | General data collection module |
| Project database architecture | Database design template |
| AI classification prompt | Reusable classification methodology |
| Dashboard implementation | Dashboard component library |
| Development trace | General AI collaboration best practices |
| Product pricing strategy | SaaS pricing framework |
| Technical problem solution | Engineering knowledge base |

Only promote assets to the global workspace when they have meaningful reuse potential. Avoid duplicating everything. Preserve provenance and relevant licensing, remove secrets and confidential information, and distinguish tested components from untested candidates.

## 6. Organizational hierarchy of AI instructions

```mermaid
flowchart TD
    A[Global instructions] --> B[Methodology protocols]
    B --> C[Project templates]
    C --> D[Project instructions]
    D --> E[Task instructions]
```

| Layer | Responsibility |
|---|---|
| Global instructions | General preferences and operating principles. |
| Methodology protocols | EHAIP, PCVC, and workspace organization. |
| Project templates | Default structure for different project types. |
| Project instructions | Project-specific architecture, constraints, and `AGENTS.md`. |
| Task instructions | Immediate objective of a development session. |

### Complementary protocols

| File | Governs |
|---|---|
| `EHAIP.md` | Emergent Human–AI Interaction Protocol: how to collaborate, think, learn, and explore with AI. |
| `PCVC.md` | Project-Centric Value Creation: how projects generate multiple forms of value. |
| `PROJECT_WORKSPACE_PROTOCOL.md` | How project assets and knowledge are physically organized and maintained. |
| `AGENTS.md` | Operational instructions for the workspace or individual project. |

Keep general methodologies separate from project-specific requirements so they can be improved centrally. The hierarchy is a conceptual organization, not a guarantee of how any particular agent resolves conflicting instructions. Configure the coding agent to discover or explicitly read the relevant files. Merely storing Markdown files on disk does not make an AI aware of them.

## 7. Recommended implementation order

| Priority | Action |
|---|---|
| 1 | Establish the global workspace. |
| 2 | Store existing methodology files. |
| 3 | Create standardized project templates. |
| 4 | Establish global AI instructions. |
| 5 | Initialize the next project using the system. |
| 6 | Test and refine the methodology. |
| 7 | Gradually migrate important existing projects. |
| 8 | Extract reusable assets across projects. |
| 9 | Automate workspace maintenance where useful. |

## 8. What this organization can evolve into

| Level | System |
|---|---|
| 1 | Standardized folder structure |
| 2 | Standardized project templates |
| 3 | AI-managed development workspace |
| 4 | Cross-project knowledge management system |
| 5 | Reusable software component ecosystem |
| 6 | Personal software factory |
| 7 | AI-native entrepreneurial operating system |

These are possible levels of development, not capabilities automatically created by the folder structure.

The organization connects modular software development, AI collaboration, knowledge accumulation, documentation, and project-centric value creation into a common foundation.

## Conclusion

**Start globally, apply consistently to new projects, and migrate existing projects gradually.**

The global workspace should be permanent, while individual projects remain independent and evolve over time. Each project can contribute verified knowledge, reusable components, documentation, portfolio evidence, and commercial opportunities to the wider workspace.

Keep the structure proportionate to the work. The objective is to accumulate capabilities and useful assets, not merely to accumulate folders.
