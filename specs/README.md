# Specification index

Read [state.md](../state.md) first and follow [AGENTS.md](../AGENTS.md). The [plan](../IMPLEMENTATION_PLAN.md) owns delivery status. These specifications describe target behavior, proposed settings and how to verify them. They do not certify implementation.

For Phase 15 read [inference constraints](34-future-expansion.md), [timing evidence](../docs/experiments/inference.md) and [readiness](../docs/development/readiness.md).

For Phase 14 read [offline boundaries](34-future-expansion.md), the [compatibility table](../docs/research/transfer.md) and [recorded comparison](../docs/experiments/transfer.md). The follow-up covers [five independent matches](../docs/experiments/independent.md) and [scripted simulator qualification](../docs/experiments/qualification.md#objective-priority).

For Phase 13 read [team isolation](19-multi-agent-learning.md), [Crosswind](../docs/experiments/crosswind.md) and [team replay](../docs/tutorials/teams.md).

For Phase 12 read the [visual contract](15-computer-vision.md), [study](../docs/experiments/beacon.md) and [recording boundaries](../docs/decisions/ADR-020-beacon.md).

For Phase 11 read [the league contract](14-self-play.md), [paired results](../docs/experiments/meridian.md) and [operator walkthrough](../docs/tutorials/arena.md).

For Phase 10 read [the CPU study](../docs/experiments/relay-policy.md) and [its decision](../docs/decisions/ADR-018-approach.md) with specifications 12 and 13.

For Phase 5 read [group assignment](08-dataset-engineering.md), [features](09-feature-engineering.md), the [reader decision](../docs/decisions/ADR-013-private-pilot.md) and [private verification](../docs/tutorials/private-pilot.md).

Phase 9 implements the [original world](17-simulation-engine.md) and [operator lab](../docs/tutorials/simulation.md).

Phase 8 covers the [native speed audit](../docs/research/speed-labels.md) and [specialist comparison](../docs/experiments/behavior.md).

Phase 7 adds the [interactive CPU profile](../docs/tutorials/training.md) and [validation reveal contract](../docs/decisions/ADR-015-training.md).

Phase 6 uses the [predeclared experiment](../docs/experiments/phase-6.md) and [operator procedure](../docs/tutorials/forecasting.md).

## Reading routes

- **Operate the local console** with 20–23, 26 and 27, then the [Windows walkthrough](../docs/tutorials/command-center.md).
- **Review the next milestone** with 06, 23, 30 and 33, then the [source review](../docs/research/demos-and-rights.md). Intake requires an owner decision and documented rights for each source.
- **Review the first result** through 06–11, 24, 25 and 29 plus the [experiment protocol](../docs/experiments/movement-protocol.md).
- **Trace a user action** through 20–23 and [the architecture diagrams](../docs/diagrams/README.md).
- **Change a decision** by checking [evidence](../docs/research/README.md), [decision history](../docs/decisions/README.md), dependencies and affected tests.


## Foundation and operating constraints

| Spec | Read for |
| --- | --- |
| [00 · Project overview](00-project-overview.md) | First result, audience and scope |
| [01 · Project vision](01-project-vision.md) | Long-term questions and evidence for progress |
| [02 · Requirements and release evidence](02-requirements.md) | Fifteen capabilities and their release evidence |
| [03 · Hardware constraints](03-hardware-constraints.md) | Reported hardware, units, inventory and resource gates |
| [04 · System architecture](04-system-architecture.md) | Runtime ownership, isolated workers and durability |
| [05 · Technology stack](05-technology-stack.md) | Staged dependencies and compatibility checks |

## From evidence to a model

| Spec | Read for |
| --- | --- |
| [06 · Data acquisition](06-data-acquisition.md) | Source rights, safe import, deduplication and scale |
| [07 · Demo parsing](07-demo-parsing.md) | Field coverage, timeline integrity and adapter selection |
| [08 · Dataset engineering](08-dataset-engineering.md) | Group splits, sampling, windows and immutable manifests |
| [09 · Feature engineering](09-feature-engineering.md) | Four data views, channel order and mutation tests |
| [10 · Neural network architecture](10-neural-network-architecture.md) | Five predictors, tensor shapes and starting training profile |
| [11 · Imitation learning](11-imitation-learning.md) | Label validity, specialist hypotheses and closed-loop limits |

## Learning in an original environment

| Spec | Read for |
| --- | --- |
| [12 · Reinforcement learning](12-reinforcement-learning.md) | PPO comparison, reward ledger and abuse checks |
| [13 · Curriculum learning](13-curriculum-learning.md) | Twelve measured gates, progression and retention |
| [14 · Self-play](14-self-play.md) | Population mixing, ratings and rollback |
| [15 · Computer vision](15-computer-vision.md) | Consent, clock alignment and efficient perception |
| [16 · Map intelligence](16-map-intelligence.md) | Projection, map layers and spatial validation |
| [17 · Simulation engine](17-simulation-engine.md) | Original deterministic world and replay protocol |
| [18 · Agent intelligence](18-agent-intelligence.md) | Decision rates, expiry and memory isolation |
| [19 · Multi-agent learning](19-multi-agent-learning.md) | Cooperation, shared policies and decentralized inference |

## Command center and persistence

| Spec | Read for |
| --- | --- |
| [20 · Command center](20-command-center.md) | Console workspaces and end-to-end outcomes |
| [21 · Frontend design](21-frontend-design.md) | Design tokens, laptop layouts and accessibility |
| [22 · Backend API](22-backend-api.md) | Versioned commands, durable jobs and event recovery |
| [23 · Database design](23-database-design.md) | Metadata invariants, transactions and migration |
| [24 · Experiment management](24-experiment-management.md) | Lineage, reproducibility and comparisons |
| [25 · Model management](25-model-management.md) | Verified checkpoints, retention and restart |

## Operations and quality

| Spec | Read for |
| --- | --- |
| [26 · Hardware optimization](26-hardware-optimization.md) | Throughput, thermals, pressure and bounded retries |
| [27 · Storage management](27-storage-management.md) | 300 GB envelope, forecasting and cleanup |
| [28 · Testing strategy](28-testing-strategy.md) | Test layers, negative controls and completion evidence |
| [29 · Evaluation metrics](29-evaluation-metrics.md) | Endpoint formulas, uncertainty and fair comparisons |
| [30 · Security and privacy](30-security-and-privacy.md) | Local trust boundaries, consent and redaction |
| [31 · GitHub workflow](31-github-workflow.md) | Local branches, public checks and publication gates |
| [32 · Documentation strategy](32-documentation-strategy.md) | Source of truth and update ownership |
| [33 · Risk assessment](33-risk-assessment.md) | Fifteen risks, triggers, mitigation and fallback |
| [34 · Future expansion](34-future-expansion.md) | When to expand and when to stop |
| [35 · Agent workflow](35-agent-workflow.md) | Session sequence, ownership and definition of done |

## How to interpret the documents

Owner constraints, data permissions and safety boundaries apply throughout. Numerical defaults and design candidates are testable proposals unless explicitly identified as observed measurements. Preserve the [original request](../MASTER_PROMPT.md) as historical input. Record any change, evidence and affected tasks in the ledger and decision history.
