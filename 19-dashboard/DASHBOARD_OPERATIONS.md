# Dashboard operation reference

The following 50 operations are exposed by the local UI. `schema` and `overview` are separate read-only UI projections. Existing CLI argument and service validation remains authoritative. Writes require explicit confirmation in addition to any existing review gates.

| Page | Operation | CLI equivalent | Writes? |
|---|---|---|---|
| Projects | Registered projects | `project list` | No |
| Projects | Inspect project | `project show` | No |
| Projects | Create project | `project new` | Yes |
| Projects | Adopt existing project | `project adopt` | Yes |
| Sessions | Session status / resume | `session status` | No |
| Sessions | Start session | `session start` | Yes |
| Sessions | Save and end session | `session end` | Yes |
| Sessions | Build task context | `context` | No |
| Knowledge | Index status | `knowledge status` | No |
| Knowledge | Search indexed knowledge | `knowledge search` | No |
| Knowledge | Inspect indexed record | `knowledge show` | No |
| Knowledge | Refresh index | `knowledge index` | Yes |
| Knowledge | Semantic cache status | `semantic status` | No |
| Library | Registered asset references | `asset list` | No |
| Library | Register asset reference | `asset register` | Yes |
| Library | Library catalog | `library list` | No |
| Library | Search promoted assets | `library search` | No |
| Library | Discover reusable candidates | `library discover` | No |
| Library | Inspect library version | `library show` | No |
| Library | Propose registered asset | `library propose` | Yes |
| Approvals | Approve library proposal | `library approve` | Yes |
| Approvals | Reject library proposal | `library reject` | Yes |
| Library | Promote approved version | `library promote` | Yes |
| Library | Reuse promoted version | `library reuse` | Yes |
| Library | Verify library integrity | `library verify` | No |
| Workflows | Registered workflows | `workflow list` | No |
| Workflows | Workflow run history | `workflow runs` | No |
| Workflows | Inspect definition | `workflow show` | No |
| Workflows | Preview workflow | `workflow plan` | No |
| Workflows | Start workflow | `workflow run` | Yes |
| Workflows | Inspect run and step approvals | `workflow status` | No |
| Workflows | Resume run | `workflow resume` | Yes |
| Approvals | Approve exact workflow step | `workflow approve` | Yes |
| Workflows | Cancel run | `workflow cancel` | Yes |
| Workflows | Reconcile blocked step | `workflow resolve` | Yes |
| Agents | Registered agents | `agent list` | No |
| Agents | Inspect agent | `agent show` | No |
| Agents | Register agent | `agent register` | Yes |
| Agents | Disable cooperative agent | `agent disable` | Yes |
| Agents | Recorded agent metrics | `agent metrics` | No |
| Tasks | Task queue | `task list` | No |
| Tasks | Inspect task and report | `task show` | No |
| Tasks | Delegate task | `task delegate` | Yes |
| Approvals | Review exact agent report | `task review` | Yes |
| Tasks | Recover task | `task recover` | Yes |
| Tasks | Retry task | `task retry` | Yes |
| Tasks | Cancel task | `task cancel` | Yes |
| Settings | Workspace diagnostics | `doctor` | No |
| Settings | Read configuration | `config` | No |
| Settings | Initialize / repair workspace | `init` | Yes |

## Example command mapping

UI Create project → `python3 paios.py project new my-project --template agentic`. UI Search knowledge → `python3 paios.py knowledge search "collector" --project my-project`. For review, inspect the full result first, then supply the exact SHA-256, reviewer and notes; PAIOS applies its existing review logic.

The UI exposes a curated subset of options, not arbitrary CLI execution. See [user guide](DASHBOARD_USER_GUIDE.md).
