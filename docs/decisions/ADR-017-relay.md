# ADR-017 · One physics stream for the relay lab

**Accepted · 2026-12-31 · Phase 9**

Keep a small, original metre-scale environment in Python with no dependencies beyond the standard library. The same transition function serves headless experiments, the paired preview and a separately checked Gymnasium adapter. A second physics implementation in the browser would make discrepancies between what the user sees and what a policy experiences harder to diagnose.

- Two fixed substeps integrate each decision. Continuous disc sweeps handle thin obstacles and high velocities. Discrete overlap corrections can miss a thin wall entirely. The first contact removes inward velocity while preserving tangential motion.
- Expose a fixed-length observation with explicit masks and keep simulator state, events and rendering outside policy inputs. Scripted runners have course waypoints for repeatable regression tests. They cannot establish how a learned policy will navigate from observations alone.
- Precompute one short episode on a bounded, nonblocking preview slot. Discard frames for headless playback. Recreate frames from actions for a view change and compare digests from reset. A browser clock can seek or pause but has no authority over the simulator clock. A continuous socket stream would add timing and backpressure to a fixed 288-step exercise.
- Hash the full materialized scenario and controller, then each action, resulting state, observation and events. Keep the spectator-only positions out of the downloadable recording. Replays require compatible code and platform. Files are user-held. No persistent episode database or global model selection is involved.
- Choose independent CPU workers using [the measured sweep](../benchmarks/relay.md). Interactive previews stay single-episode. Revisit the budget for learned inference, training or additional mobile actors.

See the [operator procedure](../tutorials/simulation.md) and [environment specification](../../specs/17-simulation-engine.md).
