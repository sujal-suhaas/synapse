# What does a short trajectory tell us?

**Reviewed 2026-12-28.** Does the recent history of one player improve a 0.5-second forecast over continuing at the last velocity? This is a narrower question than controlling an agent or imitating a team.

## Precedent and limits

[Durst and colleagues, Learning to Move Like Professional Counter-Strike Players](https://arxiv.org/abs/2408.13934) study learned team movement from professional CS:GO traces in retake scenarios. Their experiments motivate trajectory data, movement distributions and human review. The game, task, map constraints, controller, information access and evaluation differ here. Their timings and results do not transfer to this laptop.

[Counter-Strike Deathmatch with Large-Scale Behavioural Cloning](https://arxiv.org/abs/2104.04258) studies learning from pixels in another CS:GO setting. It motivates testing observation quality, class imbalance and a clearly bounded task. It does not establish that a spectator CS2 file recovers a human action stream. Use original simulation for interactive comparisons.

## Candidate models

A stationary point and constant velocity expose how much simple inertia explains. A fitted linear model tests whether short-term correlations add useful information. A feedforward model can learn nonlinearities with time baked into the feature order. A small recurrent encoder shares its transition across time. [Cho et al.](https://arxiv.org/abs/1406.1078) describe the gated recurrent approach in sequence modelling. [PyTorch's GRU reference](https://docs.pytorch.org/docs/2.16/generated/torch.nn.GRU.html) provides the shape and bias conventions used in the proposed count.

[Attention Is All You Need](https://arxiv.org/abs/1706.03762) motivates attention for relationships across sequence positions. A 32-slot horizon does not in itself justify a larger model. Compare an LSTM or small causal Transformer only if a specific failure persists after the baseline, with matched tuning and hardware budgets. Inspect stops and turns separately. A squared-error predictor may put its mean between two plausible paths. Show these cases before proposing distributional outputs.

## Why supervision stops short of control

[Ross, Gordon and Bagnell](https://proceedings.mlr.press/v15/ross11a.html) explain the state-distribution problem when predictions influence subsequent observations. Offline next-step quality says little about reaching goals after repeated mistakes. Keep a different simulator evaluation with actual allowed action labels.

The [offline RL review by Levine et al.](https://arxiv.org/abs/2005.01643) explains the challenges of learning beyond the logged action distribution. [Decision Transformer](https://arxiv.org/abs/2106.01345) offers a sequence-modeling approach where trajectories, actions and returns exist. A proxy displacement lacks a known control and reward for every transition. Defer offline policy improvement on professional traces pending reliable action semantics, action support analysis and honest evaluation.

## Recommendation and cost

Group matches before any windows, fit transformations on training groups alone and make negative controls part of the test suite. The [grouped cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html) and [leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html) support this separation. The [pilot](../experiments/movement-protocol.md) uses one unseen match group as a diagnostic. Even thousands of nearby windows do not create thousands of independent matches.

Run the formula controls on CPU. Profile the proposed small GRU in FP32 before considering mixed precision or a larger context. Measure examples/s, training and validation memory, endpoint errors and cost at equal eligibility. The [budget](laptop-budget.md) is arithmetic only.
