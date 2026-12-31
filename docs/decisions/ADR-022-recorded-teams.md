# ADR-022 · Study team movement from recorded matches

Accepted 2027-01-01 · [Teams](../../specs/19-multi-agent-learning.md) · [Experiment](../experiments/recorded-teams.md)

The owner requested evidence from actual HLTV matches. The original [Crosswind decision](ADR-021-crosswind.md) still governs simulated play. A recorded match shows one sequence of actions. It cannot tell us who would have won with different decisions. A broadcast follows selected players and cannot reliably recover synchronized team positions.

Use the approved Mirage pilot for an offline forecast. Compare self-only, separate side fits and a shared fit with teammate observations at identical times. Keep position labels separate from features. Fit a second family restricted to actual 2v2 moments. Preserve whole matches in their assigned partitions. No video collection, external service, live communication, actor export or automatic promotion.

This answers a narrower question about movement while preserving the source clock and teammate availability. The observer knows more than a player. Current 2v2 membership is a study condition, never an actor input. A small, reused validation set limits generalization. Keep the generated study in a separate archive and show an explicit empty state without private evidence.

Revisit a decentralized policy only with verified local observation rules and a measured intervention environment. Keep the existing retention and larger-team prerequisites. Reconsider video only for a visual question with approved footage and verifiable synchronization.
