# 23 · Database design

[Index](README.md) · P2 onward · storage contract · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Authority and layout

SQLite is the initial local metadata authority. A single coordinator serializes short transactions and exposes bounded reads. Store data rows, model tensors, images, large traces and immutable manifests in local files. Metadata references opaque artifact IDs and digests. Resolve a logical storage-root ID privately at runtime. No absolute paths in public projections.

Use foreign keys enabled and checked on every connection, explicit unique keys, nonnegative size checks, enumerated states, UTC timestamps and integer revisions. Use integer time offsets for media and simulation. Version JSON configuration bodies and validate them on read and write. Missing means null with a reason. Do not use timestamps as unique event ordering keys.

- Demos have multiple provenance records and belong to a match group after review. Players and matches relate through appearances. A dataset has immutable versions and one split per group per version.
- Experiments freeze data, code and configuration. Runs and attempts record resources, progress, metrics, checkpoints and outcomes. Model versions reference a producing run. Evaluations bind a frozen version to an evaluation manifest.
- Jobs have attempts, ownership, resource reservations, command receipts and ordered events. Metrics have explicit units and retention. Self-play records reference both frozen policies.
- [Relational catalog](../docs/architecture/data-model.md) defines keys, indexes, cardinality and recovery cases. Apply [Security and privacy](30-security-and-privacy.md) to all projections.

## First local implementation

[Schema 3](../src/synapse/storage/schema.py) uses the shared reservation book and one CPU slot. Versions 2 and 3 add source reviews and [import attempts](../src/synapse/storage/intake.py) to the original job schema. The [recovery procedure](../docs/tutorials/job-recovery.md) describes generations, process locks, durable boundaries, backup contents and a separate restore rehearsal. No catalog restore revives an older grant. The research tables remain proposals.

## Commit and migration boundaries

Start with a local rollback journal and bounded writer queue. Enable WAL only with a verified patched SQLite build, local filesystem, measured contention benefit and checkpoint tests. Monitor busy time and queue depth. Keep large reads paged. See [compatibility review](../docs/research/compatibility.md).

Publish a file into a unique finalized location before exposing a ready reference. On restart verify bytes and reconcile unreferenced finalized files, missing files and expired reservations. Quarantine for review. Never delete original data to repair a catalog.

Before migrations quiesce writers, test space and use a consistent backup. Record version, digest and application constraints. Validate integrity, foreign keys and counts, then advance schema version. On failure roll back or restore a verified copy, preserving failed evidence. Refuse newer unknown schemas. Test upgrade from each supported prior schema, interrupted migration, invalid references, duplicate splits, race conditions, disk exhaustion and recovery in a clean location.
