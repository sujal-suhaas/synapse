# Checking the documentation

See [source and recovery checks](readiness.md) for the separate tracked-file review and offline installation drill.

Run both commands from the repository root with Python 3.12. They need only the standard library. No game installation, GPU, network, credentials, real demo or training environment is involved.

```powershell
python tools/check_docs.py
python -m unittest discover -s tools -p "test_*.py"
```

The first command checks the working files, including new documentation awaiting staging. A nonzero exit signals a problem. Read the reported filename and line number or task ID, correct the source, then rerun both commands. The second command tests the checker itself using temporary synthetic documents. It deliberately introduces broken links, malformed task records, cycles and graph differences and verifies that each is caught.

## What the checker expects

The public reading paths also cover `scripts/`, `src/`, `tests/`, `configs/hardware/` and `frontend/`. Local configuration, client dependencies, generated bundles, coverage and private profiles are excluded. Code links are checked for existence and spelling. Run the corresponding tests separately.

- **Published reading paths** cover root Markdown and the `docs/`, `specs/`, `.github/` and `tools/` trees. Keep relative inline links on one line, inside the repository, with case-correct paths and forward slashes. Use `%20` or angle brackets inside parentheses for spaces. A malformed link warning usually means a space or missing closing parenthesis. Link to simple headings by lowercase slug. Up to three leading spaces and optional closing hashes are supported. The checker skips symlinks, junctions, private data directories and the contents of the preserved [master brief](../../MASTER_PROMPT.md).
- **Visible content** excludes HTML comments and fenced examples. Close both explicitly. A single-line code span can illustrate a link or task ID without creating a reference. Keep live task IDs in prose when they need a cross-reference check.
- **Structure** includes the public policies, planning and research documents, a pull request template and [ledger](../../state.md) sections A–K. Place at least one `.yml` or `.yaml` file directly in each of `.github/ISSUE_TEMPLATE/` and `.github/workflows/`. Names and extensions are case-sensitive. The issue template directory's `config.yml` and `config.yaml` are configuration only. Markdown files must be nonempty UTF-8.
- **Numbered specifications** start at 00 and include at least 00–35. Use one file per number and link its exact title and filename once in the [index](../../specs/README.md). For example, the first title is `00 · Project overview`.
- **Plan records** use phase, milestone and task headings at levels two, three and four. Keep IDs permanent. Each phase has an epic, each milestone belongs to a phase and each task belongs to its named milestone. Follow an existing task's field names, effort and resource codes. Make the objective the first paragraph. Use [the planning statuses](../../specs/35-agent-workflow.md). A ready or completed task requires completed prerequisites.
- **Dependency views** repeat the direct edges of the [plan](../../IMPLEMENTATION_PLAN.md). Write `None` for a task without prerequisites, otherwise list IDs separated by commas. Keep cycles out. Additional phases and tasks can extend the plan.

## Task chart conventions

The checker recognizes Mermaid diagrams in the plan by task keys such as `t1_1_1`. Use a `flowchart` header with direction `LR`, `RL`, `TB`, `TD` or `BT`. Declare both endpoints in each relevant chart with unpadded numeric keys and exact task IDs. Write a single direct arrow `-->` from prerequisite to dependent task per line, once across the complete graph. Blank lines and standalone `%%` comments are fine. Keep styling, alternate arrows and free-form diagrams outside the task charts.

```text
flowchart LR
    t0_3_2["P0-M03-T002"]
    t1_1_1["P1-M01-T001"]
    t0_3_2 --> t1_1_1
```

## Review outside the script

Preview the changed pages and diagrams in a GitHub-compatible renderer. Follow the reading path from the [README](../../README.md) and [agent procedure](../../AGENTS.md), compare public claims with evidence and inspect the staged diff for private information. Review source availability, terms and release metadata again when acting on a decision.

The checker handles this repository's Markdown conventions. Review raw HTML beyond comments, reference-style or multiline links, nested destinations, complex heading syntax, external URLs, diagram rendering, YAML validity and the scientific accuracy of a claim separately. A passing run does not certify any application behavior, device support or publishing rights.
