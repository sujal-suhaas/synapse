# 002 · The difference between installed and working

**2026-12-29 · P1-M02** · [Journal](README.md) · [Numerical evidence](../benchmarks/qualification.md)

The laptop reported a CUDA-capable driver, an installed CUDA compiler and a CPU-only PyTorch package. Each answer was correct. None answered whether a particular build could allocate a tensor on this GPU and calculate the right gradient.

We left the host installation alone and created a base environment, a CPU wheel environment and a separate CUDA wheel environment. A small calculation with an independently derived answer gave us a direct comparison. All 15 FP32 results agreed exactly. Hiding the GPU from the test process caused the expected refusal. One diagnostic now separates a missing package, a CPU-only build, an unavailable adapter and an arithmetic failure.

We also learned why a passing local lock test might fail on a new runner. Cached wheels can be sufficient for a valid offline installation while the registry metadata needed to resolve a changed dependency is missing. The test now uses a cold index and requires success before the mutation, refusal after it and success after restoration. The [hosted retry passed](https://github.com/sujal-suhaas/synapse/actions/runs/52458002043).

The three environments, interpreter and cache occupied **4,116,731,095 logical bytes** after an offline recheck. Hard-linked files count once. The next experiment will measure how quickly 32-step batches can run while keeping the laptop responsive. These arithmetic results predict neither speed nor accuracy.
