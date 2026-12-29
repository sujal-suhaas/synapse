# 01 · Project vision

[Index](README.md) · Research direction · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Questions in order

1. **Perception and memory.** Which parts of a demonstration could the player have known? Can a short history improve on current velocity, especially during starts, stops and turns?
2. **Decisions.** Can one additional supervised target improve prediction across matches or roles? What changes if the system gets only locally visible evidence?
3. **Interaction.** Can an agent learn from its own errors in a controllable world? Compare scripted policies, demonstrations, reinforcement and combinations on fixed scenarios.
4. **Adaptation.** Do gains survive unseen layouts, frozen opponents, changed roles, teammate substitutions and a restricted observation budget?
5. **Transfer.** Which representations survive a shift from simulation to authorized recordings? Record failures by domain and task.

Treat movement, navigation, mechanics, resource choice, objectives, timing, positioning, tactical rotation, coordination and longer strategy as separate claims. Each needs an isolated baseline and a test that could disprove it.

## Two forms of value

A research result should survive a clean rerun or carry a measured uncertainty bound. An educational result should let someone inspect a real mistake. For example, let a learner pause before a corner, mark the velocity forecast, select a sequence model and reveal where the player actually went. Explain when both miss, alongside the observed motion and uncertainty. Never infer intent from an error or treat an activation as an explanation of thought.

## Growth criteria

Start with verified self-motion. Introduce an extra signal only after its availability, timestamp and inference-time cost are established. Promote complexity only with comparable data, capacity and evaluation. Keep weaker but cheaper methods in the report. Retain a fallback for unsupported devices.

Long-term viability means the data format outlives a parser, the model outlives the UI and a worker can resume after the browser closes. A larger GPU should change a measured batch profile before it changes the architecture.

## Exclusions

No competition bot, automation of a commercial game, protected asset replication, claims of professional skill from trajectory error, reliance on paid services or automatic redistribution. The simulator uses original geometry and mechanics. Player-level comparisons must label uncertainty and sample support. See [Security and privacy](30-security-and-privacy.md) and [Future expansion](34-future-expansion.md).
