# 19 · Multi-agent learning

[Index](README.md) · P13 · decentralized execution · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Recorded team movement

The default Teams view follows [ADR-022](../docs/decisions/ADR-022-recorded-teams.md). Only verified HLTV matches with current analysis and training grants may supply the [recorded comparison](../docs/experiments/recorded-teams.md). Preserve the fixed split before projection. Never open the test replay for this study. An empty or invalid study must never fall back to generated scenes. Use the separate archive for the original controls.

Compute all same-side observations before checking future target eligibility. Treat opponent count solely as a study filter. Exclude player identifiers and enemy tracks from predictors. Use only training statistics and save coefficients before opening validation. Report support and per-round differences. Label exploratory fits and observer-only assumptions. Playback is restricted to a bounded, anonymous training example. The recorded study grants no control, retention credit or curriculum advancement.

## Implemented · Crosswind

[ADR-021](../docs/decisions/ADR-021-crosswind.md) bounds the first study to a shared rule, independently specified controls and one-factor comparisons. The [actor export](../src/synapse/agents/team/__init__.py) takes an integer tick, masked relative distance and bearing to the objective, one partner and two nearest visible enemy slots, pulse readiness and a delivered bit. Hidden slots are all zero. The actor has no roster ID or critic input. Its role is assigned at reset. The world keeps identities in the scheduler. Each episode creates fresh per-seat controllers. Inactive seats have no command, message delivery or further updates. No respawns. A remembered turn expires after three ticks. Observations out of sequence are rejected. A command from another tick resolves to idle.

[Simulation](../src/synapse/simulation/team/__init__.py) uses Relay movement and visibility, a fixed center goal and 56 decisions at 16 Hz. Each pulse selects the nearest visible target within 0.24 radians, breaking exact distance ties by stable seat ID. Damage is simultaneous. Elimination precedes capture and timeout. A team holds while any surviving member is inside the goal. Individual credit is +1 for an opponent hit, −1 for a friendly hit and +0.1 per occupied tick. Each eligible actor receives 25% of its own credit plus 75% of the team terminal outcome, divided by the pre-step active team size. No explicit resource transfer. A cover actor stops when it sees an opponent. An optional bit requests cover near the goal, at most once per four ticks per sender. Delivery requires both actors alive at the designated tick. The [study](../docs/experiments/crosswind.md) distinguishes attempted sends, loss and delay.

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

[Recorded formation scoring](../docs/decisions/ADR-025-qualification.md) requires both pairs at the same clock with continuous endpoints. Keep private player counts, complete clocks and contributing rounds distinct. Never convert observed trajectories to simulated wins or assign missing endpoints zero error.

The [5v5 study](../docs/experiments/qualification.md#five-versus-five) extends the original physics, simultaneous collision resolution and reward normalization to ten active slots. Expose only the nearest visible teammate and two nearest visible opponents. Record every starting seat as eligible and report objective entry by seat.
