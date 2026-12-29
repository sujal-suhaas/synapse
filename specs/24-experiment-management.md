# 24 · Experiment management

[Index](README.md) · P2 metadata · P6 research records · P7 comparison · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Experiment identity

An experiment is a declared question, hypothesis and comparison rule. A run is one frozen configuration and seed. An attempt is one continuous execution segment of a job. A retry preserves lineage. A changed treatment creates a linked run. Use opaque IDs plus human names, UTC creation times and an append-only event history.

Before starting, persist experiment ID, author-approved description, dataset version and digest, exact split, feature and target versions, model specification, initial weights, loss, optimizer, hyperparameters, seed streams, evaluation script version, selection rule and stop conditions. Include Git commit and dirty flag, dependency lock and resolved versions, platform, device, driver, runtime, effective resources and deterministic settings. An unrecorded dirty tree cannot support a reproducibility claim. Keep sensitive local diffs private.

## During and after execution

Track attempt IDs, trigger, resource leases, effective configuration changes, time spent active versus paused, sample counts, throughput, memory peaks, step, epoch, learning rate, losses, metrics with units and split, checkpoints and anomalies. Enforce unique metric keys across retries. Rewound branches retain separate attempt IDs and one declared canonical trace.

Validate on the declared schedule. Lock the model choice and baseline set before a sealed evaluation. Report uncertainty, excluded rows, independent match counts, limitations, failed runs and conclusions. A repeat inspection that influences tuning retires the test cohort for future confirmatory claims. A report must link back to exact immutable artifacts without exposing private data.

## Comparability

Show aligned curves only where units, denominator, horizon and split agree. Highlight changed preprocessing, data, seed, hardware and wall-time budgets. Display incompatible metrics separately. Prefer paired per-match and per-seed deltas. Duplicate an experiment into a draft with a visible diff. Compute resource projections again.

## Acceptance

Use [the report form](../docs/experiments/TEMPLATE.md). Recreate one run from its manifest in a clean eligible environment. Verify digests, sample IDs, config, baseline and declared tolerance. Test missing or revoked data, partial runs, metric duplication, inaccessible artifacts and redaction. Keep interrupted or irreproducible results visible with reasons. Compare [Model management](25-model-management.md) and [Evaluation metrics](29-evaluation-metrics.md).
