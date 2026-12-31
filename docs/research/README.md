# Feasibility and research plan

**Reviewed 2026-12-28.** Can one Windows laptop support a credible study of short-term movement, followed by controlled learning experiments? The sources below support a small, local investigation. They do not establish permission for a corpus, hardware speed, learning gains or transfer to real play.

## Evidence and decisions

[CPU inference](inference.md) examines a lower-cost predictor while holding the input histories fixed.

[Phase 14 compatibility review](transfer.md) covers offline clocks, coordinate systems, perspectives and unsupported interactions.

| Research question and sources | Finding | Local decision and test |
| --- | --- | --- |
| [What is available in an authorized demo?](demos-and-rights.md) | File structure and candidate parsers are documented. Professional data rights and per-build fields remain open. | Require clearance and one real field audit before scaling. |
| [Can a small model learn useful movement?](learning-from-trajectories.md) | Prior CS:GO research supplies precedent for movement modeling and imitation in different settings. | Compare formulas, a linear fit, a feedforward network and a GRU on the same keys. |
| [Which speed is observable?](speed-labels.md) | Check the native difference and continuous support per side. | Mask missing labels and exclude inferred roles. |
| [What can an original simulator test?](simulation-and-transfer.md) | PPO, curricula, partial observations, self-play and team methods have published examples. Their benefit here is experimental. | Build deterministic scenarios and independent tests before large populations. |
| [Can a small visual encoder help?](vision.md) | Compact networks exist. Viewpoint fidelity, alignment and consent limit applicability. | Start with one permitted capture, then compare a frozen encoder with the structured control. |
| [Do the tools plausibly work together?](compatibility.md) | Windows wheels and overlapping declared constraints exist for a candidate stack. | Recheck versions at adoption. Resolve and exercise each lock in its own phase. |
| [Will it fit?](laptop-budget.md) | Geometry of the inputs favors a small recurrent baseline. Raw frames and duplicated windows can dominate storage. | Measure the real device, row costs, temporary peaks and sustained load before growth. |

## Order of investigation

1. **P1** · Capture the actual host, usable sensors and toolchain. Establish a CPU reference, then validate the accelerator separately. Publish a sanitized profile with variation and unavailable readings.
2. **P3–P4** · Verify a permission record before touching source bytes. Check clock rate, scientific meaning of fields and discrepancies on a sampled round. Stop a build that cannot support causal timing.
3. **P5–P7** · Seal whole-match groups, audit every feature and execute the [movement protocol](../experiments/movement-protocol.md). Treat the five-match result as a pilot. Separate a negative learning result from broken instrumentation.
4. **P8–P14** · Open one new hypothesis at a time. Require compatible observations and actions for transfer, independent simulator panels, privacy review for recordings, and actor isolation before team claims.

## Updating the evidence

Retain the date, question, primary sources, relevant details, applicability, resource consequences, limitations and the cheapest discriminating test in each note. Distinguish registry observations from local experiments, and published findings from SYNAPSE results. Recheck mutable sources at adoption or any rights or build change. Record a reversal with a superseding [decision](../decisions/README.md). This review fetched documentation and public package metadata only. No game data or model weights were acquired.
