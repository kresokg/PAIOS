# Asset extraction protocol

A project generates local assets. Promote only useful, reviewed assets to the global library, rather than copying the whole project.

## Workflow

1. Identify a candidate (code component, prompt, workflow, template, technical lesson, architecture pattern).
2. State the problem it solves and at least one plausible reuse scenario.
3. Check ownership, license, confidentiality and dependencies. Remove project-specific data, secrets and names as appropriate. Do not generalize away constraints that matter.
4. Create a standalone artifact with usage notes, examples, prerequisites and provenance. Test it independently where applicable.
5. Mark validation status (experimental, verified in one project, verified across projects). Record source project, date, license and version using `../templates/ASSET.md`.
6. Obtain approval for promotion to shared storage, especially where client or private material is involved. Keep a canonical version; point other projects to a versioned copy or dependency.
7. On reuse, record the actual outcome and update the library only after checking compatibility.

## Destination

Code, scripts, prompts, templates and workflows belong in `workspace/library/`; conceptual lessons belong in `workspace/knowledge/`. Project-specific documentation remains in its repository. Public portfolio material must be separately reviewed and approved.

## Rejection criteria

Do not promote assets with unclear rights, unremoved sensitive data, no plausible reuse, unresolved critical dependencies or misleading verification claims. Leave useful but immature assets as local candidates.
