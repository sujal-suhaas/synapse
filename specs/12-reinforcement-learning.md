# 12 · Reinforcement learning

[Index](README.md) · P10 · original simulator only · [Delivery plan](../IMPLEMENTATION_PLAN.md)

The [Phase 10 comparison](../docs/experiments/relay-policy.md) uses a shared 30-feature observation and a new stateless policy on generated approaches. [ADR-018](../docs/decisions/ADR-018-approach.md) covers compatibility, recovery and exclusions. Use the four-update trial for feasibility only.

## Preconditions and arms

Require seeded replay parity, a tested environment contract, separate training and evaluation scenarios and an audited reward trace. Begin with a small feedforward PPO policy. Compare A, PPO from scratch, B, behavioural cloning alone, and C, cloning followed by PPO. Use common environment versions, held-out episode seeds, opponent strata, observation transforms and evaluation intervals. Match interaction budgets for A and C and disclose C's demonstration and pretraining cost. Report B's distinct data budget.

Before loading weights compare ordered features, units, masks, distributions, normalization, agent identity, memory reset, action meanings and shapes. A forecast head cannot initialize a control policy by shape alone. Prefer simulator demonstrations for B and C. If only a compatible encoder transfers, initialize fresh heads and report this as a separate treatment.

## Starting PPO profile

| Parameter | Trial value |
| --- | --- |
| Learning rate, discount, GAE lambda | 0.0003, 0.99, 0.95 |
| Clip range, entropy coefficient, value coefficient | 0.2, 0.01, 0.5 |
| Steps per environment, minibatch, epochs per update | 1,024, 64, 5 |
| Gradient norm cap | 0.5 |

Require a compatible minibatch divisor, record total transitions and preserve episode-start masks. Separate true termination and time-limit truncation for return estimates. Compare CPU first on small tasks. Test stacked observations before a recurrent option with explicit state reset. Save simulator, rollout and optimizer state at an update boundary or document rollback to the last completed boundary.

## Configurable reward ledger

Experimental weights per event start at victory +100, defeat −100, completed objective +30, elimination +10, assist +5, death −10, damage dealt +0.05/HP, received −0.05/HP and friendly damage −0.2/HP. Compute from actual bounded HP change. Exclude team hits from positive credit. Attribute each event once with an ID. Define draws as zero terminal outcome. Keep weighted and unweighted contributions. Editing enabled components or weights creates a new run.

Test outcome-only and component-removal arms. Probe repeated damage farming, idle or looping policies, ignoring goals, risk avoidance, teammate sacrifice, duplicate events and collision exploits. A higher reward with worse independent performance blocks promotion.

## Acceptance

Record episode reward, duration, objective success, policy/value loss, entropy, approximate KL, explained variance, gradient norm and steps/s. Verify finite updates, return arithmetic on a short known episode, clean seed separation and recovery. Publish per-seed objective, safety and generalization results under [Evaluation metrics](29-evaluation-metrics.md), even for unstable runs.
