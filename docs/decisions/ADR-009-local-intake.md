# ADR-009 · Local inbox and fenced import attempts

[Decision index](README.md) · Recorded 2026-12-30 · **Status** Accepted for Phase 3

## Context

[Source permissions](ADR-007-permissions-and-observations.md) are specific to selected inputs. Archive members and browser-supplied paths are untrusted. A crash can leave copied bytes without a corresponding catalog transaction.

## Problem

How can an operator review a batch before copying it, resume individual failures and prove that duplicates never acquire another source's grant?

## Options considered

| Approach | Scope and review | Failure and storage cost |
| --- | --- | --- |
| Accept browser paths | Requires a host path authority and stable identity checks for every caller | The server might read unrelated files. A path alone cannot recover an exact selection. |
| Upload into a server folder | The browser selects the initial bytes | The full input already exists on disk before the catalog can review its expansion. Retrying can require another upload. |
| Enumerate a local inbox | The owner places approved files in a known root. Session handles bind to current identities. | A preview pass costs extra I/O. A changed entry invalidates the selection. |

## Decision

Choose the inbox. Keep only selection fingerprints in the database. Inspect a bounded classic ZIP directory before instantiating the reader. Stream regular members into uniquely generated private objects. Re-read from disk. Serialize admission and commit membership only after verifying bytes and rechecking the source review. Incomplete attempts stay quarantined with a reason. Give the diagnostic and importer one shared worker slot.

## Reasoning

A final catalog reference is the publication boundary. Writing a fresh generated object directly avoids a second file move after verification. A restart can distinguish a completed import, a duplicate and an unfinished stage by its attempt record. Only the parent writes SQLite. The child limits reads and rejects socket and process creation through a Python audit hook. This assumes a trusted host and interpreter.

## Advantages

The picker never receives a path argument, the worker never extracts by member name, and a lost acknowledgment can replay its receipt. Digests identify content independently of rights and match grouping.

## Disadvantages

Preview reads selected files. Another read verifies the copied object. Restarting a failed member costs time and retained staging space. The current implementation requires an explicit inbox and limits concurrent previews. Python audit hooks provide no operating-system sandbox.

## Consequences

Use separate backups for the private vault and evidence. The service keeps network, RAR and other archive adapters disabled. [Local intake](../tutorials/demo-intake.md) gives the bounds. [Inspection tests](../../tests/acquisition/test_inspection.py), [recovery cases](../../tests/acquisition/test_queue.py) and [loopback tests](../../tests/integration/test_intake.py) cover this decision.

The [browser checks](../../tests/ui/verify_intake.py) exercise a lost acknowledgment, item retry and withdrawal. A batch and each registry origin refer to the exact review used at confirmation. The client hides private fields when pages disagree about a review or a refresh fails. The [private acceptance check](../devlogs/005-demo-intake.md) verified reuse, original preservation and restart on one recording.

## Reconsideration criteria

Revisit the inbox when an independently scoped native picker can preserve exact identity across restarts. Consider another reader only with reviewed terms, isolation, equivalent resource bounds and a corpus that justifies its maintenance. Require stronger OS confinement before loading untrusted native parser extensions.

## Startup verification

2027-01-01

A larger vault can exhaust the five-second startup budget before the original model inputs are checked. Extending synchronous startup ties availability to vault size. Retaining unchecked availability would weaken provenance. Instead, defer unfinished checks to the idle owner, with a bounded single pass, the same authorization and digest checks, and no HTTP access to raw bytes. A restricted or damaged copy cannot qualify through a timeout. Transfer waits briefly for verification and offers a manual retry after that.
