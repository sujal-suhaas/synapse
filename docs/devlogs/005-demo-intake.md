# Two imports, one demo

2026-12-30 · Phase 3 · [Walkthrough](../tutorials/demo-intake.md) · [Decision](../decisions/ADR-009-local-intake.md) · [Previous entry](004-command-center.md)

A second import of the same recording should leave a second receipt. Should it also add another match to the research sample? We tested the simplest case first, where every byte matches.

## What we kept separate

A **source** describes a reviewed selection and its permissions. An **import** is a request to check and store selected entries. A **demo** is the content registered after the worker has verified a copy. That distinction lets the operator answer two questions independently. Which requests finished? Which bytes are we allowed to use, and for what purpose?

The browser shows the selection before the service reads file contents. The reviewer keeps the underlying evidence private and enters its opaque reference. With intake permission, a preview checks a bounded header, computes the content digest and estimates space. On confirmation the worker checks the source again. If a matching copy exists, it verifies that copy before recording reuse. A changed source or damaged copy requires review.

## Rehearsal with generated files

We exercised the [browser flow](../../tests/ui/verify_intake.py) on the Windows laptop using the locked development environment and Chromium 158. The session had a disposable catalog, one CPU worker and a local-only browser. The tests constructed the input bytes directly. No game, provider account or tensor runtime was needed.

| Operation | Observed outcome |
| --- | --- |
| Try a file outside the inbox, then a folder with no grant | The picker refused the unmatched file. Preview stayed disabled until review. |
| Preview one DEM and a ZIP with four entries | Three candidates could be selected. One repeated earlier content. An unsafe path and nested archive were excluded. |
| Drop the first accepted response, then repeat the command | One batch appeared. A separate diagnostic held the worker while we cancelled and retried one queued item. |
| Finish the batch | Five results, including two imports, one duplicate and two quarantine receipts. Two unique demos appeared in the registry. |
| Interrupt a registry refresh, then withdraw the grant from another tab | The browser hid details during the failed refresh. After recovery, withdrawal hid the digest and header again. |

We also checked the interface at widths of 320, 390, 683, 1024 and 1366 CSS pixels. The narrowest view initially clipped the evidence reference. A smaller fixed-width font and more room inside the dialog let the entire reference remain visible.

## Private check on one Mirage recording

The [source review](../research/demos-and-rights.md#developer-fixtures-for-intake) covered developer test material for a narrow engineering check. We selected one local Mirage recording. We kept the original, notice, private review and acquisition record separately. We compared the original with its recorded digest before and after each request.

1. The first preview identified Mirage. The registry showed the full checksum, exact byte count, protocol, build, provenance and unresolved fields. It marked the recording unparsed and ineligible for training.
2. The second preview identified the existing copy. A new confirmation produced a duplicate receipt. The original and stored copy still matched. The catalog retained one content row and one source association. No second vault object appeared.
3. We shut down the service, reopened it and paired a fresh session. Both receipts and the verified entry remained. Catalog integrity and foreign key checks passed with no outstanding reservation.

Exact bytes, digests, timings, file locations and evidence references remain private. This was a correctness check on one laptop. It establishes no throughput estimate for a collection.

## What remains unknown

Two different recordings of the same match can have different checksums. Even a verified file still needs an independent match-group decision. The header also says nothing about the reliability of positions, tick timing or observation boundaries. This fixture has intake permission only. A [parser comparison](../../IMPLEMENTATION_PLAN.md#p4--demo-parsing-and-visualization) requires an authorized recording for analysis and a separate decision to start that work.
