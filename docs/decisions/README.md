# Architecture decisions

Records capture why a choice currently fits, what it costs and which observation would change it. “Accepted for planning” records the owner’s stated boundaries and the design that enforces them. “Proposed” requires an implementation-phase test before adoption. No entry claims a deployed service.

| ID and decision | Status |
| --- | --- |
| [ADR-001 · One local application with independent workers](ADR-001-local-first-architecture.md) | Accepted for local diagnostics |
| [ADR-002 · PyTorch with an independent CPU reference](ADR-002-pytorch-framework.md) | Accepted for FP32 diagnostics |
| [ADR-003 · Immutable Parquet partitions and lazy windows](ADR-003-parquet-dataset-storage.md) | Proposed |
| [ADR-004 · A small GRU after three controls](ADR-004-gru-initial-model.md) | Proposed |
| [ADR-005 · A browser command center from the first usable jobs](ADR-005-react-command-center.md) | Accepted for local operations |
| [ADR-006 · A local SQLite catalog with one writer](ADR-006-sqlite-metadata-storage.md) | Accepted for local diagnostics |
| [ADR-007 · Check rights and separate four data views](ADR-007-permissions-and-observations.md) | Accepted for intake, later views planned |
| [ADR-008 · Keep interaction inside an original simulation](ADR-008-original-simulation.md) | Accepted for planning |
| [ADR-009 · Local inbox and fenced import attempts](ADR-009-local-intake.md) | Accepted for Phase 3 |
| [ADR-010 · Generated calibration and reader probes](ADR-010-parser-probes.md) | Accepted for testing |
| [ADR-011 · Reviewed match partitions](ADR-011-match-partitions.md) | Accepted for engineering |
| [ADR-012 · Stage replay bytes before copying](ADR-012-local-replay-copy.md) | Accepted for local testing |
| [ADR-013 · Freeze private Mirage rows](ADR-013-private-pilot.md) | Accepted for the pilot |
| [ADR-014 · Movement comparison](ADR-014-movement.md) | Accepted for Phase 6 |
| [ADR-015 · Interactive learning](ADR-015-training.md) | Accepted for Phase 7 |
| [ADR-016 · Speed and movement](ADR-016-behavior.md) | Accepted for Phase 8 |
| [ADR-026 · Independent movement evaluation](ADR-026-independent.md) | Accepted for private Phase 14 evaluation |
| [ADR-025 · Recorded and simulated team evidence](ADR-025-qualification.md) | Accepted for local qualification work |
| [ADR-024 · Equivalent CPU forecasts](ADR-024-inference.md) | Accepted for Phase 15 preparation |
| [ADR-023 · Recorded rate comparison](ADR-023-transfer.md) | Accepted for Phase 14 |
| [ADR-022 · Recorded teammate forecasts](ADR-022-recorded-teams.md) | Accepted for Phase 13 |
| [ADR-021 · Separate teammate decisions](ADR-021-crosswind.md) | Accepted for Phase 13 |
| [ADR-020 · Separate practice and training](ADR-020-beacon.md) | Accepted for Phase 12 |
| [ADR-019 · Independent duel league](ADR-019-meridian.md) | Accepted for Phase 11 |
| [ADR-018 · Approach policy comparison](ADR-018-approach.md) | Accepted for Phase 10 |
| [ADR-017 · Relay physics and replay](ADR-017-relay.md) | Accepted for Phase 9 |

## Revising a choice

Assign a new sequential ID and date. Record context, problem, options, decision, reasoning, advantages, disadvantages, consequences and reconsideration criteria. Link test evidence or the outstanding experiment. When superseding a decision keep the original rationale, mark its status, link the successor in both directions and update the affected [specifications](../../specs/README.md), [plan](../../IMPLEMENTATION_PLAN.md) and [ledger](../../state.md).
