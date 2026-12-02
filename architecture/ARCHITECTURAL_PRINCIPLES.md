# Architectural principles

1. Local-first and user-owned: core documents and runtime work offline.
2. Platform, provider and model neutrality: platform-specific locking and future providers live behind narrow boundaries.
3. Human-readable durable data: Markdown and JSON remain exportable.
4. Separation of policy, interface, application services and persistence.
5. Incremental implementation: architecture is a direction, not a reason to ship speculative dependencies.
6. Compatibility: preserve existing CLI contracts and schema unless migration is necessary.
7. Explicit permissions and least privilege; no implicit network operations or destructive actions.
8. Reproducible tests and evidence; distinguish reported results from verified results.
9. Derived data is rebuildable, with provenance and bounded retention.
10. Prefer simple implementations until actual use justifies complexity. Record exceptions in technical decisions.
