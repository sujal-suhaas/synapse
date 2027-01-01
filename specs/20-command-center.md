# 20 · Command center

[Index](README.md) · P2 onward · product contract · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Team arena

Both navigation surfaces expose **Teams** in Interaction alongside Self-play. The [walkthrough](../docs/tutorials/teams.md) describes paired spectator playback and the fixed candidate gate. Keep spectator state out of actor decisions. Always show panel-specific wins, damage and scaling blockers even when another lineup is selected.

## Self-play arena

Show Interaction directly after Workspace in both navigation menus. Verify the entire Self-play link is in view before a click can scroll it into view. The [arena](../docs/tutorials/arena.md) lists verified local studies, displays the paired decision and replays both sides from saved tactics. It offers frame stepping, speed, seeking, ratings, head-to-head intervals and training mix. Recovery and rollback use the worker CLI.

## Policy review

Use **Simulation → Policy study** for the [latest local experiment](../docs/experiments/relay-policy.md). The page separates training rewards and update diagnostics from held-out captures and paired curriculum trials. It has no promotion or training controls.

## Implemented simulation lab

[Simulation](../docs/tutorials/simulation.md) supports course and seed selection, a cap, four controller presets, mirrored trials, local trace files and replay verification. The operator can inspect an observation overlay, a distinct spectator view, the event clock and terminal reward. A headless result offers reconstruction from its recorded actions.

## Implemented learning profile

**Datasets → Vision** contains [source preview and local review](../docs/tutorials/vision.md), voluntary labels, visible stop, withdrawal and a separate [read-only generated study](../docs/api/local-v1.md#generated-visual-study). No browser storage of practice frames. An absent study displays an empty state.

The [Phase 7 console](../docs/tutorials/training.md) offers two fixed-shape CPU architectures and keeps model history separate from diagnostic jobs. [ADR-015](../docs/decisions/ADR-015-training.md) bounds configuration, sampling and disclosure. The [local protocol](../docs/api/local-v1.md#interactive-learning) keeps validation labels out of preview and commit responses. The broader screen goals below include later work.

## The central question on each screen

The operator should be able to answer what is running, which evidence it uses and what to do next. Begin with a truthful empty Overview, hardware readings, a small job monitor, local settings and sanitized development progress in P2. Add management and inspection with each subsystem. Expose only supported operations. A missing capability gets a reason and a roadmap link where useful.

| Navigation group | Workspace and route | First useful outcome |
| --- | --- | --- |
| Home | Overview `/` | Check freshness, latest event and next safe action. |
| Evidence | Dataset manager `/datasets` | Approve, import, inspect, retry and freeze a version. |
| Evidence | Professional player explorer `/players` | Compare matched samples with inference labels. |
| Evidence | Map intelligence `/maps` | Scrub a coordinate-only replay and verify transformations. |
| Learning | Training center `/training` | Validate, reserve, run, pause and restore. |
| Learning | Neural network inspector `/inspector` | Trace a real layer, shape and measured distribution. |
| Learning | Prediction explorer `/predictions` | Commit forecasts before revealing the endpoint. |
| Learning | Experiment history `/experiments` | Compare runs with lineage and cost. |
| Learning | Model registry `/models` | Verify compatibility, evaluate and revert promotion. |
| Interaction | Simulation lab `/simulation` | Step through an agent view and inspect reward attribution. |
| Interaction | Self-play arena `/arena` | Replay a paired series and interpret ratings. |
| Operations | Hardware monitor `/hardware` | Identify the constrained resource with time-aligned samples. |
| Operations | Storage manager `/storage` | Estimate peak storage and preview cleanup safely. |
| Operations | Project development tracker `/project` | Follow milestones, decisions and known issues. |
| Operations | Settings `/settings` | Review scoped roots, limits, defaults and accessibility. |

## End-to-end contract

P2 adds the dedicated `/jobs` route alongside the fifteen workspaces. It shows a priority window of 50 jobs, state and text filters, available controls and a paginated history for larger catalogs. [Project](../frontend/src/operations/Home.tsx) links the deferred workspaces and their prerequisites. Unavailable deep links never start jobs. The [operating guide](../docs/tutorials/command-center.md) covers connection, preferences and recovery.

The [Phase 5 command center](../docs/tutorials/command-center.md) has eight active pages. Maps defaults to generated tracks and offers a separately selected training round. Overview and Hardware share a timestamped window of counters. Storage shows inventory and reservation pressure. Jobs controls the generated CPU check. Datasets handles reviewed intake and aggregate pilot review. Settings reviews alerts, sampling and display preferences. Project shows the reviewed task fields and flags modified or unverifiable sources. Preserve job activity and the last confirmed snapshot during reconnection. A stale screen cannot authorize a command.

In [Datasets](../docs/tutorials/demo-intake.md), select approved inbox files by keyboard or matching local file details. Review the exact selection and permission, preview space and exclusions, then confirm once. Show a per-item queue with current actions and a searchable registry with checksum, integrity, origins and metadata gaps. Hide private details on an incomplete refresh or missing current review. Count open diagnostics and active import items separately from unique registered content. Verify the [generated browser cases](../tests/ui/verify_intake.py) before a private acceptance check.

Later phases should let an operator progress from a permitted source through quality review, grouped splits, an experiment draft, a monitored run and a reproducible report without editing source files. Keep dataset, run, checkpoint, timestamp and split context across linked views via opaque IDs. Never serialize secrets or raw paths into URLs. Distinguish draft, requested, accepted, running, paused, completed and failed states with server acknowledgements.

The signature interaction is a synchronized history, forecast and reveal timeline. Connect what the model saw to its output, then to the actual error. Educational mode explains measured data with definitions, units, limitations and a proposed check. It must remain optional and keyboard accessible.

## Acceptance path

Use [workspace contracts](../docs/architecture/command-center.md) and [Frontend design](21-frontend-design.md). Verify first-use, no-permission, successful, incomplete, stale, failed, reconnect and restart paths. Closing the browser leaves ordinary jobs running. Loss of capture supervision stops personal recording. No data means no graph and no invented values. Exports require a review of sensitive fields. All high-cost or irreversible choices show their scope before confirmation.

Transfer opens with the [independent comparison](../docs/tutorials/transfer.md#independent-recordings). Keep per-match and equal-match results separate from pilot measurements. Show each verified simulator panel independently. Missing or invalid evidence must never appear as a passing decision.
