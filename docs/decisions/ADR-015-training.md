# ADR-015 · Separate interactive learning from sealed evaluation

**Accepted · 2026-12-31 · Phase 7**

[ADR-014](ADR-014-movement.md) consumed the allowed test comparison. Reusing that workflow for interactive tuning would expose test outcomes. Offer small CPU profiles on generated data or reviewed training and validation groups only. CPU avoids the earlier GPU thermal stop. This limits throughput and model choice.

- Keep PyTorch outside the API process. Bind each reviewed draft to code, dependency lock and dataset permission. Serialize admissions and receipts in private SQLite. Recheck a revision before a command, then let the isolated worker acknowledge it at an update boundary. Poll durable progress so a lost browser does not own training.
- Keep immutable artifacts and an append-only selection history per binding. A selection changes a pointer after verification. A copy-over scheme would lose rollback evidence. Archive preserves files and counts toward capacity. Allow generated-only summary export.
- Draw layers from actual forward hooks. Detach them after the inspection pass. Show a global clipped gradient measurement and optional bounded activation summaries. Arbitrary architectures, per-neuron explanations and continuous hooks are outside this profile.
- Store validation examples locally. Return explicit observation and forecast fields and require a persisted forecast ID before returning an endpoint. Hiding labels with CSS would disclose them to the client. Restrict comparisons to identical histories. This is an educational reveal flow for a trusted local operator.

See the [operator guide](../tutorials/training.md) and [regression evidence](../devlogs/011-training.md).
