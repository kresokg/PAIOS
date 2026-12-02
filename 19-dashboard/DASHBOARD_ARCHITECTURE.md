# Dashboard architecture

The v6 runtime adds an interface adapter without replacing services or persistent formats.

```mermaid
flowchart TD
  B[Browser UI: HTML CSS JS] -->|local origin + session token| H[Loopback HTTP server]
  H --> A[Allowlisted typed operation adapter]
  C[CLI] --> D[Shared cli.execute dispatch]
  A --> D
  D --> L[Existing validation and workspace writer lock]
  L --> S[Projects sessions knowledge library workflows agents]
  S --> P[Existing JSON Markdown SQLite filesystem]
```

`paios_core/dashboard.py` owns server startup, fixed static routes, explicit operation descriptors, input validation, loopback and request guards, and calls the existing argparse parser plus `cli.execute`. `paios_core/cli.py` retains its existing `main` output/error behavior and exposes the common service-dispatch boundary. `paios_core/dashboard_static` holds the frontend. The frontend receives the operation schema from the running backend and renders forms, tables, task state groups, review links and record details. Values are rendered with DOM text APIs, not HTML interpolation. No CDN or network fetch outside the loopback origin is used. No new workspace schema or GUI-specific storage is required.

The operator launches the application with an explicit workspace root and optional port. `GET /`, `/app.js` and `/style.css` are the only static routes. `POST /api/operation` accepts a JSON envelope with `operation`, `values` and `confirm`. The per-process token is inserted in the page metadata and sent as a header; API POST requires exact Host and Origin plus token. Operations are bounded by a fixed schema and existing domain validation. `schema` and `overview` are read-only UI projections. Mutations require `confirm: true` and go through the existing cooperative writer lock, while approval digests are validated by the domain services. HTTP status 400 indicates an operation/validation error, 403 a request boundary violation, 404 unsupported route, 413 oversized body. A successful response does not imply a workflow or agent task has completed; inspect its returned state. JSON `result` contains the service result. No API endpoint accepts arbitrary CLI flags, command lines or a workspace path.

This is a local single-user interface, not a public REST API, authentication service, remote task API or sandbox. HTTP requests run in server threads; concurrent writes use the existing cooperative lock and overview reads are separate snapshots rather than one transaction. Mutations are synchronous from the caller's perspective; interrupting the browser does not roll back an operation. Existing workflow/task failure semantics remain unchanged.

No new runtime dependencies. Optional semantic model functionality is still available via CLI only. The separate browser smoke test uses optional Playwright and Chromium solely for development, not as dependencies for users. See [local security](LOCAL_SECURITY_AND_TROUBLESHOOTING.md).
