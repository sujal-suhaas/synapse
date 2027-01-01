# ADR-025 · Separate recorded formation error from team qualification

Accepted 2027-01-01 for local evaluation · [Protocol and limitations](../experiments/qualification.md)

Recorded Mirage trajectories let us check how a pair's relative displacement changes over a half second. A recorded player cannot respond to a different controller. The [recorded pilot](ADR-022-recorded-teams.md) also counted player windows, which need not include the future endpoints of every member of a 2v2.

Keep the [matched sampling clocks](ADR-023-transfer.md) and restrict the new formation statistic to clocks with four valid labels. Keep the original individual metric alongside it. This costs support and favors surviving groups. A missing endpoint stays missing. Replacing a dead actor with a stationary one would change the quantity being estimated.

Use the existing offline simulator to assess intervention outcomes. Freeze one scripted candidate, its public mission adapters, opponent scripts and schedules before scoring. Reusing a different candidate's retention history or pooling two panels would change the advancement rule. A script gives reproducible controls and cannot establish learned policy transfer. Keep these results separate from model evidence and any application promotion.

Reconsider the formation statistic with better support across independent recordings. Revisit the controller only with a new version and a declared protocol after inspecting a failed trial. Preserve old reports. Larger experiments must first meet the [curriculum](../../specs/13-curriculum-learning.md).

## Follow-up after screening

Freeze lane corrections only for 5v5. Assign a role relative to initial facing and integrate local turns, with no roster ID or world state reaching the script. Test the original rule, straight approach, lane tracking and staggered arrivals. A near-threshold failure on 25 side pairs motivated one larger replication on 100 new pairs per panel. Retain the failures. The replication uses the same percentage thresholds and the same distance-based candidate. Testing several versions creates selection risk. Reserve level 12 for genuinely new layouts and report the result even on failure. The earlier scripted versions support a historical control comparison only. The duel league remains independent.

## 2027-01-01 · Level 12 follow-up

The first transfer failure was concentrated on one side. Spreading lateral correction over the approach preserved retention but missed the loss criterion on another fresh panel. Compare delayed and immediate prioritization of the visible contact closest to the visible objective. The immediate rule performed best across the three development groups. Adopt it only for the scripted 5v5 candidate. No actor receives hidden coordinates or a layout identifier. Preserve original thresholds, qualification chain, historical opponents and failed trials. [Evidence](../experiments/qualification.md#objective-priority) supports the scripted gate only. Require new qualification on a change of policy or environment.
