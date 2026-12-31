# 15 · Computer vision

[Index](README.md) · P12 · opt-in offline research · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Delivered scope

[ADR-020](../docs/decisions/ADR-020-beacon.md) restricts the recorder to a single original generated lane. Practice buffers expire on withdrawal or exit and never enter training. [Beacon Lane](../docs/experiments/beacon.md) compares left and right classification on a separate generated cohort. [Manual replay files](../docs/tutorials/vision.md) may undergo an independent, private masked reconstruction check only after review. No direct game control, desktop capture, label inference or personal mixture. Broader tasks below require new evidence.

## Consent and stream boundaries

Enable only after a validated structured baseline and an authorization review. Prefer a local, user-supplied recording with explicit permission. For optional capture require a named source window, visible preview, explicit start, continuous recording indicator, immediate stop and voluntary labels from the scoped research session. Never subscribe to system-wide input, microphone, unrelated windows, notifications or private messaging. Reject a capture method that cannot enforce this boundary. Stop on focus loss, target replacement, consent withdrawal or uncertain source. Require a new explicit start.

An authorized session may contain scoped frames, monotonic timestamps, voluntary movement and orientation labels, weapon selection, game events and round outcomes. Label provenance and quality separately. Store local pseudonymous session IDs, consent scope, clock calibration and retention choice. Withdrawing consent blocks reuse and identifies derivatives for reviewed removal. Keep all personal data local. Review [source constraints](../docs/research/demos-and-rights.md) before replay rendering.

## Alignment and tasks

Use common anchors to estimate offset and drift on separate calibration points. Report residual p50/p95 and dropped/duplicate frames. Match observations causally. Reject alignment with p95 residual above half the chosen sample interval, clock discontinuity or uncertain perspective. No spectator x-ray, future overlay, unrelated chat or third-person camera. Label visible evidence independently. A demo cannot supply original frames by assumption.

Test visible entities, environmental context, equipment, HUD, smoke, flash, spatial relations and visual state classification separately. Begin with reviewed labels and simple classification. Split entire sessions and match families before frame extraction. Audit label agreement. Report per-class precision, recall and confusion, detection AP at declared overlap thresholds and performance by occlusion and lighting.

## Resource ladder

Compare a tiny CNN with MobileNetV3 Small and ResNet18 at 160×90, 224×126, 320×180 and 416×234 as resources allow. Train the encoder alone. Evaluate a frozen encoder, cached embeddings keyed by consent, frame, transform and model digest, then frame skipping, AMP, quantization or small detectors one at a time. Benchmark warm batch-one latency, throughput, peak VRAM/RAM and storage. Fuse a frozen visual representation with aligned spatial and temporal inputs only after a separate ablation.

Test target loss, privacy masking, misalignment, corruption, withheld sessions, cache invalidation and storage exhaustion. Publish only cleared aggregates. See [vision evidence](../docs/research/vision.md).
