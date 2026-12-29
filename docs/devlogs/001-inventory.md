# 001 · The laptop reported two memory sizes

**2026-12-29 · P1-M01** · [Journal](README.md) · [Evidence](../benchmarks/host-inventory.md)

The Windows inventory reported about four gigabytes for a six-gigabyte graphics card. A limit based on the first number would have ruled out some experiments before the first measurement. Guessing from the product name could have been unsafe on another laptop.

We checked the driver's 64-bit value and NVIDIA's utility. Both reported 6 GiB. The narrower Windows field cannot represent that number. The inventory now shows the discrepancy, declines to choose between conflicting reliable counters, and keeps unsupported sensors unknown.

The next question was whether a 300 GB plan actually fits. A second snapshot found 356,740,222,976 bytes available on the project volume. The plan leaves **56,740,222,976 bytes beyond the 225 GB allocation and 75 GB reserve**. The system volume is separate. Combining the two free counters would give a misleading answer.

We tested two concurrent requests of 4 GB each against 5 GB of usable space. Just one received a reservation. Reopening the book kept the original reservation in force. Only after explicit reconciliation could another request use the full 5 GB. Ten repetitions of all ten resource tests passed. This checks admission logic without filling a real disk.

The [setup guide](../tutorials/local-setup.md) ties those checks to a private device selection. The next question is whether a locked interpreter and a chosen framework build can execute the same arithmetic on CPU and GPU. No speed claim follows from this inventory.
