# 28 · Testing strategy

[Index](README.md) · All phases · evidence matrix · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Levels and environments

Keep P0 checks offline and standard-library only. Add deterministic CPU fixtures with the first executable modules. Public CI must succeed without CUDA, third-party game data, recordings, tokens or a game client. Mark private and hardware checks separately with required inputs, cleanup policy and observed result. An unavailable requirement stays open. A skipped GPU check cannot validate GPU behavior.

| Boundary | Positive case | Negative or metamorphic case | Evidence |
| --- | --- | --- | --- |
| Documentation | Resolve all active links, diagrams, IDs and dependencies | Break a referenced path, invent a task or create a cycle | Exit code and offending path or ID |
| Import and parsing | Synthetic adapter and separately authorized round | Corrupt archive, unsupported build, nulls, duplicates, reordered times | Counts, quarantine reasons and field audit |
| Features and map | Known rotation, stationary path, uniform motion and bin totals | Future mutation, hidden actor, invalid segments, angle wrap and reversed axes | Exact keys, masks, round trips and declared tolerance |
| Dataset | Same manifest under chunking and streaming | Overlapping match groups, withheld statistics and corrupt shard | Split proof and digest checks |
| Model | Shapes, known losses, gradient propagation, overfit and baseline parity | NaN, empty batch, masked labels, wrong transform or zero denominator | Analytic examples and seed trace |
| Recovery | Training through publication, pause, restart and resume | Kill at each write boundary, damaged latest, disk full, CUDA exhaustion and worker loss | Next sample, recovered revision and preserved previous digest |
| API and client | Real loopback lifecycle and stream replay | Duplicate command, stale revision, untrusted origin, dropped cursor and client disconnect | One effect, state convergence and no secrets |
| UI | Navigation, forms, controls, plots, text alternatives and keyboard focus | Empty, loading, invalid, unavailable, stale, failed and reconnect states | Automated workflow plus manual accessibility review |
| Environment | Deterministic collisions, reward sum, termination and training step | Exploit loops, occlusion, teammate leakage and replay divergence | Seeded action trace and first mismatch |
| Performance | Warm parser, loader, trainer, inference, simulation and busy UI | Long runs, background load and falling free space | p50/p95, throughput, peak RAM/VRAM and stability |

## Release discipline

Test the entire demo-to-dataset-to-checkpoint path on a permitted local example after the isolated tests pass. Keep a deterministic CPU control and compare device runs against declared tolerances. Use small reviewed fixtures with known expected answers and a deliberately broken control for each integrity gate. Reproduce a defect first. Preserve a regression test after the fix.

Run [documentation checks](../docs/development/checks.md) and stage-specific suites from the plan. Record exact commands, tool versions, inputs, expected values, results, failures and limitations in the ledger or linked evidence. Re-test restore from a clean profile before a release. See [Evaluation metrics](29-evaluation-metrics.md) and [GitHub workflow](31-github-workflow.md).
