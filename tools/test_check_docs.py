"""Offline regression tests using synthetic documentation only."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import check_docs as checks


def example_plan(count: int = 16) -> str:
    """One task per phase in a chain. Include an unrelated architecture chart."""
    graph = ["```mermaid", "flowchart LR"]
    sections = []
    for phase in range(count):
        node = f"t{phase}_1_1"
        task = f"P{phase}-M01-T001"
        graph.append(f'    {node}["{task}"]')
        parent = f"P{phase - 1}-M01-T001" if phase else "None"
        if phase:
            graph.append(f"    t{phase - 1}_1_1 --> {node}")
        sections.append(f"""
## P{phase} · Test
**Epic** · Verify a document.
### P{phase}-M01 · First milestone
#### {task} · Review
Read a source file.
- **Status** COMPLETED
- **Depends on** {parent}
- **Specifications** [00](specs/00-sample.md)
- **Deliverables** Example
- **Effort** XS · **Resources** D
- **Steps** Read.
- **Accept** All links resolve.
- **Verify** Check.
- **Document** Report.
""")
    graph.extend(["```", "```mermaid", "flowchart LR", "    A --> B", "```"])
    return "\n".join(graph + sections)


class PlanChecks(unittest.TestCase):
    def check(self, plan: str) -> checks.Report:
        result = checks.Report()
        prose, diagrams = checks.split_markdown(checks.PLAN, plan, result)
        checks.check_plan(prose, diagrams, result)
        return result

    def test_future_phases_allowed(self) -> None:
        result = self.check(example_plan(17))
        self.assertEqual([], result.errors)
        self.assertEqual((17, 17, 16), (result.milestones, result.tasks, result.edges))

    def test_bad_plan_structure(self) -> None:
        mutations = [
            ("**Epic** · Verify a document.", "", "missing epic"),
            ("### P0-M01", "### P3-M01", "misplaced milestone"),
            ("#### P0-M01-T001", "#### P0-M01-T1", "malformed heading"),
            ("#### P1-M01-T001", "#### P0-M01-T001", "duplicate or misplaced task"),
            ("Read a source file.", "", "missing objective"),
            ("- **Verify** Check.", "", "missing field Verify"),
            ("- **Steps** Read.", "- **Verify** Once more.", "duplicate field Verify"),
            ("**Status** COMPLETED", "**Status** DONE", "invalid status"),
            ("**Status** COMPLETED", "**Status** BLOCKED", "requires completed dependency"),
            ("**Resources** D", "**Resources**", "invalid effort or resources"),
            ("[00](specs/", "[01](specs/", "invalid specification reference"),
            ("**Depends on** None", "**Depends on** P8-M01-T099", "unknown dependency"),
            ("**Depends on** None", "**Depends on** P0-M01-T001", "dependency cycle"),
            ("**Depends on** None", "**Depends on** P2-M01-T001", "dependency cycle"),
            (
                "**Depends on** None",
                "**Depends on** P9-M01-T001, P9-M01-T001",
                "duplicate dependency",
            ),
        ]
        for before, after, error in mutations:
            with self.subTest(error=error, change=after):
                report = self.check(example_plan().replace(before, after, 1))
                self.assertIn(error, "\n".join(report.errors))

    def test_required_phase(self) -> None:
        self.assertIn("missing phase P15", "\n".join(self.check(example_plan(15)).errors))

    def test_edges_can_cross_chart_boundaries(self) -> None:
        edge = "t0_1_1 --> t1_1_1"
        diagram = f"""
