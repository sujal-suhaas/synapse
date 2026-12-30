# ADR-018 · A frozen single-runner comparison

Accepted 2026-12-31 for Phase 10 · [Protocol and results](../experiments/relay-policy.md)

The earlier forecasters consume motion histories and output future displacement or speed. They have no mapping to local accelerations, turn and pulse. A tensor with a convenient shape would still lack the right units, masks, actor identity and reset convention. Use a new trunk and four action heads. Clone from simulator observations on the same drill used by PPO. The script receives a route card that learners never see. The [schema](../../src/synapse/reinforcement/transfer/__init__.py) binds the normalized feature order and action meanings. Reject mismatches before fitting.

Full relay courses are challenging for sparse rewards and a stateless policy. Use a shorter randomized approach with passive and active opponents for the baseline. Test harder skills separately. One CPU thread simplifies deterministic comparisons and recovery at the cost of parallel throughput. Rollout boundaries truncate only the remaining partial episode and retain the last observation for bootstrap. Save the next scenario index, optimizer, network and RNG. A restart begins a new episode. Revisit this choice before supporting longer memory or ongoing worlds.

Score task completion independently. Preserve draws, failed panels, attribution and raw local receipts. Use the frozen C17 candidate and report later panels as diagnostics if a prerequisite fails. A curriculum pass does not promote a model. No automated promotion or self-play in this phase. Reconsider scale only after checking control stability on fresh panels. See [recovery](../../tests/rl/verify_ppo.py) and [gate tests](../../tests/rl/test_progress.py).
