# Can simulator demonstrations improve a short PPO run?

Protocol frozen before comparison · 2026-12-31 · [Learning contract](../../specs/12-reinforcement-learning.md)

## Registered comparison

One CPU thread, deterministic FP32, fixed final checkpoint. Compare A (random initialization followed by PPO), B (cloning only) and C (cloning then PPO) at seeds 17, 29 and 43. Report every seed. Use C17 for progression regardless of ranking. Do not tune against the panel. This pilot tests feasibility, without promoting a champion.

The approach drill uses relay physics on open ground, with a 64-decision timeout, a randomized goal, both orientations and a distant or active sentry. For training take consecutive scenario seeds starting at 5000 times the fit seed. Demonstrate once with the escort script and its goal card on seeds 400000–400031. Only the actor observation and action enter cloning. Evaluate greedy actions once on 500000–500031, alternating sides with two passive then two active episodes in each block. Active cooldown falls from 20 to 16 decisions. Primary score is captures out of 32. Record loss of health, deaths, length and successful travel relative to straight-line entry. Show paired differences across fit seeds and Wilson intervals for descriptive episode proportions. Reused scenario seeds limit independence.

Use 30 normalized inputs and a 32-unit tanh layer. Three categorical movement/turn heads and one binary pulse head share the trunk with a scalar value. No memory, external data, forecast weights, scheduler, early stopping, scaler or accelerator. Adam cloning uses 20 shuffled epochs of at most 64 rows at 0.003. Reset optimizer before PPO. Use the [trial parameters](../../specs/12-reinforcement-learning.md#starting-ppo-profile) for four updates of 1,024 decisions each. Normalize advantages per update. Shorten the final episode to the rollout boundary, bootstrap its last observation on truncation and clear the advantage trace at every boundary. True endings have zero bootstrap. Save completed updates, including Torch RNG, next scenario cursor and optimizer, and restore before continuing. Discard partial updates.

## Reward audit

The frozen weights in `configs/reinforcement/relay.json` use hundredths of a point. PPO divides points by 100. Track each event ID and component, raw units and signed cost. A capture earns both victory and objective once. A fatal hit earns bounded damage and elimination or death. Timeout, wasted pulses, entering or leaving the zone and collisions yield no credit. Assists and friendly hits cannot occur in this solo task. Keep team damage penalties isolated and reject positive weights on harm. Compare full A17 with outcome alone and with both health terms removed. Damage credit could still reward neglecting the goal. Reward alone never advances a candidate.

## Progression commitment

For C17 only, run levels 1–8 in order on 50 mirrored-balanced cases per panel, two panels per level, starting at 600000 + 1000 times level and again 100 seeds later. Use the [published rules](../../specs/13-curriculum-learning.md), requiring at least 70% successful trials on level 4. Recheck prior levels before advancing. A failed gate blocks later promotions. Additional diagnostic scores cannot erase a failed prerequisite. Any changes require a new experiment.
