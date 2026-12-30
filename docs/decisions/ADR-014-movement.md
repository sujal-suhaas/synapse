# ADR-014 · Compare displacement estimates on a fixed cohort

**Accepted · 2026-12-30 · Phase 6**

[Phase 5](ADR-013-private-pilot.md) separated causal histories and labels. Require a new training grant for every origin. Bind the experiment to dataset, transform, reviewed scripts and configuration. Check current reviews at reads, publication, monitoring and resume.

- Fit full-history least squares in blocks. QR reduces each block before the small SVD. Forming normal equations would square conditioning and obscure the deficient rank. Use one shared key order for every method.
- Keep each unique frame resident once and gather only the current batch. A fully expanded history array would repeat most frames 32 times. Use the [preregistered limits](../experiments/phase-6.md) for every seed. Log validation cost and sampled resources separately from numerical accuracy.
- Store immutable local bytes and a separate SQLite index. A transaction commits each artifact, pointer and event only after a digest reread. A process exit can leave unreferenced files. Keep them for review. A damaged latest checkpoint blocks automatic loading. Full checkpoints use restricted loading only after verifying the run and checksum.
- Predict all past-valid anchors before opening the raw labels. Freeze all predictors and select by validation. Join once in the scoring stage. An interrupted join can leave the test cohort consumed. Revisit the recovery design before scaling to multi-match tests.

The first private application uses operator commands. Phase 7 remains separate. A paired read-only result view never starts or changes a run.
