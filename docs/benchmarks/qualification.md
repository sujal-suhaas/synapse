# Tensor qualification

**P1-M02-T002 · Protocol recorded 2026-12-29 before device trials.** Compare the exact CPU and CUDA variants of PyTorch 2.16.0 from the [official CPU](https://download.pytorch.org/whl/cpu/torch/) and [CUDA 13.4](https://download.pytorch.org/whl/cu134/torch/) indexes on the [verified laptop](host-inventory.md). Isolate the profiles with [uv's explicit sources](https://docs.astral.sh/uv/guides/integration/pytorch/). The [NVIDIA compatibility guidance](https://docs.nvidia.com/deploy/cuda-compatibility/latest/minor-version-compatibility.html) informs selection. Only successful operations can qualify this installation.

## Acceptance before execution

Use FP32 with one CPU thread and fixed dyadic inputs. This is a deterministic calculation without random sampling. Multiply `[[1, -2], [3, 4]]` by `[[0.5, -1], [1.5, 0.25]]` and add `[0.25, -0.5]`. Compute the mean square of the four results. Differentiate with respect to weight and bias, then calculate one disposable weight update at step size 0.125. Never save a model.

Require all 15 scalars to be finite and within `1e-6 + 1e-5 × abs(reference)` of the following independently derived values. Compare the accelerator against both these values and the CPU calculation in the same wheel. Require exact device placement, a matching reviewed adapter and no CPU fallback.

| Quantity | Row-major values |
| --- | --- |
| Output | −2.25, −2, 7.75, −2.5 |
| Mean square | 18.84375 |
| Weight gradient | 10.5, −4.75, 17.75, −3 |
| Bias gradient | 2.75, −2.25 |
| Updated weight | −0.8125, −0.40625, −0.71875, 0.625 |

Read the selected adapter again before execution. Allow up to 256 MiB between driver-reported dedicated memory and framework-visible capacity for driver reservations. Require 512 MiB of free space beyond the 1.5 GB device headroom, and defer the check at 80 °C or above. Preserve all vendor controls. A missing framework, CPU-only build or unavailable GPU must return a nonzero status for a CUDA request.

## Observed results

On 2026-12-29 at 09:58:06 UTC the [cross-profile check](../../tests/smoke/verify_profiles.py) passed on Windows 11 build 26300.10253, CPython 3.12.16 x64, driver 617.42 and an RTX 3050 Laptop GPU. The actual CUDA wheel reported runtime 13.4, compute capability 8.6 and 6,441,926,656 bytes visible to the framework. That is 524,288 bytes below the independently measured dedicated capacity. The [lock](../../uv.lock) had SHA-256 `d720956f45c065dda48a97cb03c896491dfef1915e94aef24f31e6019b99e8a7`.

| Profile | Selected device | Finite values checked | Maximum absolute error |
| --- | --- | ---: | ---: |
| PyTorch 2.16.0+cpu | CPU | 15 | 0 |
| PyTorch 2.16.0+cu134 | CUDA ordinal 0 | 15 | 0 |

Maximum absolute difference between the two builds was 0. The CUDA build also computed the CPU control in the same process. The base profile returned exit 2 for absent PyTorch, the CPU build returned 2 on a CUDA request, and the accelerator build returned 2 when its GPU was hidden for that child process. A subsequent normal CUDA request passed. No system GPU visibility setting changed.

These values are exactly representable in FP32. Agreement confirms this allocation, matrix product, reduction, differentiation and update only. It says nothing about long-run stability, other kernels, mixed precision, convergence or model accuracy. The [setup commands](../tutorials/local-setup.md#optional-tensor-profiles) reproduce the checks.
