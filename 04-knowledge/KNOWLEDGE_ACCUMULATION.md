# Knowledge accumulation

The objective is retrievable, trustworthy knowledge that helps future projects, not a larger directory of files.

## Suggested layout

```text
knowledge/
├── software-engineering/
├── artificial-intelligence/
├── business/
├── marketing/
└── INDEX.md
```

Keep one canonical note per concept where practical. Include title, concise explanation, use cases, assumptions, examples, references, last-reviewed date and related notes. Link rather than duplicating content. Separate general facts from project-specific observations and hypotheses.

## Capture and retrieval loop

After solving a problem, capture a brief local lesson. If transferable, generalize and promote it through the asset extraction protocol. Before starting a related task, search the knowledge index, inspect relevant notes and check whether their version and assumptions remain valid. Update obsolete entries rather than silently accumulating contradictory instructions.

## Quality checks

Can another agent find the note by problem or topic? Can it understand prerequisites without the original chat? Does evidence support the claims? Are sensitive details absent? Has the note been reused or is it merely a candidate? Keep source links and version/date for technical behavior that may change. Do not treat stored notes as automatically correct.

## Maintenance

At a project review, merge redundant notes, archive obsolete ones and add new cross-links. Do not archive or delete other user files without permission. A simple Markdown index and text search are enough initially; vector search is optional later.
