# How large is the first experiment?

**Reviewed 2026-12-28.** Can a 6 GB laptop GPU, 24 GB system memory and approximately 300 GB free storage support the proposal? Those capacities are owner estimates. All figures below are calculated scenarios. No run, data sample, speed, hardware inventory or compression measurement is implied.

## A small predictor

The [proposed GRU](../../specs/10-neural-network-architecture.md) starts with 16 candidate features. Using the [GRU weight layout](https://docs.pytorch.org/docs/2.16/generated/torch.nn.GRU.html), the projection, normalization, second projection, recurrent unit and output have 4,352 + 512 + 32,896 + 99,072 + 258 = **137,090 parameters**. This changes if the field audit changes the input width.

- At batch 32, `32 × 32 × 16 × 4` is 65,536 bytes for the FP32 input. A single 256-wide activation slab at that shape is 1 MiB.
- A simplified FP32 AdamW budget for weights, gradients and two moments is `137,090 × 16 = 2,193,440` bytes, about 2.09 MiB. It excludes every activation saved for backward, optimizer temporaries, kernels, allocator caching, framework and driver state, checkpoint duplication and display usage.
- This suggests a sensible first trial. It cannot establish usable batch size or justify filling memory. Compare end-to-end CPU and GPU cost. [CUDA memory accounting](https://docs.pytorch.org/docs/2.16/notes/cuda.html) distinguishes allocated and reserved memory. Also measure total device use and the host process tree.

## Storage sensitivities

Use decimal GB for capacity. Assume **30 minutes, ten player streams and 16 observations/s** as an example before eligibility exclusions. That gives 288,000 player rows. An illustrative 96 bytes per row includes 64 bytes of FP32 features and an assumed 32 bytes of keys, flags and labels. Actual parser, metadata and encoding costs may be considerably different.

| Independent demos at that size | Row equivalents | At 96 bytes per row | Maximum mean raw size within 60 GB |
| ---: | ---: | ---: | ---: |
| 1 | 288,000 | 27.648 MB | 60 GB |
| 5 | 1,440,000 | 138.24 MB | 12 GB |
| 25 | 7,200,000 | 691.2 MB | 2.4 GB |
| 100 | 28,800,000 | 2.7648 GB | 600 MB |
| 250 | 72,000,000 | 6.912 GB | 240 MB |
| 500 | 144,000,000 | 13.824 GB | 120 MB |
| 1,000 | 288,000,000 | 27.648 GB | 60 MB |

The final column is a **ceiling**, not an estimate of observed file size. A stage may fail the raw budget far earlier than the row budget. Archives, repeated versions, parser caches, per-event tables, masks, temporary writes and manifests also consume space. Neither Zstandard nor a deduplication ratio is assumed. Profile real [Parquet writer options](https://arrow.apache.org/docs/python/generated/pyarrow.parquet.write_table.html).

Materializing every overlapping history at every row would approach `288,000 × 32 × 16 × 4 = 589,824,000` bytes per illustrative match for inputs alone. Invalid anchors reduce this. Store rows once and generate windows from indexes. At 320×180 RGB, 16 frames/s, one uncompressed hour is 9.95328 GB. A hypothetical 128-value FP16 embedding at that rate is 14.7456 MB/hour before timestamps, index, metadata and cache versions. It loses information and cannot replace consent or original-evidence retention decisions.

## Admission decision

Budget 225 GB for project growth plus 75 GB free per [storage plan](../../specs/27-storage-management.md). Before scaling, measure the real per-volume working peak and check the separate 50 GB protective floor. Example only, with 90 GB free, 5 GB already reserved and 14 GB peak additional work, projected free is 71 GB. Hold the job at the default planning reserve. With an explicit revised profile it could pass the hard floor. A 36 GB peak in that example leaves 49 GB and must be rejected.

Apply the [benchmark protocol](../benchmarks/README.md) at each stage. Measure sustained speed, memory headroom, cache growth and restart cost before discussing additional storage. Keep the optional 60–150 GB outside baseline capacity.
