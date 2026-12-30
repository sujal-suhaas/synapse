# 014 · Did four PPO updates help?

2026-12-31 · [Study](../experiments/relay-policy.md) · [Why a new policy](../decisions/ADR-018-approach.md)

A scripted escort supplied 968 examples in the original approach drill. Three cloned policies each captured 20 of 32 held-out objectives. After another 4,096 PPO interactions each, the wins occurred on exactly the same seeds. All three randomly initialized controls missed every capture. This short experiment supports starting with demonstrations on this drill. The marginal benefit of more interaction remains open.

The first run exposed a start-position error. A randomized goal could land inside the exclusion radius. We moved the sentry 0.2 m, checked all possible seeds in the bounded study and repeated all arms on the same corrected generator. The earlier partial attempt remains separate. The learner also passed a next-update recovery test with exact losses and weights.

On the Windows CPU, the study took about 43 seconds. The first progression panels both stalled at 36 of 50. The cover drill illustrates why an independent gate matters. Every trial reached the goal, but exposure matched the direct script. Inspect the two results under **Interaction → Simulation → Policy study**. Training uses generated examples, independently of the private movement study.
