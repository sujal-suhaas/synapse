# Can experience improve a policy beyond demonstrations?

**Reviewed 2026-12-28.** The feasible experiment is a controlled comparison in an original small environment. Gains must survive changes to layout, opponent, visibility and team composition.

## Interaction and partial observation

[Gymnasium's environment contract](https://gymnasium.farama.org/api/env/) separates a true ending from an external truncation. Preserve that distinction when computing returns. A controllable fixed-step world makes observations, action consequences and independent truth measurable. [Hausknecht and Stone](https://arxiv.org/abs/1507.06527) study recurrence with partial observations. Their results motivate testing memory against a short frame stack before attributing any benefit to recurrence.

[Schulman et al.](https://arxiv.org/abs/1707.06347) introduce PPO as iterative policy optimization on sampled interaction. [Stable-Baselines3 PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html) and [RecurrentPPO](https://sb3-contrib.readthedocs.io/en/master/modules/ppo_recurrent.html) are implementation candidates. For a recurrent policy track per-environment hidden state and reset at episode starts. Verify the locked release against the documented API. A professional motion dataset cannot serve as fresh PPO rollouts.

Compare random initialization, simulator cloning and cloning followed by PPO with observation and action contracts held constant. Report demonstration cost separately. Check a reward-only exploit against goal success. A fast learning curve may simply indicate an exploitable reward.

## Curriculum, hierarchy and teams

- [Bengio et al.](https://icml.cc/2009/papers/119.pdf) motivate controlling the order of difficulty. The twelve [advancement rules](../../specs/13-curriculum-learning.md) are local design hypotheses. Retest earlier cases and compare a mixed-difficulty control.
- [Hierarchical reinforcement learning](https://arxiv.org/abs/1604.06057) motivates goal-conditioned lower levels. Measure deadline misses and goal feasibility before integrating separate tactical, spatial and mechanical models. A flat policy remains the cost reference.
- [Emergent Complexity via Multi-Agent Competition](https://arxiv.org/abs/1710.03748) and [multi-agent autocurricula](https://arxiv.org/abs/1909.07528) motivate varied opponents. Freeze evaluation panels and inspect cycles, unintended shortcuts, forgotten skills and diversity measures. A scalar rating can hide a matchup-specific failure.
- [Multi-agent actor-critic](https://arxiv.org/abs/1706.02275) and [cooperative PPO](https://arxiv.org/abs/2103.01955) inform the comparison between shared actors and training-only centralized information. [QMIX](https://arxiv.org/abs/1803.11485) is an alternative for compatible discrete cooperative tasks. Start with shared weights, isolated memory and a scripted benchmark.

## Transfer, uncertainty and hardware

[Domain randomization](https://arxiv.org/abs/1703.06907) motivates testing sensitivity to simulation differences. It cannot establish equivalence to another game's timing, dynamics or observations. Vary layout, friction, occlusion and timing one axis at a time. Quantify the gap on held-out conditions. Use authorized offline recorded comparisons where targets really align. No action is sent to a commercial game.

[Deep Reinforcement Learning at the Edge of the Statistical Precipice](https://arxiv.org/abs/2108.13264) motivates transparent uncertainty with few runs. Use paired scenario seeds and multiple training seeds, disclose denominators and performance distributions, report inconclusive comparisons and retain failed runs.

Start with one CPU environment, fixed replay trace and a tiny policy. Sweep bounded worker counts on the actual Windows laptop. Rollout bytes scale with steps, environments, actors and feature width. Compare CPU overhead against GPU transfer. Cap population storage and profile 2v2 before 5v5. None of the cited environments establish throughput or learning success for SYNAPSE.