```mermaid
flowchart LR
    t0_1_1["P0-M01-T001"]
    t1_1_1["P1-M01-T001"]
    {edge}
```
"""
        self.assertEqual([], self.check(diagram + example_plan().replace(edge, "")).errors)
        duplicate = self.check(diagram + example_plan())
        self.assertIn("duplicate graph edge", "\n".join(duplicate.errors))

    def test_all_planning_statuses(self) -> None:
        for status in checks.STATUSES:
            with self.subTest(status=status):
                plan = example_plan().replace("**Status** COMPLETED", "**Status** TESTING")
                candidate = plan.replace("**Status** TESTING", f"**Status** {status}", 1)
                self.assertEqual([], self.check(candidate).errors)

    def test_graph_parity(self) -> None:
        edge = "t0_1_1 --> t1_1_1"
        mutations = [
            ("flowchart LR", "flowchatt LR", "invalid task chart header"),
            (edge, f"{edge}\n    t1_1_1 ==> t0_1_1", "unsupported task chart line"),
            (edge, f"{edge}\n    t1_1_1 -.-> t0_1_1", "unsupported task chart line"),
            (edge, "", "missing graph edge"),
            (edge, f"{edge}\n    t5_1_1 --> t0_1_1", "unexpected graph edge"),
            (edge, f"{edge}\n    {edge}", "duplicate graph edge"),
            (edge, "t100_1_1 --> t1_1_1", "undeclared graph endpoint"),
            ('t0_1_1["P0-M01-T001"]', 't0_1_1["P1-M01-T001"]', "invalid graph node"),
            ('t0_1_1["P0-M01-T001"]', "", "missing graph node"),
        ]
        for before, after, error in mutations:
            with self.subTest(error=error):
                report = self.check(example_plan().replace(before, after, 1))
                self.assertIn(error, "\n".join(report.errors))

    def test_graph_comments_and_unrelated_diagram(self) -> None:
        plan = example_plan().replace("flowchart LR", "flowchart TD\n%% t1_1_1 --> t0_1_1", 1)
        plan = plan.replace("A --> B", "A ==> B")
        self.assertEqual([], self.check(plan).errors)

    def test_commented_task_is_missing(self) -> None:
        plan = example_plan().replace("#### P0-M01-T001", "<!--\n#### P0-M01-T001", 1)
        plan = plan.replace("- **Document** Report.", "- **Document** Report.\n-->", 1)
        self.assertIn("no tasks for P0-M01", "\n".join(self.check(plan).errors))


class RepositoryChecks(unittest.TestCase):
    def setUp(self) -> None:
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in checks.REQUIRED:
            self.write(name, "# Document\n")
        self.write(".github/ISSUE_TEMPLATE/example.yml", "name: Example")
        self.write(".github/workflows/docs.yml", "name: Checks")
        self.write("state.md", "\n".join(f"## {key}. Section" for key in "ABCDEFGHIJK"))
        self.write(checks.PLAN, example_plan())
        index = []
        for number in range(36):
            title = f"{number:02} · Sample"
            filename = f"{number:02}-sample.md"
            self.write(f"specs/{filename}", f"# {title}\n\nA body.\n")
            index.append(f"[{title}]({filename})")
        self.write(checks.INDEX, "\n".join(index))

    def write(self, name: str, content: str) -> None:
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")

    def errors(self) -> str:
        return "\n".join(checks.audit(self.root).errors)

    def test_valid_links_and_exclusions(self) -> None:
        self.write("docs/test file.md", "# Useful title\n## Repeat\n## Repeat\n")
        self.write("README.md", """# Intro
