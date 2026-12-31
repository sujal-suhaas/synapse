# Recorded Mirage team movement

2027-01-01 · P13-M01-T001/T002 · [Decision](../decisions/ADR-022-recorded-teams.md) · [Reproduce locally](../tutorials/teams.md)

## Question

Does adding the positions and velocities of living teammates reduce error in predicting one player's horizontal displacement over the next 500 ms? The private run used the original whole-match split. Three HLTV demos supply training windows, one supplies validation and the prior test match stays closed. Each training match also serves once as the held-out match for a two-match fit. Validation has been used in earlier phases.

## Procedure

The [runner](../../scripts/bench/recorded_teams.py) checks the catalog, grants, original demo hashes and pinned live replay files. The [reader](../../scripts/datasets/team_rows.py) samples native ticks divisible by eight at 64 Hz. A candidate requires 500 ms of continuous own history and at least one live teammate. Drop missing endpoints, including deaths and round boundaries. This conditions estimates on survival. Teammates contribute at observation time even when they will die during the horizon. Count 2v2 from all live rows at that tick before filtering anyone for missing future data.

The [estimator](../../src/synapse/agents/team/recorded.py) uses own position, side, recent velocity over 125 ms, successive 250 ms velocities, speed and its interaction with recent velocity. Pool other same-side positions relative to self, known velocities, support counts and distance features. Exponential weights use a 500-unit scale. No communication logs, voice, enemy tracks or actor identities enter the model. Teammate tracks are observer information and may exceed player visibility.

Fit ridge regressions with penalty 100, training-only standardization and unpenalized intercepts. No random initialization or sampling. Compare shared and separate side models, constant recent velocity and a teammate model. At inference also replace the teammate block with its value 250 ms earlier or its training mean. These are sensitivity checks. The additional specialist fits use only observed 2v2 training windows and were added after inspecting the broader fit on validation. Treat them as exploratory.

## Evidence and limits

Completed privately with the CPU profile, NumPy 2.6.0, one OpenBLAS thread and an exclusive worker. Report mean Euclidean endpoint error in world units by player window, the difference between teammate and shared error averaged equally over rounds, and the number of rounds improved. Overlapping windows are dependent. The local report includes support, per-side and training fold diagnostics, sampled parent RSS in bytes and elapsed seconds. Batch forecasting time includes both families and all controls. It is not an online deadline measurement.

The private checkpoint contains fitted coefficients, split and source bindings, metrics and a bounded training-only clip. Numeric match results stay local. Evidence does not establish a reliable 2v2 advantage. There is no win-rate estimate, promotion or 5v5 qualification. The [archived simulation](crosswind.md) remains separate.

Check [numerical isolation](../../tests/team/check_recorded.py), [receipt recovery](../../tests/team/test_recorded.py) and [browser playback](../../tests/ui/verify_teams.py).
