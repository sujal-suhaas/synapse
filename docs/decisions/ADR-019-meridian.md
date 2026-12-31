# ADR-019 · Separate the duel champion from curriculum advancement

Accepted 2026-12-31 · [Study design](../experiments/meridian.md) · [Arena](../tutorials/arena.md)

Phase 10 has a single moving runner and scripted sentry. Its learned policies have no earned curriculum levels. A league needs a controllable opponent in both seats. Use an original simultaneous drill with the existing sight, movement, pulse and observation primitives. The compact state and six tactics make a tabular CPU baseline inexpensive to reconstruct. The tradeoff is a restricted repertoire and handcrafted low-level targeting. Revisit a neural baseline only after studying the high draw rate under paired controls.

Freeze three generations in order, with bounded draws and four restart points per generation. Scripted controls and seeded random actions cover missing history. Separate the three evaluation scripts from the training sampler. Use whole side-swapped pairs to estimate uncertainty. Compare the candidate with its immediate parent and recheck destination entry. An independent league result never changes curriculum progress, forecast models or other studies.

Use immutable JSON snapshots and a per-study SQLite decision journal. The latest committed event selects the champion. One transaction appends a reason and binds the exact evidence. A rollback adds a compensating event. Overwriting a single weights file would lose old playback and complicate recovery. A private local hash detects inconsistent bytes but does not authenticate a hostile author. The paired API is read-only. Keep deliberate rollback in the local worker CLI. The [tests](../../tests/selfplay/test_records.py) cover concurrent writers, uncommitted changes, protected evidence and explicit rollback.

Revisit the protocol with fresh panels if settings, observation semantics or competition rules change. The [study results](../experiments/meridian.md#measured-results) describe one lineage and one layout.
