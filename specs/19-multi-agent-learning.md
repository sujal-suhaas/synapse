# 19 · Multi-agent learning

[Index](README.md) · P13 · decentralized execution · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Minimal team experiment

Graduate from single-agent objectives to two cooperating agents against frozen scripts. Start with one shared policy, explicit agent/role embeddings only if an ablation warrants them, and independent hidden state keyed by episode, team and agent. Compare independent actors, shared parameters and role-conditioned policies before attempting five versus five.

At each step create one masked observation per agent from the same pre-action world. Apply actions simultaneously. Expose individual termination and team episode termination separately. Dead or disconnected actors have no decision updates. Use an active mask for recurrent resets, padding and loss. Test permutation of actor ordering and prevent positional slot from silently encoding hidden roster information.

## Credit and communication

Keep individual reward events attributable to an actor. Compute team outcomes once. Document the team/individual mixture and normalize by eligible actors so changing roster size does not multiply the team score unintentionally. Record friendly damage, resource sharing, duplicate roles and objective contribution. Inspect incentives for teammate sacrifice and inactivity.

Default to no explicit messages. An experimental communication channel has a fixed alphabet, bandwidth, send time, latency and delivery mask. Compare silence, dropped/delayed messages and role swaps. A team benefit must survive unfamiliar partners and fixed observation constraints. No real game communication or external interaction.

## Centralized training experiment

A privileged critic may use simulator state during training only after a decentralized baseline. Keep its features, tensors and code path separate. Export actors alone. Freeze an actor's local history and mutate hidden entities, critic inputs and another actor's memory. Logits must be unchanged. Fail the build on an export requiring world state.

## Evaluation

Pair seeds and sides against scripted, historical and held-out opponents. Report team objective completion, balanced win/draw rate, role coverage, coordination delay, per-agent outcomes, resource misuse, variance, inference latency and resident memory. Measure a single environment before increasing parallelism. Require [Curriculum learning](13-curriculum-learning.md) gates, replay parity and actor isolation at 2v2 before 5v5. Fall back to the last validated smaller setup under memory pressure.
