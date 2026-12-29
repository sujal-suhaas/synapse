# 03 · Hardware constraints

[Index](README.md) · P1 measurement contract · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Inputs and units

The owner reports Windows 11, an AMD Ryzen 5 7000-series laptop, GeForce RTX 3050 Laptop with 6 GB dedicated memory, 24 GB system RAM, roughly 300 GB available and an optional 60–150 GB expansion. Steam and CS2 are reported installed. P0 does not inspect devices, validate drivers or depend on either game installation.

Use integer bytes in storage and telemetry. Show decimal GB for the owner budget, GiB for binary allocator figures with labels. Report installed and currently available capacity separately. A GPU model string alone cannot determine free memory or supported kernels.

## Inventory before dependencies

P1-M01-T001 collects a read-only snapshot. Capture OS edition/build and architecture, exact CPU model and physical/logical core counts, installed and free RAM, each adapter and its dedicated memory, selected volume free/total, sensor availability, driver version and available Python/Node executables by version and architecture. Distinguish driver capability, installed toolkit, wheel runtime and actual framework probe. A missing optional tool is a structured unavailable value with reason.

Prefer Windows inventory and standard provider APIs. Cross-check adapters against vendor telemetry where available. Flag disagreements rather than silently selecting integrated graphics. Keep account names, serials, machine IDs, absolute paths and command output out of public reports. Choose a device explicitly on ambiguity.

The [schema 1 inventory](../docs/benchmarks/host-inventory.md) reports aliased volumes and adapters. The 32-bit CIM video memory field is diagnostic only. Compare a 64-bit driver value with vendor telemetry when available. If reliable readings conflict or identical device names prevent association, keep capacity unknown. A selected device is still subject to independent runtime qualification.

## Operational targets, pending measurements

| Resource | Initial target | Action at pressure |
| --- | --- | --- |
| Dedicated graphics memory | Aim for headroom, roughly 3–4.5 GB for training when needed | Include display and other processes. Start small. Decline unsafe jobs and back off under [Hardware optimization](26-hardware-optimization.md). |
| Training process tree | Prefer below 16 GB resident combined | Measure workers too. Reduce prefetch or concurrency before enlarging shards. |
| Free space | Plan 75 GB reserve, protect 50 GB whenever practical | Project peak temporary plus final bytes before admission. Pause safely before exhaustion. |
| CPU and thermals | Preserve interactive work and manufacturer protections | Compare sustained versus burst throughput. Reduce concurrency or pause on warnings. |

## Verification

Use fixture responses for missing sensors, multiple GPUs, denied volume, unknown temperature and insufficient memory. Compare a real sanitized snapshot with Windows and vendor tools manually. Benchmark only after the environment is locked, following [the protocol](../docs/benchmarks/README.md). A new machine gets a new profile and repeats admission tests.
