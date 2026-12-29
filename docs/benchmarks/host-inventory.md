# Windows laptop inventory

**P1-M01-T001 · 2026-12-29 · Read-only snapshot.** This establishes available equipment before the project environment is installed. A passing inventory says nothing about sustained speed or whether any GPU operation has succeeded. Compare with the [protocol](README.md) and [initial budget](../research/laptop-budget.md).

## Reproduce

From a trusted Windows checkout, run the following in Windows PowerShell 5.1. Review the JSON in the terminal. Keep raw output private.

```powershell
powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1
powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1 -Adapter gpu-0 -RequireComplete
powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1
```

The [entry point](../../scripts/inspect-host.ps1) reads [provider fields](../../scripts/host/Providers.ps1) and prints a [schema 1 projection](../../scripts/host/Inventory.ps1). No elevation, setup, package installation, torch import, GPU compute, file writes or network requests are required. The active PATH must be trusted. Windows app execution aliases and tools under the checkout are skipped. These readings describe host tools. Inspect the selected project interpreter separately after provisioning.

- `auto` selects a sole visible adapter. Specify `-Adapter cpu` or choose a reported `gpu-N` when several appear. The alias reflects the current Windows enumeration. Reconfirm model and capacity after changes. The vendor ordinal can differ from this alias. The framework must verify its own device.
- `complete` means the OS, CPU, RAM, selected device, timestamp and volume counters were available. Optional sensors and tools can still be missing. `notes` describes gaps and disagreements. `missing` contains required failures. Unknown quantities are null. The command returns 0 for a readable report, 1 for an internal failure and 2 for an incomplete report with `-RequireComplete`.
- Size fields use bytes. CIM memory in KiB is multiplied by 1,024 and vendor memory in MiB by 1,048,576. A full disk may report zero available bytes. Admission remains separate. `system_volume` points at `project` when they share a drive.

## Reviewed evidence

Sample at **2026-12-29 05:17:35 UTC**, before local provisioning. Free counters vary. No serial numbers, accounts, volume IDs, absolute paths or raw traces are published.

| Field | Observed value | Independent check or limitation |
| --- | --- | --- |
| Operating system | Windows 11 Home Single Language x64, build 26300.10253 | OS caption and build from CIM, registry build and revision checked |
| Processor | AMD Ryzen 5 7235HS, 4 physical cores, 8 logical | Registry model and computer-system logical count agree |
| Memory | 25,769,803,776 installed (24 GiB), 25,439,199,232 OS-visible, 13,296,979,968 available bytes | Two modules of 12 GiB each. OS-visible bytes match the Windows computer-system counter |
| Graphics | NVIDIA GeForce RTX 3050 6GB Laptop GPU, alias `gpu-0`, NVIDIA index 0 | Only one adapter reported. The Windows driver and NVIDIA utility identify the same model |
| Dedicated memory | 6,442,450,944 bytes (6 GiB), 5,005,901,824 bytes free at sample | NVIDIA reported 6,144 MiB total. The Windows driver registry reported the same value in bytes |
| Sampled device sensors | 50 °C, 3.59 W, 16% utilization | Instantaneous counters. No CPU temperature source was used |
| Project volume | 836,157,566,976 total, 356,740,378,624 available bytes | Fixed storage. Logical-disk capacity agrees. Earlier free count differed by 102,400 bytes |
| System volume | 509,721,178,112 total, 199,002,935,296 available bytes | Separate fixed volume. Logical-disk capacity agrees. Earlier free count differed by 3,338,240 bytes |
| Host tools | CPython 3.12.10 AMD64, Node 26.13.1 x64, uv 0.9.21, Windows PowerShell 5.1 | Active executables at the time of the sample |
| Driver and compiler | Windows 32.0.16.1742, NVIDIA 617.42, CUDA driver capability 13.4, nvcc 13.4.92 | Sampled separately with `nvidia-smi --version` and `nvcc --version` |
| Host PyTorch | Distribution metadata 2.15.0+cpu | No framework runtime or operation was probed during inventory. Leave the existing installation untouched |

## Why the memory sources disagree

The legacy [Win32_VideoController.AdapterRAM field](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-videocontroller) is unsigned 32-bit and returned 4,293,918,720 bytes. It cannot represent this adapter's 6 GiB. Keep that number only for comparison. The 64-bit driver value and [NVIDIA telemetry](https://docs.nvidia.com/deploy/nvidia-smi/index.html) agreed. A disagreement larger than the vendor reporting unit (1 MiB) between the latter two makes capacity unknown. Duplicate model names also prevent unattended assignment. Never use a product name to infer memory.

## Validation

[34 synthetic assertions](../../tests/host/test-inventory.ps1) passed in Windows PowerShell 5.1. Coverage includes missing providers, denied storage, valid zeros, two adapters, duplicate model names, truncated and conflicting memory readings, malformed values, privacy canaries and recovery. The first script draft exposed a Windows PowerShell hash-literal parsing incompatibility. Explicit subexpressions fixed it. The actual entry point also rejected `-Adapter gpu-999 -RequireComplete` with exit 2, then returned 0 for `gpu-0`. A fresh report contained no local path or machine name. No continuous measurement, game input, dataset or training took place.

## Storage scan follow-up

On 2026-12-29 an inventory of the growing dependency cache took 4.272 seconds inside a five-second writer wait budget. The [accounting code](../../src/synapse/core/resources.py) now reuses one file status for type, reparse flag, size, volume and identity.

For a controlled comparison on this laptop with CPython 3.12.16, restrict both implementations to the same two quiescent directories, `.venv` and `.venv-cpu`. Time three scans using `perf_counter`, alternating the order. An independent walk summed one entry per device and file ID. The reference and all six runs agreed on 19,319 unique files and 725,284,677 logical bytes. No files were generated for the timing. No random seed applies.

| Implementation | Runs in seconds | Median seconds |
| --- | --- | ---: |
| Commit `9ea2470` | 1.030, 0.823, 0.807 | 0.823 |
| Reused file status | 0.369, 0.330, 0.324 | 0.330 |

These are warm directory traversals during a separate package download. The shared cache was excluded from the paired measurements. This does not bound a larger checkout or guarantee a five-second deadline.
