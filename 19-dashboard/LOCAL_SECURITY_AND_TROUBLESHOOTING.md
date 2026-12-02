# Local security and troubleshooting

## Boundaries

- Bind address is hard-coded to `127.0.0.1` and Host must match the printed address exactly. Do not use SSH tunnels, reverse proxies, LAN exposure or public port forwarding. There is no TLS or user authentication.
- All API access requires the per-server random token and exact Origin. Cross-site requests and CORS preflights are refused. Static assets have a strict CSP, no framing and no caching. The token is not stored in a workspace file or URL. These protections reduce browser-based cross-origin risks but do not protect from malicious local programs, same-user processes, browser extensions or compromised browsers.
- No arbitrary command execution, filesystem browsing, external worker lease tokens or external AI provider calls are exposed by the dashboard. Use the same user account and trusted browser. Data may be sensitive, including local knowledge index copies, workflow results, reports and context. Do not share screenshots or exports without reviewing them.
- The confirmation checkbox is an operator workflow control, not authentication. Approval fingerprints are independently verified by the existing services; identities remain self-reported. Do not approve on behalf of another person.
- Local storage is not encrypted by PAIOS. Back up canonical workspace files and catalogs. Do not delete `.paios` to resolve a browser issue.

## Troubleshooting

| Problem | Action |
|---|---|
| Port already in use | Restart with `dashboard --port 8766` (or another free port). |
| Browser doesn't open | Use `--no-browser` and open the exact printed URL manually. |
| 403 or access error | Use the exact `127.0.0.1:PORT` address, not `localhost`; reload after restarting. Check local policies, not security bypasses. |
| Workspace not initialized | Use the Settings initialization form or CLI `init` after confirming the path. |
| API error | Read the displayed error and inspect CLI diagnostics. Do not blindly retry mutations. |
| UI stale | Click Refresh, or switch operations. Forms reset on refresh. No automatic polling. |
| Search empty | Explicitly index the intended scope. Check current file content and exclusions. |
| Approval refused | Inspect the current record and its exact fingerprint. Stale or wrong digests must not be approved. |
| Agent task stalled | Inspect lease state. An expired lease is not proof the external worker stopped. Reconcile before retry. |
| Browser policy blocks local page | Use the CLI or ask your administrator about allowed local development access. Do not bypass managed policies. |

## Backup and recovery

Stop writers, back up the entire workspace including hidden `.paios` data, and keep the previous distribution separately. v6 adds no new persisted schema. Rollback uses the previous executable against the same schema; avoid running versions concurrently. Derived SQLite indexes may be rebuilt using existing explicit commands. Do not delete canonical catalogs. The server stops with Ctrl+C; a browser closing does not stop the server or cancel an in-flight operation. There is no live cancellation or automatic rollback.
