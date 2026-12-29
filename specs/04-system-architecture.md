# 04 · System architecture

[Index](README.md) · Proposed system · P1–P15 · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## One local application, isolated expensive work

A browser presents views. A loopback API authenticates requests and exposes bounded queries. A durable coordinator validates resource reservations and owns metadata writes. Spawned local workers read immutable inputs, write staged outputs and report progress over bounded local channels. A restart reconciles durable jobs and published artifacts. Keep one codebase, one metadata owner and explicit process boundaries.

[Component contracts](../docs/architecture/boundaries.md) cover all 25 subsystems, including inputs, performance tests and failure handling. [System and data-flow diagrams](../docs/diagrams/README.md) illustrate the trust boundaries.

## Dependency rules

- Pure domain packages describe IDs, schema versions, units, clocks, masks and commands. They must import without GPU, UI or web libraries. Filesystem, sensor and parser adapters depend on these contracts.
- Acquisition produces an immutable raw reference and permission record. Parsing yields privileged evidence. Preprocessing groups matches, constructs past-only observations, joins separate targets and seals a dataset manifest. Spatial transforms for rendering never rewrite world coordinates.
- A training job accepts immutable IDs and configuration. Evaluation consumes frozen outputs through a separate truth reader. A policy cannot import the truth reader or access replay storage. A simulation separates internal state from each agent's view.
- The API and a future CLI invoke the same validated operations. Neither owns training state. UI projections expose sanitized facts and cursor-based events. No component executes free-form commands from the browser.

## Durability and contention

A coordinator accepts a command and persists the job plus event in one transaction. One exclusive accelerator lease by default, bounded CPU slots and projected disk reservations protect the laptop. Launch via Windows-compatible spawn with small serializable descriptors. Repeated command keys resolve to one receipt. Progress may be coalesced. Terminal events and checkpoint references must be durable.

Workers write new artifact IDs, verify bytes and request publication. Publish only after same-volume finalization and metadata commit. On failure preserve the last verified version. Reconcile abandoned leases with process ownership before requeueing. See [Backend API](22-backend-api.md), [Database design](23-database-design.md) and [Model management](25-model-management.md).

## Acceptance

Disconnect the client, interrupt one worker, stall telemetry and restart the coordinator. Another reader must remain usable. No orphan can publish stale output. Measure API latency under bounded load, inspect run lineage and verify that an offline replay cannot trigger external actions.
