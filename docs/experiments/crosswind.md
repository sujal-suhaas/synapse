# Crosswind · two runners per side

2026-12-31 · [Team contract](../../specs/19-multi-agent-learning.md) · [Experiment settings](../../configs/reinforcement/crosswind.json)

## Frozen design

Does assigning one teammate to cover improve team wins on the same starting positions? Use fixed local controllers so every policy can be exported without a critic, training dependency or checkpoint. No adaptation or model fitting. The primary contrast is roles minus shared. The preselected level 9 candidate is shared regardless of later results.

Use 25 layouts of starting offsets from each of 913000–913024 and 913100–913124. Play every seed from both sides against independent press and guard scripts. Draws count as trials. Compare nine treatments in order. Report win differences in percentage points and uncertainty by resampling side pairs, plus the full counts. Count objective participation once per eligible starting seat when alive inside the goal at the end of a step. Delay is the absolute difference between first entries when both participate. Missing participation yields an undefined delay.

| Treatment | Change |
| --- | --- |
| Independent | Separate press and guard scripts, also the opponents. |
| Shared | One approach rule for both seats, with friendly fire restraint. |
| Roles | Shared rule plus a cover assignment for the second seat. |
| Swap | Exchange the two assignments. |
| Signal | Roles plus a one-bit request for the other actor to cover. |
| Drop | Same sender, all messages discarded. Must reproduce the silent decisions. |
| Late | Same bit arrives after four ticks instead of one. |
| Partner | Replace the cover actor with an unfamiliar wide runner. |
| Partner signal | Allow the same message treatment with the wide partner. Both actors can send and receive. |

Check latency per candidate decision and total CPU trial cost separately. Reconstruct each trial with reversed actor order. Reject a changed trace. Both 50-episode panels require at least 55% wins and at most 5% friendly hits among the candidate team's successful pulses. Count simultaneous impacts separately, including overkill. A zero denominator fails. Check retained levels 1–8 and the 62.5 ms per-decision budget. These trials are diagnostic only. A failed prerequisite precludes any five-player environment, historical team panel or promotion. No crossover from the duel champion.
