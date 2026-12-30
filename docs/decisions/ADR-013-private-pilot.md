# ADR-013 · Freeze private Mirage rows before forecasting

**Accepted · 2026-12-30 · P4 and P5**

The [generated probes](ADR-010-parser-probes.md) could check envelopes but lacked live position evidence. The [private trial](../experiments/mirage-pilot.md) compared matching training rounds over the same ticks on both admitted builds.

Use demoparser2 0.42.2 for native self-state and Awpy 3.7.0 for a second view of round boundaries, sides, positions and deaths. Awpy can share underlying parser code. Its generic pose, flag and velocity aliases were incomplete. Neither reader establishes physical inputs. Verify the clock and inspect event rows separately. Reject other profiles until audited.

Use an immutable group directory with a receipt and a final manifest. A single flat export would mix replay evidence, inputs and outcomes and require rewriting completed matches on retry. Keep past-valid anchors separate so missing future observations cannot influence eligibility. Fit transforms on unique training observations to avoid overweighting overlapping windows.

Pin the local review to a manifest digest and check current source grants. Export only a separate training preview to the paired viewer. A source review does not grant training or disclosure. Revisit the profile on reader changes, new builds, clock discrepancies, changed rights or material loss of coverage.
