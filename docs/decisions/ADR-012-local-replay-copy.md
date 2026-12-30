# ADR-012 · Stage replay bytes before copying

**2026-12-30 · P3-M01-T003 · Accepted for local testing**

The supplied workflow extracted entire archives to disk and moved files by their original names. This would let unrelated files consume space and makes name collisions hard to resolve. The [local command](../tutorials/local-replays.md) preserves the batch loop and temporary workspace while retaining the original packages.

Reuse the restricted ZIP reader. For the optional RAR5 profile, check the installed binary against the reviewed digest. Run its listing and print commands with no shell, configured file lists, password prompt or archive-controlled output path. Bound the printed bytes and compare each checksum. Publish verified bytes under a content-derived name. The local reader runs with user privileges and is limited to trusted packages.

Keep acquisition and catalog admission separate. The service still has no RAR or browser adapter. Revisit after a reader update, unsupported format or failed integrity check. Require signed binary review and repeat the offline trials before changing the digest.
