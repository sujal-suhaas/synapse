# Local operations API v1

This is the implemented subset of the [long-term catalog](contracts.md). Compare the [generated HTTP and event schemas](v1.json) with `.\.venv\Scripts\python.exe -B scripts/check_protocol.py`. To make a reviewed change, run it with `--write` and inspect `git diff -- docs/api/v1.json`. The exporter builds the route table offline. It starts no server, opens no catalog and contains no session data.

## Connect locally

Use the [development profile](../tutorials/local-setup.md). Start `.\.venv\Scripts\synapse.exe console` in an interactive terminal. Use the exact printed address on IPv4 loopback, normally `http://127.0.0.1:8765`. The port can be selected with `--port`. Press Enter for a new pairing code or enter `q` to stop the service. Do not put codes, cookies or headers in URLs, files, screenshots, shell history or bug reports.

One trusted owner can pair up to eight browser sessions. A code works once, expires after five minutes and permits six attempts. The session expires after one hour or on service restart. Local loopback HTTP assumes a trusted machine, browser and other local software. It does not provide transport encryption or protection from a compromised account. Do not proxy, tunnel or expose the listener.

The service enforces the exact Host, same-origin writes and socket upgrades. It accepts no cross-origin credentials, no forwarded host authority and no browser-specified filesystem locations. It uses an HTTP-only, SameSite Strict cookie scoped to the API path and a session-specific anti-forgery header. See [request forgery controls](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) and [WebSocket controls](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html). No cloud or external server is needed.

## Changes from the proposal

All operations use `/api/v1`. The generated contract is authoritative for fields and bounds. Unimplemented research routes return no data. Status codes and descriptions are sanitized. Writes use JSON objects up to 256 KiB. Missing or extra fields, duplicate keys, nonfinite numbers, incompatible types and query parameters on writes are rejected.

| Operation | Contract |
| --- | --- |
| `POST /pair` | Exchange the trusted launcher's one-time code for a session cookie, CSRF value and expiry. |
| `GET /session`, `POST /sign-out` | Recover the current CSRF value or revoke the session with an empty JSON object and its CSRF header. |
| `GET /snapshot`, `GET /system` | Read the latest 50 priority jobs, state totals, settings, recent events and a consistent cursor. System readiness is sampled separately. |
| `POST /diagnostics` | Supply one preset, `quick`, `standard` or `extended`. Returns HTTP 202 with a receipt. Only the synthetic CPU diagnostic is available. |
| `GET /jobs`, `GET /jobs/{id}` | Page through job state, progress, queue position and current controls. A single job includes its control ETag. Filter the list by `state`. |
| `POST /jobs/{id}/commands` | Accept a single supported `action` from pause, resume, stop and retry. The returned revision acknowledges the request. Wait for confirmation before assuming the transition is finished. |
| `GET /settings`, `PATCH /settings` | Read the ETag and preferences or change only the allowed fields. Sensor alerts never change vendor controls. |
| `GET /logs`, `GET /events` | Read bounded, allowlisted activity or replay durable updates. Filter logs by `job_id`. No process output or raw request bodies are exposed. |

Include `X-Synapse-CSRF` on every authenticated POST and PATCH. Resource mutations also need an `Idempotency-Key` of 16–96 letters, digits, hyphens or underscores. Use a fresh random key per intent. Actions and preference changes require `If-Match` with the exact strong revision ETag from the addressed resource. A repeat with an identical request returns the original receipt even after progress. A different request reusing a key receives 409. A stale revision receives 412 with `current_revision`. Refresh, review and issue a new command deliberately. An accepted retry of a terminal job creates a linked job. See [worker recovery](../tutorials/job-recovery.md).

## Recover a subscription

Start at the snapshot's `event_cursor`. Connect to `/api/v1/events` by WebSocket and send one JSON object containing `after` within five seconds. New events arrive in ordered batches of at most 100 with message type `events`. Only the initial subscription is accepted from the client. The session must remain valid. A mismatched previous cursor requires a catch-up read or new snapshot. Never advance a cursor solely from a mutation receipt.

History replay uses the last 2,048 committed events in the current catalog epoch. Older cursors, future cursors and restored databases require a new snapshot. HTTP 410 and socket close 4410 indicate expiry. Re-pair on HTTP 401 or socket close 4401. A slow feed can close with 1013. Use capped backoff and refresh before enabling conflicting controls. Paginated jobs and logs use 50 items by default and up to 200. Their page cursors expire on a new committed event. The underlying activity history is kept locally.

[Loopback tests](../../tests/api/test_service.py) exercise real sockets, concurrent clients, repeated requests, disconnect, stale revisions, invalid inputs, session expiry, server restart and bounded replay.
