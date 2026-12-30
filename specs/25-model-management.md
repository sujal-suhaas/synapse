# 25 · Model management

[Index](README.md) · P6–P7 · lifecycle and recovery · [Delivery plan](../IMPLEMENTATION_PLAN.md)

The [Phase 6 journal](../src/synapse/storage/checkpoints/__init__.py) retains every snapshot. [Operator instructions](../docs/tutorials/forecasting.md) cover pause, resume, rollback and limits. Promotion, pruning and a run control interface remain future work.

## Immutable artifacts

Separate a model family, version, training checkpoint, deployable inference export and promotion pointer. A version specifies architecture, parameter count, schema, input order, normalizer, output meaning, training manifest, metrics, environment compatibility, source run, byte size, digest and creation time. Resolve champion, best-validation and latest independently. A test score never selects the best epoch.

Write complete checkpoints at configured update or epoch intervals, on manual request and before entering PAUSED. Save model, optimizer, scheduler or explicit absence, scaler, epoch, completed optimizer step, next batch cursor, RNG states for Python, array library and CPU/GPU devices, sampler permutation/seed, split and dataset digests, transform values, architecture version, config and dependency/runtime fingerprints. Persist early-stopping state, including best validation score, best epoch and artifact ID, non-improving validation count and next validation boundary. For RL include state required at an update boundary. Prefer completed optimizer boundaries. Never resume half an accumulation cycle without its state.

## Publication and restart

1. Reserve space. Stage under a new ID on the target volume. Close and flush contents, compute size and digest and reread structure. Keep the last verified version intact.
2. Finalize at a unique location. Commit the metadata, pointer changes and event atomically in SQLite. A crash between the two yields an unreferenced artifact for reconciliation.
3. Verify trust, ownership, rights, file digest, schema, keys, dimensions, code, optimizer, config and dataset before loading. Use bounded, restricted tensor/state loading from trusted local runs only. Reject untrusted serialized objects. A checksum alone cannot establish trust.
4. Restore RNG and the next unconsumed sample after constructing dependencies. Prefetched items are not completed work. Log rolled-back samples. On mismatch offer a compatible prior checkpoint or a separately labelled fork. No silent restart or overwrite.

## Retention and tests

Pin latest recoverable, validation best, promoted, referenced and manually protected versions. Preview unreferenced periodic candidates with size, impact and consent. Archive, verify and restore without changing IDs. Deletion needs explicit confirmation. Full capacity pauses admission.

Compare interrupted and uninterrupted synthetic CPU runs for sample order, state and outputs under deterministic settings. Restart after four non-improving epochs. With patience five, a fifth non-improvement must stop training at the same boundary as an uninterrupted control. Pause, close the application, restart the machine where feasible, reopen and resume. Repeat on the GPU with declared tolerance and report nondeterminism. Inject partial writes, locked files, corrupted bytes, incompatible transforms, unavailable devices and loss of the newest file. Verify rollback preserves older artifacts. See [Hardware optimization](26-hardware-optimization.md).
