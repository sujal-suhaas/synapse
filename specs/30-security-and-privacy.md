# 30 · Security and privacy

[Index](README.md) · Mandatory trust boundaries · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Permitted operation

Analyze authorized offline files, controlled private research inputs and original simulations only. No live automation, anti-cheat evasion, process manipulation, memory access, packet intervention, account actions, protected asset copying or game client control. Respect [Steam's agreement](https://store.steampowered.com/subscriber_agreement/) and each source's terms. Offline status alone does not grant permission. Resolve unknown rights before processing. Separate training, personal use and redistribution decisions. See [Data acquisition](06-data-acquisition.md).

## Threats and controls

| Boundary | Failure to prevent | Control and negative test |
| --- | --- | --- |
| Browser to host | A foreign site issues local commands or subscribes to private events | Bind loopback, validate Host and exact Origin, require an authenticated session, CSRF protection and WebSocket authorization. Test unrelated origins and expired sessions. |
| File chooser to storage | A crafted path escapes a permitted root or follows a reparse point | Use opaque root handles, resolved containment and generated targets. Reject device names, alternate streams, links and traversal. Recheck on use. |
| External bytes | Unbounded archives, malicious model loads or excessive allocations | Limit bytes, records, time and memory. Parse in a restricted worker. Load trusted constrained formats. Reject unknown digests and unsafe objects. |
| Worker to coordinator | Stale process publishes or consumes resources | Per-job ownership token and generation, schema validation, bounded queues, resource reservations and liveness checks. |
| Capture | Unintended window, other participants or secrets recorded | Explicit consent, scoped source, indicator, no global hooks, stop on uncertainty, test focus changes with synthetic windows. |
| Exports and diagnostics | Names, paths, chat, credentials or licensed content leak | Allowlist fields, strip query strings, screen free text, minimize samples and require a preview. Never export private rows by default. |

## Data lifecycle

Keep credentials in a local protected store. Use random internal participant keys and a separate restricted mapping. Pseudonymization is reversible by an authorized holder. Store purpose, retention and withdrawal per source. Trace grant changes through manifests, caches, runs and models. Block future use while a review determines retention or removal. Do not erase evidence or originals automatically.

Record minimal structured audit events with actor class, action, object ID, UTC time and outcome. No secrets, raw request bodies, keystrokes or full machine paths. No analytics or external traffic by default. Test offline operation and redaction with synthetic canaries. See [disclosure guidance](../SECURITY.md), [OWASP file guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) and [WebSocket guidance](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html).