[This page](#intro)
[Title](docs/test%20file.md#useful-title)
[Second occurrence](<docs/test file.md#repeat-1>)
[Source](https://example.invalid/not-fetched)
`[Example](nope.md)`
````text
```
[Example](missing.md)
````
""")
        self.write(checks.BRIEF, "[Preserved](whatever.md)")
        self.write("data/private.md", "[Ignored](whatever.md)")
        self.write("docs/nested/topic.md", "[Root](../../README.md#intro)")
        report = checks.audit(self.root)
        self.assertEqual([], report.errors)
        self.assertEqual(36, report.specs)
        self.assertEqual(36 + 16 + 4, report.links)

    def test_code_links_exclude_local_configuration(self) -> None:
        names = ("scripts/host/probe.ps1", "tests/host/check.ps1",
                 "src/synapse/core/cli.py", "configs/hardware/default.json", "frontend/src/main.tsx")
        for name in names:
            self.write(name, "fixture")
        self.write("README.md", "\n".join(f"[code]({name})" for name in names))
        self.write("configs/local/private.md", "[invalid](private-file.md)")
        self.write("configs/private/private.md", "[invalid](private-file.md)")
        self.write("frontend/dist/local.md", "[invalid](sensitive.md)")
        self.write("frontend/node_modules/example/README.md", "[invalid](vendor.md)")
        self.assertEqual("", self.errors())
        self.assertNotIn("configs/local", checks.inventory(self.root))
        self.assertNotIn("frontend/dist", checks.inventory(self.root))
        self.assertNotIn("frontend/node_modules", checks.inventory(self.root))
        self.write("README.md", "[code](scripts/HOST/probe.ps1)")
        self.assertIn("missing or wrongly cased", self.errors())

    def test_link_errors_with_location(self) -> None:
        self.write("docs/example.md", """# Guide
[Wrong case](../Readme.md)
![Missing image](missing.png)
[Bad heading](#missing)
[Escape](%2e%2e/%2e%2e/external.md)
""")
        errors = self.errors()
        messages = [
            "missing or wrongly cased", "missing or wrongly cased",
            "unknown heading", "expected a relative",
        ]
        for line, message in enumerate(messages, 2):
            self.assertIn(f"docs/example.md:{line}: {message}", errors)

    def test_visible_markdown_only(self) -> None:
        self.write("README.md", """  ## Guide ##
[Read](#guide)
<!--
```
[hidden](missing.md) P0-M01-T999
-->
`[code](missing.md)` and ``P0-M01-T998``
`<!--` [visible](missing.md) <!-- [hidden](gone.md) -->
""")
        errors = checks.audit(self.root).errors
        self.assertEqual(["README.md:8: missing or wrongly cased target 'missing.md'"], errors)

    def test_hidden_index_entry(self) -> None:
        entry = "[00 · Sample](00-sample.md)"
        index = (self.root / checks.INDEX).read_text(encoding="utf-8")
        for wrapped in [f"`{entry}`", f"<!-- {entry} -->", f"!{entry}", f"\\{entry}"]:
            with self.subTest(wrapped=wrapped):
                self.write(checks.INDEX, index.replace(entry, wrapped))
                self.assertIn("expected one entry matching the title", self.errors())

    def test_link_labels_titles_and_literal_code(self) -> None:
        self.write("docs/guide (one).md", "# Notes\n")
        self.write("README.md", """# Intro
[Guide](<docs/guide (one).md#notes> "Reader's notes")
``Use `[example](missing.md)` here`` [`Guide`](#intro)
~~~text
<!-- this is a literal opener
~~~
[Guide](docs/guide%20(one).md#notes)
""")
        report = checks.audit(self.root)
        self.assertEqual([], report.errors)
        self.assertEqual(36 + 16 + 3, report.links)

    def test_malformed_links_and_comments(self) -> None:
        self.write("docs/article.md", """[Wrong](two words.md)
[Unclosed](missing.md
<!-- Gone
""")
        errors = self.errors()
        for line in (1, 2):
            self.assertIn(f"docs/article.md:{line}: malformed inline link", errors)
        self.assertIn("docs/article.md:3: unclosed HTML comment", errors)

    def test_missing_issue_forms_and_workflows(self) -> None:
        (self.root / ".github/ISSUE_TEMPLATE/example.yml").unlink()
        self.write(".github/ISSUE_TEMPLATE/config.yml", "blank_issues_enabled: false")
        self.write(".github/ISSUE_TEMPLATE/config.yaml", "blank_issues_enabled: false")
        self.write(".github/ISSUE_TEMPLATE/archive/old.yml", "name: Archived")
        (self.root / ".github/workflows/docs.yml").unlink()
        (self.root / ".github/workflows/empty.yml").mkdir()
        self.write(".github/workflows/archive/old.yml", "name: Archived")
        self.write(".github/workflows/docs.YAML", "name: Wrong extension")
        errors = self.errors()
        self.assertIn(".github/ISSUE_TEMPLATE/: missing YAML file", errors)
        self.assertIn(".github/workflows/: missing YAML file", errors)
        self.write(".github/ISSUE_TEMPLATE/task.yaml", "name: Task")
        self.write(".github/workflows/checks.yaml", "name: Checks")
        self.assertEqual("", self.errors())

    def test_missing_doc_and_unknown_reference(self) -> None:
        (self.root / checks.BRIEF).unlink()
        self.write("state.md", "## A. Only one section\n\nP5-M02-T404")
        errors = self.errors()
        self.assertIn("required file missing", errors)
        self.assertIn("sections A through K", errors)
        self.assertIn("unknown task reference P5-M02-T404", errors)

    def test_corrupt_markdown(self) -> None:
        self.write("README.md", "# Intro\n\n~~~mermaid\nflowchart LR\n")
        (self.root / "AGENTS.md").write_bytes(b"\xff")
        errors = self.errors()
        self.assertIn("unclosed code fence", errors)
        self.assertIn("cannot read UTF-8", errors)

    def test_specification_structure_and_index(self) -> None:
        (self.root / "specs/01-sample.md").unlink()
        self.write("specs/02-other.md", "# 02 · Extra\n\nMore details.\n")
        self.write("specs/03-sample.md", "# 34 · Wrong\n\nContent.\n")
        self.write("specs/04-sample.md", "# 04 · Stale title\n\nContent.\n")
        errors = self.errors()
        self.assertIn("missing specification 01", errors)
        self.assertIn("duplicate specification number 02", errors)
        self.assertIn("specs/03-sample.md: expected a matching numbered title", errors)
        self.assertIn(
            "expected one entry matching the title and filename of specs/04-sample.md", errors
        )


if __name__ == "__main__":
    unittest.main()
