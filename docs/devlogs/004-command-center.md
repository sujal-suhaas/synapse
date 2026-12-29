# 004 · Did the job start twice?

**2026-12-30 · P2-M01 and P2-M02** · [Journal](README.md) · [Operating guide](../tutorials/command-center.md) · [Laptop measurements](../benchmarks/phase-2.md)

Imagine pressing Start and losing the connection just as the service accepts the job. The browser cannot tell whether the command reached the worker. Sending another start could duplicate the work. Assuming it failed could leave a job consuming the laptop's resources unnoticed.

We reproduced that ambiguity in the [browser test](../../tests/ui/verify_console.py). The service accepted a real request and returned HTTP 202. The test discarded the response before the page received it. The browser retried with the same key. Two requests reached the service. **One job appeared.**

## A receipt and a saved block

The [catalog](../../src/synapse/storage/commands.py) commits the request fingerprint, receipt and state change together. A repeated request gets its first receipt. Changing the request under that key is an error. Progress comes separately from a spawned CPU worker. Each block contains 128 generated paths. The coordinator checks the arithmetic before it advances the saved count.

Closing every tab during a check gave us a way to test ownership. When the browser reopened, the same job had saved more blocks. Dropping snapshot reads disabled conflicting controls until the browser caught up. We also separated the WebSocket replay cursor from snapshot refreshes. A newer snapshot can arrive before an older event that is already in flight.

## What the laptop told us

The first opportunity for a full timing run coincided with a GPU at 89 °C and a driver thermal warning. Preflight refused to start. We waited for the warning to clear. In a separate controlled test, a simulated warning paused a real CPU worker at a verified boundary. The slot became available again and the paused job needed an explicit resume. Nothing changed the laptop's cooling or power settings.

On the Ryzen 5 7235HS laptop, a later run filled the 50-job list and kept a worker running across each set of measurements. The slowest of six local feedback p95 values was **38.7 ms**. The p95 delay from a committed event's recorded timestamp to the test callback was **251.545 ms**. These clocks answer different questions. Moving a cursor is local. Showing that a job has paused requires a round trip and a safe stopping point.

![Measured keyboard feedback at both laptop sizes with a worker active](../benchmarks/console-latency.svg)

The [full report](../benchmarks/phase-2.md) includes all eight timing rows, 737 hardware readings, a missing CPU temperature sensor and the limitations of headless testing. A second build from a clean source archive used cached packages and a CPU-only selection. It generated identical client assets and passed the same browser workflow without a Git directory.

## What comes next

The diagnostic tells us whether commands and recovery work on generated paths. It cannot establish anything about player movement. The next planned task is to represent permitted uses, expiry and withdrawal for an input. That work needs owner review. The [source review](../research/demos-and-rights.md) still records no professional training grant.
