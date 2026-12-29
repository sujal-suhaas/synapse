# 32 · Documentation strategy

[Index](README.md) · Living documentation · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## One authoritative home per fact

| Material | Owner and update trigger |
| --- | --- |
| [Ledger](../state.md) and [agent procedure](../AGENTS.md) | Session owner records ownership, evidence, limitations and handoff. Archive old sessions append-only with links. |
| [Master brief](../MASTER_PROMPT.md) | Preserve the exact intake. A later instruction changes living decisions and requirements with a dated record. |
| [Specifications](README.md) and [architecture](../docs/architecture/boundaries.md) | Component owner changes contracts with implementation. Explain the reason in a decision record. |
| [Plan](../IMPLEMENTATION_PLAN.md) and [roadmap](../ROADMAP.md) | Task owner updates dependencies, tests and actual status. Keep public milestones understandable and tentative. |
| [Research](../docs/research/README.md) and [decisions](../docs/decisions/README.md) | Date findings, cite direct sources, distinguish measured, documented and speculative claims. Link superseding decisions. |
| [Experiments](../docs/experiments/README.md) and [benchmarks](../docs/benchmarks/README.md) | Run owner records inputs, method, uncertainty, hardware, recovery, failures and reproduction details. |
| [Journal](../docs/devlogs/README.md) and [README](../README.md) | Publish only real milestones with context, challenges, evidence, lessons and next question. Mark plans clearly. |

## Publication rules

Use relative case-correct Markdown links. Keep diagrams as small text sources with a prose explanation. Use tables for comparisons, explicit units for measurements and plain names for controls. Include a screenshot or chart only after actual capture, accessibility text, redaction and rights review. Keep private evidence outside the tree.

Document the public API and error cases before clients depend on them. Every incompatible change needs a version, migration and deprecation notice. Update walkthroughs and troubleshooting when a user-visible flow changes. Avoid fictional quick starts and commands that require nonexistent code.

## Verification

Run [the documentation check](../docs/development/checks.md), inspect rendered diagrams and review source URLs at decision time. A broken citation needs correction or an explicit evidence limitation. If a source or assumption changes, preserve the old observation with its date and document the consequence. Validate from a clean checkout and resolve drift between the plan and reality before handoff.
