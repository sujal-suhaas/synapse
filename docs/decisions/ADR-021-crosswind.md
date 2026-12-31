# ADR-021 · Isolate team decisions and require two passing panels

Accepted 2026-12-31 · [Study](../experiments/crosswind.md) · [Walkthrough](../tutorials/teams.md)

Reusing the single runner and sentry interface would expose one opponent and omit teammate interactions. A separate four-seat state reuses Relay movement, line of sight and pulse cooldowns. Prepare every decision from a frozen snapshot. Apply proposed movement, reject both translations on swept pair contact, repeat until stable and resolve damage simultaneously. This costs additional pair checks and can stop a group in a bottleneck. It avoids giving the first scheduled actor priority.

Use fixed policies for the first comparison. A learned controller would introduce fitting variance and require a new training budget. The standalone actor module accepts only a local view and dated bit. It has no simulator, critic, filesystem or tensor dependency. [Isolation tests](../../tests/team/test_team.py) execute the export alone, mutate hidden inputs and change actor order. Aggregates measure authored behavior. Revisit fitting under separately authorized training with multiple initialization seeds.

A pooled threshold would admit a team that failed one prespecified panel. Keep the two-panel rule and report each numerator. Single-agent retention belongs to the evaluated candidate. A different actor cannot inherit it. No larger simulation, historical team evaluation or promotion in this profile. Reconsider after replayable retention, independent passing 2v2 panels and an explicit capacity review.
