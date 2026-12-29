# Can visual evidence add value within the laptop budget?

**Reviewed 2026-12-28.** Test whether a permitted, synchronized first-person view improves a defined prediction beyond the structured control. An original spectator file is insufficient evidence of what appeared on a person's screen.

## Sources and implications

[Video PreTraining](https://arxiv.org/abs/2206.11795) demonstrates learning from gameplay video using an inverse-dynamics stage trained with action-labelled material. That work involved a different domain, supervision and compute scale. Treat inferred actions as uncertain. Start from consenting scoped recordings with a small verified label set.

[MobileNetV3](https://arxiv.org/abs/1905.02244) provides a compact architecture family. [Residual networks](https://arxiv.org/abs/1512.03385) motivate ResNet18 as a reference. The speed ranking depends on shape, operators and hardware. Check actual kernel performance and the [torchvision compatibility table](https://github.com/pytorch/vision) before selecting a release. Check the rights for any intended pretrained weights independently. No automatic weight download is assumed.

## Smallest discriminating test

1. Use a permitted private source. Verify preview, start, stop, capture loss, no unrelated content and downstream revocation. Reject methods unable to enforce this. Keep a session-local clock and an independent timing reference.
2. Measure alignment bias, drift and p95 residual against withheld sync points. Separate player perspective from privileged replay labels and reject future overlays. Group complete sessions before selecting frames.
3. Choose one visible task with reviewed annotations and sufficient positive and negative examples. Compare a majority control, small CNN and frozen encoder. Report coverage, false positives, false negatives and errors stratified by smoke, flash, occlusion and HUD variation.
4. Sweep the proposed resolutions in ascending cost. Compare embeddings, frame skipping, precision and quantization separately. Fuse visual and temporal features only after both individual controls. Evaluate an unseen session and missing-modality behavior.
5. If visual access is unavailable, keep the structured task independent. A failed synchronization gate means no joined visual labels.

## Hardware and limits

At 320×180, uncompressed RGB video at 16 frames/s generates about 9.95 GB/hour before metadata. Decoder buffers, textures, activations and host copies increase pressure. Test a short capture with bounded queues, record drops and estimate the real codec size before retaining more. Measure preprocessing plus batch-one inference separately from training. The [capacity note](laptop-budget.md) presents assumptions. Encoder size alone does not establish fit or a viable frame rate.
