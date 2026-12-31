# Crosswind · two runners per side

2026-12-31 · [Team contract](../../specs/19-multi-agent-learning.md) · [Study driver](../../scripts/bench/teams.py) · `configs/reinforcement/crosswind.json`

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

## Results

Windows 11 x64, CPython 3.12.16, Ryzen 5 7235HS, 24 GiB installed. Single CPU environment with no GPU allocation. Run `5707e47` using the [operator guide](../tutorials/teams.md). All 900 episodes reproduced under reversed actor scheduling, including all reward and physical transition digests. The comparison took 13.1476 seconds including replay and aggregation. Peak sampled process RSS was 28,893,184 bytes, with telemetry sampled about every 350 ms. The complete private folder occupied 251,757 logical bytes. Reserved 8 MB including staging and recovery. Zero of 38,054 timed decisions exceeded 62.5 ms. These timings cover fixed rules on this host.

### Level 9

**The first panel fell one win short.** Shared won 27/50 on the first panel and 30/50 on the second. Zero friendly hits among 286 and 285 impacts respectively. The descriptive 95% Wilson intervals are 40.4–67.0% and 46.2–72.4%. These episodes share starting seeds within pairs. The advancement rule uses counts, with both panels independently requiring 28 wins. Pooling the 57 wins would hide the failure.

The stored [earlier gates](relay-policy.md#curriculum-evidence) still show no earned levels. Their candidate differs from these controllers. No same-policy retention or larger-team resource qualification exists. Level 9 remains diagnostic. **Levels 10 and 11 are blocked**. No 5v5 environment, historical team panel, training run or promotion occurred.

### Effects over 100 trials per lineup

W, D and L count wins, draws and losses. West and east count wins per 50 games. Caps are capture wins. Friendly impacts use successful pulses as denominator. The final column gives the difference in win percentage points from the named comparator and a percentile interval. Resample 50 complete seed pairs with replacement 2,000 times using seed 1301, taking ranks 50 and 1950. Intervals describe seed variation within this drill, without corrections for multiple contrasts.

| Policy | W / D / L | West / east | Caps | Friendly | Signals sent | Comparator | Difference [95%] |
| --- | --- | --- | ---: | --- | ---: | --- | --- |
| Independent | 30 / 40 / 30 | 15 / 15 | 0 | 0/579 | 0 | Shared | −27 [−39, −15] |
| Shared | 57 / 11 / 32 | 28 / 29 | 10 | 0/571 | 0 | Reference | — |
| Roles | 30 / 40 / 30 | 15 / 15 | 0 | 0/579 | 0 | Shared | −27 [−39, −15] |
| Swap | 36 / 23 / 41 | 19 / 17 | 0 | 3/573 | 0 | Roles | +6 [−8, 19] |
| Signal | 30 / 40 / 30 | 15 / 15 | 0 | 0/579 | 11 | Roles | 0 [0, 0] |
| Drop | 30 / 40 / 30 | 15 / 15 | 0 | 0/579 | 11 | Signal | 0 [0, 0] |
| Late | 30 / 40 / 30 | 15 / 15 | 0 | 0/579 | 11 | Signal | 0 [0, 0] |
| Partner | 37 / 21 / 42 | 25 / 12 | 2 | 0/564 | 0 | Roles | +7 [−3, 18] |
| Partner signal | 37 / 21 / 42 | 25 / 12 | 1 | 0/565 | 107 | Partner | 0 [0, 0] |

All emitted pulses found a target. The narrow field, simple aim and permissive impact tolerance make this a poor test of resource scarcity. No supply transfer exists. The primary effect favored the shared approach over assigning a stationary cover actor. Independent scripts and assigned roles produced identical action traces here. The same happened for the 11 attempted signals under immediate-next-tick, delayed and dropped delivery. With the unfamiliar partner, eight of 100 traces changed without improving the win total. The west/east imbalance and zero partner entries argue against generalizing to unfamiliar teams. These are hand-authored controls. No evidence of emergent cooperation or learned communication follows.

### Participation, credit and cost

Seat pairs list upper then lower starter, regardless of side. Entries and eliminations count matches per 100. Credit is mean cumulative mixed reward per seat. Only shared had joint entries, in 16 matches with an average separation of 1.38 ticks. All other joint delays are undefined. The swapped lower starter was eliminated in all 100 trials, a failure mode hidden by aggregate wins.

| Policy | Entries | Eliminations | Credit | Calls | Median / p95 µs | Run s | Δ s vs comparator |
| --- | --- | --- | --- | ---: | --- | ---: | ---: |
| Independent | 1 / 0 | 98 / 70 | 0.2651 / 0.6825 | 4251 | 3.1 / 6.1 | 0.7389 | +0.0067 |
| Shared | 64 / 43 | 58 / 83 | 0.6679 / 0.5340 | 4216 | 3.2 / 6.4 | 0.7322 | — |
| Roles | 1 / 0 | 98 / 70 | 0.2651 / 0.6825 | 4251 | 3.2 / 6.1 | 0.7361 | +0.0039 |
| Swap | 0 / 4 | 64 / 100 | 0.6512 / 0.2491 | 4250 | 3.1 / 6.0 | 0.7123 | −0.0238 |
| Signal | 1 / 0 | 98 / 70 | 0.2651 / 0.6825 | 4251 | 3.1 / 5.9 | 0.6947 | −0.0414 |
| Drop | 1 / 0 | 98 / 70 | 0.2651 / 0.6825 | 4251 | 3.1 / 5.8 | 0.6768 | −0.0179 |
| Late | 1 / 0 | 98 / 70 | 0.2651 / 0.6825 | 4251 | 4.0 / 7.7 | 0.9481 | +0.2534 |
| Partner | 39 / 0 | 83 / 79 | 0.3866 / 0.5537 | 4165 | 3.0 / 5.6 | 0.6374 | −0.0987 |
| Partner signal | 39 / 0 | 84 / 78 | 0.3780 / 0.5637 | 4168 | 3.2 / 5.7 | 0.6617 | +0.0243 |

Decision latency excludes world simulation, observation construction and browser playback. Run time includes those first two costs and the audit digest, excluding the second replay pass. Wall-time deltas are single-run observations and can reflect scheduling noise.
