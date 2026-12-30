# Troubleshooting SYNAPSE

The default branch contains the foundation. The [Phase 5 branch](https://github.com/sujal-suhaas/synapse/tree/feat/phase-5) contains the local console, demo registry and [generated grid](../tutorials/calibration.md). Start with the [Windows walkthrough](../tutorials/command-center.md). No real demo or model is needed for the checks.

## A local check stalls

| Symptom | What to do |
| --- | --- |
| Simulation cannot load | Rebuild the client. When the worker is idle, quit the older launcher, [restart the console](../tutorials/command-center.md) from Phase 9 and pair again. |
| A relay trace stops on a mismatch | Check the first reported frame, simulator version and [original course configuration](../tutorials/simulation.md). Keep the recording intact. |
| No UI appears | Check the branch, the locked development profile and the production build. Run the launcher directly in an interactive terminal. Use the exact printed loopback address. |
| Pairing fails | Press Enter at the launcher for a fresh single-use code. Re-pair after a restart or an expired session. Keep the code out of commands, URLs, tickets and screenshots. |
| Controls are disabled | Wait for a current snapshot. Check the launcher and the last saved block. A lost response can follow a successful write. Verify the latest job before starting another one. |
| A job is queued or paused | Check **Hardware** and **Storage**. An occupied CPU slot, active reservation or resource hold can defer work. Follow [pressure recovery](../tutorials/job-recovery.md#when-dispatch-is-on-hold). Wait for an explicit clear before resuming. |
| A file does not appear | Check that the approved copy is under `demos/inbox`, refresh the inbox and review the [supported formats and limits](../tutorials/demo-intake.md#supported-inputs-and-limits). Links and junctions are excluded. |
| Preview is unavailable | Review the current intake decision and its expiry in **Sources**. Check the shared CPU slot. A changed selection requires a new review. |
| An import is interrupted, damaged or restricted | Preserve the original and private catalog. Check the specific reason and [recovery procedure](../tutorials/demo-intake.md#interruptions-and-recovery). A duplicate receipt can point to an existing registry entry. |
| CPU temperature or device counters are absent | Inspect the reason in **Details**. CPU temperature has no verified provider. A CPU-only selection has no GPU readings. If the adapter has changed, repeat [inventory and selection](../tutorials/local-setup.md). |
| The project list is incomplete | Compare the task headings and status lines with the reviewed plan. The tracker hides unknown fields. Missing Git metadata is distinct from an empty roadmap. |
| A benchmark is refused | Review [the preconditions](../benchmarks/console-protocol.md#preconditions). Keep prior evidence and verify cooling, power, current memory and free space. A rehearsal or partial trace cannot support a result. |

For a stopped service or damaged output, preserve the private catalog and use the [recovery and restore drill](../tutorials/job-recovery.md). Never remove a hold based only on elapsed time.

## Pilot or Maps says the operation is unavailable

A running console can serve a new browser build while its Python process still has the old routes. A connected indicator confirms the session only. If pilot review reports a missing operation, wait for jobs and imports to finish. In the launcher terminal type `q` and press Enter. From the project root run `.\.venv\Scripts\synapse.exe console`. Reload the page and pair with the new code.

If the page instead says no pilot or no preview is available, [verify the selection and permissions](../tutorials/private-pilot.md). Rebuilding the dataset is unnecessary for a missing route.

## A documentation check fails

| Symptom | Check | Safe correction |
| --- | --- | --- |
| The Python launcher is missing or the checker cannot find `is_junction` | Inspect `python --version`. On Windows, try `py -3.12 --version` if that launcher is already available. | Use the documented Python 3.12 interpreter for both commands. No ML or web package is required. |
| A link works locally but fails validation | Compare the exact spelling and case with the names in Git. Check whether an editor created a local-only target. | Correct the path and heading. Use a relative path with forward slashes. Do not add private files just to satisfy a link. |
| A numbered spec is missing or repeated | Compare its filename and first heading with [the index](../../specs/README.md). | Restore the canonical title and one matching link. Preserve existing IDs when extending the index. |
| A plan prerequisite or graph edge is missing | Find the task's `Depends on` line and the diagram for the destination phase. Check both endpoints and the direction. | Fix the real dependency first. Update the edge, including the repeated node declaration for a cross-section dependency. A cycle needs an actual sequencing decision. |
| A task cannot be marked complete | Inspect its prerequisite statuses, test evidence, open rights checks and real-host requirements. | Record the missing check and retain a pending status. Keep the task and ledger consistent. |
| A graph passes text checks but renders poorly | Preview the Mermaid block at a normal reading width. Inspect long paths, overlap, clipped labels and unsupported syntax. | Split the view by destination phase or shorten labels while retaining IDs and all edges. Recheck graph parity. |
| Tests pass locally but fail in a fresh checkout | Compare `git status --short --branch` and the staged names. Check whether a required document is ignored. | Stage only intended public files. Update unsafe assumptions about case, folders and generated state in the check. |

## Private material appears in Git status

Stop before committing. Inspect the specific path privately with `git check-ignore -v --` followed by its relative name. An ignore rule does not remove a previously tracked file. Preserve the original. Review the index, data permissions and any previous publication with the owner. If a secret may have been disclosed follow [SECURITY.md](../../SECURITY.md).

## The ledger differs from history

Read [the agent procedure](../../AGENTS.md). Compare the last checkpoint with `git log -10 --oneline --decorate`, both diffs and the actual files. Repeat [the checks](../development/checks.md). Add an explicit correction and new session entry. Keep prior evidence accessible. Never reset a worktree to make the history match a note.

## A real-data or device check is unavailable

A synthetic fixture may prove a parser interface or masking rule. It cannot establish actual coverage, GPU compatibility or model performance. Record which task needs which resource. Consult the [source review](../research/demos-and-rights.md) and [benchmark protocol](../benchmarks/README.md). Do not download substitute material or install a training environment to repair a documentation checkout.
