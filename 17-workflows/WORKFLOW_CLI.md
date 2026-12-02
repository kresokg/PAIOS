# Workflow CLI and definition contract

All commands use `python3 paios.py [--workspace PATH] workflow COMMAND`. Default output is formatted JSON; `--json` before `workflow` makes it compact.

| Command | Arguments | Behavior |
|---|---|---|
| register | FILE | Validate a local JSON file; store a new immutable-by-CLI name |
| list | none | List names |
| show | NAME | Show definition and SHA-256 |
| plan | NAME `--inputs JSON` | Dry run; resolve argument references; no side effects |
| run | NAME `--inputs JSON` `--max-steps N` | Persist snapshot and advance |
| resume | RUN_ID `--max-steps N` | Continue existing snapshot |
| status | RUN_ID `--full` | Summary or full private state |
| runs | none | List run summaries |
| approve | RUN_ID STEP `--sha256 HASH --reviewer TEXT --notes TEXT` | Store exact bound-step approval, without execution |
| cancel | RUN_ID `--notes TEXT` | Terminal cancellation between invocations |
| resolve | RUN_ID STEP `--decision retry|complete --notes TEXT` | Operator reconciliation; no automatic execution |

A syntactically valid command can return exit code 0 with a workflow status of `blocked`, `waiting_approval`, `paused` or `cancelled`; this means the command was processed, not that the workflow succeeded. Always check `status`. Invalid commands and infrastructure errors return nonzero. `--max-steps` ranges 1–32, default 32; retries do not consume additional step budget. No active process is killed by cancellation.

## Definition JSON schema (version 1)

```json
{
  "schema": 1,
  "name": "inspect-project",
  "description": "Read-only inspection",
  "inputs": ["project"],
  "steps": [
    {"id":"inspect","action":"project.show","args":{"name":{"input":"project"}},"retries":1},
    {"id":"assets","action":"library.discover","args":{"project":{"input":"project"}},"needs":["inspect"]}
  ]
}
```

Names use lowercase letters/digits/underscore/hyphen, maximum 63 characters, excluding reserved names. Input names must be distinct and all supplied at run/plan time. There are at most 20 inputs, 32 steps, a 65,536-byte canonical definition and a 16,384-byte canonical input object. Arguments accept literals or an entire-value reference `{ "input": "key" }`. No interpolation, evaluation, nested expressions, secrets expansion or commands. Unknown keys and actions are rejected. Dependencies must refer to earlier steps. Execution is sequential in declared order. Any skipped dependency skips its dependents. `when` is optional and accepts `{"step":"prior-id","field":"top_level_output_key","equals":true}`; the dependency must appear in `needs`, and equality is type-sensitive. Missing source fields block rather than guess. The compared value must be a string, integer, boolean or null. No dynamic loops or result-to-argument references.

`approval: true` is required on all write operations, and optional on reads. `retries: 0..3` provides immediate retries for ungated read failures only. Gated actions cannot auto-retry. Explicit approval is bound to the run, definition, step, resolved arguments and attempt; changing workspace state is outside that digest. Reviewer identity is not authenticated. Review again if circumstances change.

## Allowlisted actions

Arguments listed with defaults may be omitted. Types are checked before execution. String values supplied explicitly must be nonempty; `description` can be omitted for an empty default. All output is structured data, not instructions.

| Action | Required args | Optional args/defaults | Gate required |
|---|---|---|---|
| project.new | name | template=standard, description omitted | Yes |
| project.show | name | none | No |
| session.start | name, objective | none | Yes |
| session.end | name, summary, next | tests="Not reported", blockers="Not reported", changed_file=[] | Yes |
| session.status | name | none | No |
| knowledge.index | project list or global_scope=true | project=[], global_scope=false | Yes |
| knowledge.status | none | none | No |
| context.keyword | name, task | budget=12000, limit=8, include_global=false, include_project=[], no_session=true | No |
| library.discover | project | none | No |
| library.search | query | limit=10 | No |

For `knowledge.index`, explicitly selected scope replaces prior scope. There is deliberately no `all` option. `context.keyword` uses already indexed data, no embeddings or network. A workflow with cross-project/global context args authorizes these reads only if the operator reviews the definition and inputs; it is not a substitute for OS access restrictions. Full output can contain private excerpts. Large step results above 65,536 canonical bytes are replaced by an omission marker, byte count and hash; conditions referencing omitted fields will block.

There is no arbitrary script, shell, external API, automatic library approval/promotion, or agent invocation action. Workflows cannot start other workflows. Use normal PAIOS commands and an authorized human/AI for unsupported tasks.
