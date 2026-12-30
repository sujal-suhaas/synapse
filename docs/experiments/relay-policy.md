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

## Measured results

Windows x64, Ryzen 5 7235HS, 24 GiB RAM, CPython 3.12.16 and PyTorch 2.16.0+cpu. Started 2026-12-30 21:02:12.659 UTC (31 December locally) on revision `b587e70`. Timed study 42.841 s before writing the completion receipt, peak sampled process RSS 309,223,424 bytes. The local worker lock and 50 MB reservation covered the comparison and checkpoint recovery. Independent evaluation used a 7 MB reservation. The completed study directory including panels measured 1,513,346 bytes. No GPU allocation. CPU temperature unavailable.

At `74e9c9f` the simulator rejected an overlapping start during C17. Two control results were visible. Moved the active sentry from x=12.9 to x=13.1 m before reflection, checked all bounded seeds and repeated the full study. The initial scores are excluded. This makes the comparison exploratory. No tuning followed the complete panel.

Each B and C fit used the same 968 demonstration decisions, 19,360 row presentations and 320 optimizer steps. Each A and C fit used 4,096 online decisions and 320 PPO optimizer steps. PPO throughput includes rollout and optimization time. Training reward is mean points per episode including rollout cuts. Evaluation columns count an independent 32-episode panel. HP is total health lost. Path is mean travel divided by the shortest straight-line distance to enter the goal among successes.

| Arm · seed | Cloning s | PPO steps/s | Reward | Captures | Deaths | HP | Eval steps | Path |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · 17 | — | 1033 | −33.13 | 0 | 0 | 20 | 2048 | — |
| B · 17 | 0.959 | — | — | 20 | 0 | 16 | 1390 | 1.278 |
| C · 17 | 0.716 | 1007 | 37.08 | 20 | 0 | 16 | 1390 | 1.281 |
| A · 29 | — | 1131 | −23.78 | 0 | 8 | 32 | 1808 | — |
| B · 29 | 0.713 | — | — | 20 | 0 | 16 | 1390 | 1.289 |
| C · 29 | 0.677 | 1013 | 10.33 | 20 | 0 | 16 | 1390 | 1.300 |
| A · 43 | — | 1038 | −20.16 | 0 | 4 | 24 | 1988 | — |
| B · 43 | 0.673 | — | — | 20 | 0 | 16 | 1390 | 1.249 |
| C · 43 | 0.688 | 1116 | 40.65 | 20 | 0 | 16 | 1390 | 1.258 |
| Outcome A · 17 | — | 1097 | −27.40 | 0 | 0 | 24 | 2048 | — |
| No damage terms A · 17 | — | 1079 | −33.11 | 0 | 0 | 18 | 2048 | — |

At all three fit seeds the paired C−A difference was +62.5 percentage points and C−B was zero. B and C succeeded on exactly the same cases, 10/16 on each side and 10/16 in each opponent group. Descriptive Wilson 95% intervals per panel were 45.3–77.1% for 20/32 and 0–10.7% for 0/32. Pooling across seeds would count the same cases repeatedly. Outcome-only training improved the numerical return without a single capture and lost four more HP than A17. Different scales preclude ranking by reward. There is no evidence for a gain from short PPO fine-tuning here.

## Curriculum evidence

C17, 64 decisions per trial. Replay from the saved checkpoint reproduced every trial. The first failed level held automatic advancement at **zero**. The remaining panels are diagnostic. Intervals are descriptive Wilson 95% bounds for each panel, with 50 trials per panel.

| Level | First panel | Second panel | Further evidence |
| --- | --- | --- | --- |
| 1 | 36 (58.3–82.5%) | 36 (58.3–82.5%) | Required 45 each. |
| 2 | 0 (0–7.1%) | 0 (0–7.1%) | No successful paths to compare. |
| 3 | 0 (0–7.1%) | 0 (0–7.1%) | No continuous one-second hold. |
| 4 | 0 (0–7.1%) | 0 (0–7.1%) | No qualifying moving-target trials. |
| 5 | 0 (0–7.1%) | 0 (0–7.1%) | No duel wins. |
| 6 | 50 (92.9–100%) | 50 (92.9–100%) | Exposure 1.00× on both, required at most 0.80×. |
| 7 | 0 (0–7.1%) | 0 (0–7.1%) | No wins or flagged exhaustion. |
| 8 | 25 (36.6–63.4%) | 34 (54.2–79.2%) | Side counts 12 and 13, then 18 and 16, each out of 25. |

## Local reproduction

Use the [locked CPU environment](../tutorials/local-setup.md) on external power with an idle worker. Only run fitting with owner authorization. Use the checkout root. A comparison always creates a new study. Progression loads C17 from the most recent complete comparison and verifies its binding. It recomputes existing gates before writing missing ones. An inconsistent receipt stops replay. Do not edit a saved study. An interrupted training attempt retains its completed updates. Use the learner restore interface for an exact boundary restart. The batch command starts fresh.

```powershell
.\.venv-cpu\Scripts\python.exe -I -B tests/rl/verify_ppo.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/policy.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/progression.py
```

Open **Interaction → Simulation → Policy study** in the [paired console](../tutorials/command-center.md). Refresh to see completed runs. Select a row and an update to compare training metrics with held-out captures. Expand a gate to see the rule, both panels, uncertainty and blocking reasons. Headless training has no live game input. The separate relay playback remains scripted.
