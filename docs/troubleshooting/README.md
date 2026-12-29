# Troubleshooting the foundation

These checks apply to the current documentation checkout. Application troubleshooting belongs with a verified release. There are no training, database or UI commands to run yet.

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
