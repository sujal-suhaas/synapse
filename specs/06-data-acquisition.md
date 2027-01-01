# 06 · Data acquisition

[Index](README.md) · P3 · authorized local import · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Source policy

Start with the [review checklist and field dictionary](../docs/tutorials/source-review.md). The catalog binds the exact selection and purpose-specific decisions. A new grant cannot silently repair an older frozen permission. [ADR-007](../docs/decisions/ADR-007-permissions-and-observations.md) records the recovery rule.

Mirage professional demos are the preferred research target. HLTV is a potential source **only after clearance**. Its [terms, §§3.3–3.7](https://www.hltv.org/terms) reserve mining rights and restrict automated access. A local file or download button alone establishes no grant. Track provider, basis, scope, permitted operations, expiry, evidence reference, reviewer and review date separately for analysis, training and disclosure. Unknown permissions default to blocked. Recheck permission on every derivative job. See [source review](../docs/research/demos-and-rights.md).

Separate professional, personal and simulated namespaces. The [Phase 3 registry](../docs/devlogs/005-demo-intake.md) searches header fields, digests and origins, filters by category or integrity and sorts by date, size or map. Role, player and team filters need later authorized parsing. Treat names as optional local aliases. Never infer roles from fame or assume every demo contains the same roster. Keep source links stripped of tokens and private evidence outside Git.

[Private direct downloads](../docs/tutorials/download-hltv.md) are a separate opt-in CLI. The operator verifies the written scope. Each file request requires a permitted route, checked again on redirect. Packages stay outside the inbox until reviewed. The results page and standard download path are excluded by current provider rules.

## Admission protocol

The [implemented profile](../docs/tutorials/demo-intake.md) covers inbox selections, ordinary files and classic ZIP archives. See [ADR-009](../docs/decisions/ADR-009-local-intake.md) for the trust boundary and [the queue tests](../tests/acquisition/test_queue.py) for recovery. In P3 every candidate requires group review. No match identity is inferred from a filename or header.

1. Accept one or multiple local files, a user-selected folder through a scoped handle, or ZIP. Scan a bounded depth without following links. Show candidates and total projected bytes before copying. RAR stays outside the console. The [local preparation command](../docs/tutorials/local-replays.md) can stage trusted RAR5 inputs with a pinned child reader under [ADR-012](../docs/decisions/ADR-012-local-replay-copy.md). Decline unsupported, nested, encrypted or multi-volume containers explicitly.
2. Reserve final and staging space. Limit expanded size, per-member size, member count and time. Inspect file contents, reject path traversal, absolute paths, links, alternate streams and conflicting names. Extract selected regular demo bytes into fresh generated names. Never invoke a shell from a filename.
3. Stream bytes to local staging while computing SHA-256. Check length, Source 2 header and parser-readable metadata, then verify the final digest. Quarantine damaged files with a reason. Preserve user originals.
4. Deduplicate by content, retain separate source records, then flag alternative recordings of the same match for group review. Register only verified content. Distinguish intake, parser and training eligibility status. Retry a failed item independently after revalidating its source. Persist per-file progress and restart an incomplete member if verified partial resume is impossible.
5. A later direct-link adapter requires explicitly permitted hosts and use, HTTPS, bounded redirects with full revalidation, destination controls, rate limits, retries and cancellation. Disable it by default. No CAPTCHA bypass or provider scraping.

## Record and scale

Store demo ID, sanitized source, checksum, bytes, import UTC, status, processing version, quality, match ID/date, tournament, teams, roster, map, build, rounds and split membership through the dataset version. Unknowns stay null with reasons. Model rights withdrawal as an eligibility change that invalidates future use of affected derivatives pending review.

Stage growth at 1, 5, 25, 100, 250, 500 and 1,000+ independent demos, conditional on rights, diversity, quality, measured time and [Storage management](27-storage-management.md). Test duplicate races, invalid headers, canceled scans, untrusted archives, revoked grants, stale partial files and low space. No double counting or silent deletion.

## Long Mirage recordings

The maximum individual DEM size is 1.5 GiB for direct intake, downloads and archive members. Preserve the 2 GiB container, 4 GiB expanded package, 128 member and 100× expansion limits. Exact RAR selection requires a verified package digest and one matching entry after full directory checks. Verify decoded size, CRC, header and content digest before publishing. See [ADR-026](../docs/decisions/ADR-026-independent.md).

On restart, keep the initial verification window bounded. Queue one idle verification attempt per remaining copy, under the worker lock and with fresh intake authorization. Respect resource holds and shutdown. Publish only after validating content and the current catalog reference. Denied or incomplete items must remain unavailable.
