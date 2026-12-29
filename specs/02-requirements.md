# 02 · Requirements and release evidence

[Index](README.md) · Normative across phases · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Requirement register

IDs are stable. A phase may deliver a tested subset while later requirements remain open. The evidence column describes the minimum demonstration needed before declaring that capability complete.

| ID | Requirement and first delivery | Acceptance evidence |
| --- | --- | --- |
| R01 | P0 continuity and public documentation | A fresh reader follows the ledger to a unique next task. Links, diagrams, dependencies and local history are checked. |
| R02 | P1 Windows-first local operation | A clean, locked environment runs a CPU diagnostic offline after provisioning. Missing GPU and inaccessible disk produce actionable results. |
| R03 | P1 sustained resource safety | Real warmed samples, units, memory peaks, free-space checks and bounded failure tests precede scaling. |
| R04 | P2 independent control plane | A closed tab leaves a synthetic worker running. Reconnect restores sequence and state. Duplicate commands have one effect. |
| R05 | P3 provenance and authorization | Denied, unknown, withdrawn and duplicate sources never add eligible training rows. Interrupted authorized import resumes safely. |
| R06 | P4 reproducible replay | One permitted file yields a versioned field audit, timeline, round boundaries and reversible coordinate view with unsupported fields labelled. |
| R07 | P5 fair observations | Future and hidden-state mutation leaves earlier inputs unchanged. Whole groups stay disjoint. Every rejected window has a reason. |
| R08 | P6 measurable prediction | Compare all five initial predictors on identical eligible endpoints with train-only scaling, sealed selection and per-match errors. |
| R09 | P6 recoverable training | Kill and reopen a job, validate state and sampler, compare a continued run against an uninterrupted control. |
| R10 | P7 education and provenance | A user traces a chart point to a run and reveals a prediction only after forecasts are saved. Inspection uses real metadata. |
| R11 | P8 extension discipline | One change per comparison with a reliability audit, unchanged split, cost and negative results. |
| R12 | P9–P11 original interaction | Repeat seeded episodes, audit reward components, retain prior skills and replay a frozen tournament. |
| R13 | P12 capture and vision | Explicit consent, focus loss stop, scoped storage, alignment audit and held-out session comparison. |
| R14 | P13–P14 transfer and teams | Decentralized inputs survive hidden-state tests. Unseen tasks and transfer gaps are reported without game control. |
| R15 | P15 reproducible distribution | Clean rerun, disclosure review, owner-approved release scope, documented limitations and rollback. |

## Cross-cutting constraints

Use local processing by default. No mandatory cloud services, paid APIs or GPU-only CI. Keep raw input immutable. Prefer explicit unknowns and masks over imputation. Validate typed commands, scope resource access, minimize identifiers, preserve evidence across crashes and explain every effective setting. Support laptop layouts and keyboard navigation. See [Hardware constraints](03-hardware-constraints.md), [Frontend design](21-frontend-design.md), [Testing strategy](28-testing-strategy.md) and [Security and privacy](30-security-and-privacy.md).

A feature can pass an engineering check with a null scientific result. A synthetic check cannot satisfy a requirement for real data, laptop evidence or consent. Record incomplete gates in [state.md](../state.md).
