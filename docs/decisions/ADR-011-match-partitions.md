# ADR-011 · Assign reviewed groups before building windows

**2026-12-30 · Accepted for engineering · P5-M01-T001**

Alternate files can represent the same match. Assigning individual recordings by checksum can put the same gameplay in different splits. Assigning rows after windowing can also split overlapping histories. Assigning reviewed match groups first requires a canonical group key but keeps related maps and replays together.

Use [reviewed-groups-v1](../../src/synapse/datasets/splits/manifest.py). Sort free groups by a seeded SHA-256 key with a stable tie break and allocate fixed quotas. Preserve active assignments when extending a cohort. Explicit retirement keeps prior evaluation material outside all active splits. This can block an expansion if reviewed groups exceed the quota.

The [split tests](../../tests/datasets/test_splits.py) check repeatability, conflicts, allocation, retirement and reconstruction. Revisit if the independence unit changes or a prior review missed overlap. Invalidate affected evidence and issue a newly reviewed version before scoring.
