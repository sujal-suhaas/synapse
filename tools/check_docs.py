"""Check SYNAPSE documentation locally, without Git, network access or dependencies."""

from __future__ import annotations

import posixpath
import re
import sys
from dataclasses import dataclass, field
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from urllib.parse import unquote

PLAN = "IMPLEMENTATION_PLAN.md"
INDEX = "specs/README.md"
BRIEF = "MASTER_PROMPT.md"
PUBLIC_TREES = {"docs", ".github", "specs", "tools", "scripts", "src", "tests", "configs", "frontend"}
ISSUE_CONFIGS = {".github/ISSUE_TEMPLATE/config.yml", ".github/ISSUE_TEMPLATE/config.yaml"}
REQUIRED = {
    PLAN, INDEX, BRIEF, "AGENTS.md", "state.md", "README.md", "ROADMAP.md",
    "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
    ".gitattributes", ".gitignore", ".github/PULL_REQUEST_TEMPLATE.md",
    "docs/architecture/boundaries.md", "docs/architecture/command-center.md",
    "docs/architecture/data-model.md", "docs/api/contracts.md", "docs/diagrams/README.md",
    "docs/decisions/README.md", "docs/research/README.md", "docs/devlogs/README.md",
    "docs/experiments/README.md", "docs/experiments/TEMPLATE.md", "docs/benchmarks/README.md",
}
STATUSES = {
    "NOT_STARTED", "READY", "IN_PROGRESS", "BLOCKED",
    "PAUSED", "TESTING", "COMPLETED", "DEFERRED",
}
FIELDS = {
    "Status", "Depends on", "Specifications", "Deliverables", "Effort",
    "Steps", "Accept", "Verify", "Document",
}
PHASE = r"P(?:0|[1-9][0-9]*)"
MILESTONE = rf"{PHASE}-M[0-9]{{2}}"
TASK = rf"{MILESTONE}-T[0-9]{{3}}"
TASK_NODE = r"t[0-9]+_[0-9]+_[0-9]+"
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")
LINK_START = re.compile(r"(?<!\\)\[[^\]\n]*\]\(")
LINK = re.compile(
    LINK_START.pattern + r'\s*(<[^>\n]*>|(?:[^\s()]|\([^\s()]*\))*)'
    r"""(?:\s+(?:"[^"\n]*"|'[^'\n]*'))?\s*\)"""
)
SPEC = re.compile(r"specs/([0-9]{2})-[a-z0-9-]+\.md")


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    documents: int = 0
    links: int = 0
    specs: int = 0
    milestones: int = 0
    tasks: int = 0
    edges: int = 0

    def error(self, location: str, message: str) -> None:
        self.errors.append(f"{location}: {message}")


def inventory(root: Path) -> set[str]:
    """Keep actual case even on Windows. Do not walk private data or follow links."""
    names = {"."}
    pending = [root]
    while pending:
        folder = pending.pop()
        for path in folder.iterdir():
            if path.is_symlink() or path.is_junction():
                continue
            name = path.relative_to(root).as_posix()
            if folder == root / "configs" and name != "configs/hardware":
                continue
            if folder == root / "frontend" and path.name in {"dist", "node_modules", ".vite", "coverage"}:
                continue
            names.add(name)
            if folder == root and name not in PUBLIC_TREES:
                continue
            if path.is_dir() and path.name not in {"node_modules", "__pycache__", ".git", ".venv"}:
                pending.append(path)
    return names


def mask_inline_code(text: str) -> str:
    """Hide single-line code spans without shifting offsets."""
    return INLINE_CODE.sub(lambda match: " " * len(match[0]), text)


def split_markdown(source: str, text: str, report: Report) -> tuple[str, list[str]]:
    """Blank comments and fenced examples, preserving line numbers and Mermaid text."""
    lines = text.splitlines()
    diagrams = []
    fence = ""
    mermaid = False
    body: list[str] = []
    comment = 0
    for i, line in enumerate(lines):
        if fence:
            lines[i] = ""
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                if mermaid:
                    diagrams.append("\n".join(body))
                fence = ""
            else:
                body.append(line)
        elif not comment and (match := re.match(r"^ {0,3}(`{3,}|~{3,})(.*)", line)):
            fence = match[1]
            mermaid = match[2].strip() == "mermaid"
            body = []
            start = i + 1
            lines[i] = ""
        elif comment or "<!--" in line:
            if comment:
                _, closed, line = line.partition("-->")
                if not closed:
                    lines[i] = ""
                    continue
                comment = 0
            while (opening := mask_inline_code(line).find("<!--")) >= 0:
                _, closed, tail = line[opening + 4:].partition("-->")
                line = line[:opening] + " " + tail
                if not closed:
                    comment = i + 1
                    break
            lines[i] = line
    if fence:
        report.error(f"{source}:{start}", "unclosed code fence")
    if comment:
        report.error(f"{source}:{comment}", "unclosed HTML comment")
    return "\n".join(lines), diagrams


def heading_ids(text: str) -> set[str]:
    ids = set()
    for title in re.findall(r"^ {0,3}#{1,6}[ \t]+(.+)$", text, re.MULTILINE):
        title = re.sub(r"[ \t]+#+[ \t]*$", "", title)
        title = LINK.sub(lambda match: match[0].split("](")[0].lstrip("["), title)
        base = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        slug = base
        index = 0
        while slug in ids:
            index += 1
            slug = f"{base}-{index}"
        ids.add(slug)
    return ids


def check_links(docs: dict[str, str], names: set[str], report: Report) -> None:
    anchors = {path: heading_ids(body) for path, body in docs.items()}
    for source, body in docs.items():
        for number, line in enumerate(body.splitlines(), 1):
            location = f"{source}:{number}"
            line = mask_inline_code(line)
            for opener in LINK_START.finditer(line):
                match = LINK.match(line, opener.start())
                if not match:
                    # Nested destinations and rich link labels need a Markdown renderer.
                    if "(" not in line[opener.end():].partition(")")[0]:
                        report.error(
                            location, "malformed inline link (check spaces and closing parentheses)"
                        )
                    continue
                url = match[1].strip("<>")
                if url.lower().startswith(("https://", "http://", "mailto:")):
                    continue
                report.links += 1
                target, _, fragment = url.partition("#")
                path = unquote(target.partition("?")[0])
                joined = posixpath.join(posixpath.dirname(source), path) if path else source
                full = posixpath.normpath(joined)
                unsafe = path.startswith("/") or "\\" in path or ":" in path
                if not url or unsafe or full.split("/")[0] == "..":
                    report.error(location, f"expected a relative repository link, got {url!r}")
                elif full not in names:
                    report.error(location, f"missing or wrongly cased target {url!r}")
                elif fragment and full in anchors and unquote(fragment) not in anchors[full]:
                    report.error(location, f"unknown heading in {url!r}")


def check_specs(docs: dict[str, str], report: Report) -> None:
    index = mask_inline_code(docs.get(INDEX, ""))
    listings = [
        match[0] for match in LINK.finditer(index)
        if not match.start() or index[match.start() - 1] != "!"
    ]
    seen: set[str] = set()
    for path, body in docs.items():
        match = SPEC.fullmatch(path)
        if not match:
            continue
        number = match[1]
        if number in seen:
            report.error(path, f"duplicate specification number {number}")
        seen.add(number)
        title = body.partition("\n")[0]
        if not title.startswith(f"# {number} · ") or not body[len(title):].strip():
            report.error(path, "expected a matching numbered title and body")
        listing = f"[{title[2:]}]({posixpath.basename(path)})"
        if listings.count(listing) != 1:
            report.error(INDEX, f"expected one entry matching the title and filename of {path}")
    for number in sorted({f"{n:02}" for n in range(36)} - seen):
        report.error(INDEX, f"missing specification {number}")
    report.specs = len(seen)


def read_task(task: str, body: str, report: Report) -> tuple[str, set[str]]:
    location = f"{PLAN} {task}"
    if not body.strip() or body.lstrip().startswith("- **"):
        report.error(location, "missing objective")
    fields = {}
    for label, value in re.findall(r"^- \*\*([^*\n]+)\*\*(.*)$", body, re.MULTILINE):
        if label in fields:
            report.error(location, f"duplicate field {label}")
        fields[label] = value.strip()
    for label in sorted(FIELDS):
        if not fields.get(label):
            report.error(location, f"missing field {label}")
    status = fields.get("Status", "")
    if status not in STATUSES:
        report.error(location, f"invalid status {status!r}")
    effort = fields.get("Effort", "")
    if not re.fullmatch(r"(?:XS|S|M|L|XL) · \*\*Resources\*\* [DCWGRFVO](?: [DCWGRFVO])*", effort):
        report.error(location, "invalid effort or resources")
    for ref in fields.get("Specifications", "").split(", "):
        if not re.fullmatch(r"\[([0-9]{2})\]\(specs/\1-[a-z0-9-]+\.md\)", ref):
            report.error(location, f"invalid specification reference {ref!r}")
    raw = fields.get("Depends on", "")
    deps = [] if raw == "None" else [part.strip() for part in raw.split(",")]
    if len(set(deps)) != len(deps):
        report.error(location, "duplicate dependency")
    return status, set(deps)


def check_graph(diagrams: list[str], deps: dict[str, set[str]], report: Report) -> None:
    """Compare task IDs and direct edges, including dependencies across chart boundaries."""
    edges: set[tuple[str, str]] = set()
    labels: set[str] = set()
    for number, diagram in enumerate(diagrams, 1):
        lines = [
            line.strip() for line in diagram.splitlines()
            if line.strip() and not line.lstrip().startswith("%%")
        ]
        if not any(re.search(rf"\b{TASK_NODE}\b", line) for line in lines):
            continue
        location = f"{PLAN} diagram {number}"
        if not re.fullmatch(r"flowchart\s+(?:LR|RL|TD|TB|BT)", lines[0]):
            report.error(location, f"invalid task chart header {lines[0]!r}")
        nodes = {}
        connections = []
        for line in lines[1:]:
            if edge := re.fullmatch(rf"({TASK_NODE})\s*-->\s*({TASK_NODE})", line):
                connections.append(edge.groups())
                continue
            node = re.fullmatch(rf'({TASK_NODE})\["([^"]+)"\]', line)
            if not node:
                report.error(location, f"unsupported task chart line {line!r}")
                continue
            key, label = node.groups()
            canonical = "t" + "_".join(n.lstrip("0") or "0" for n in re.findall(r"\d+", label))
            if key != canonical or key in nodes or label not in deps:
                report.error(location, f"invalid graph node {key} for {label}")
            nodes[key] = label
            labels.add(label)
        for start, end in connections:
            if start not in nodes or end not in nodes:
                report.error(location, f"undeclared graph endpoint in {start} --> {end}")
                continue
            pair = nodes[start], nodes[end]
            if pair in edges:
                report.error(location, f"duplicate graph edge {pair}")
            edges.add(pair)
    for task in sorted(set(deps) - labels):
        report.error(PLAN, f"missing graph node {task}")
    expected = {(parent, task) for task, parents in deps.items() for parent in parents}
    for start, end in sorted(expected ^ edges):
        kind = "missing" if (start, end) in expected else "unexpected"
        report.error(PLAN, f"{kind} graph edge {start} --> {end}")
    report.edges = len(expected)


def check_plan(text: str, diagrams: list[str], report: Report) -> set[str]:
    phases: set[str] = set()
    milestones: set[str] = set()
    deps: dict[str, set[str]] = {}
    statuses: dict[str, str] = {}
    phase = milestone = ""
    headings = list(re.finditer(r"^(#{2,4}) (.+)$", text, re.MULTILINE))
    for i, heading in enumerate(headings):
        level = len(heading[1])
        key, _, title = heading[2].partition(" · ")
        if level == 2 and not re.fullmatch(PHASE, key):
            phase = milestone = ""
            continue
        if not phase and level == 3 and not re.fullmatch(MILESTONE, key):
            continue  # The dependency charts have their own subheadings.
        if not re.fullmatch({2: PHASE, 3: MILESTONE, 4: TASK}[level], key) or not title.strip():
            report.error(PLAN, f"malformed heading {heading[2]!r}")
            continue
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        body = text[heading.end():end]
        if level == 2:
            if key in phases or not re.search(r"^\*\*Epic\*\* · \S", body, re.MULTILINE):
                report.error(PLAN, f"duplicate phase or missing epic {key}")
            phase, milestone = key, ""
            phases.add(key)
        elif level == 3:
            if key in milestones or key.split("-")[0] != phase:
                report.error(PLAN, f"duplicate or misplaced milestone {key}")
            milestone = key
            milestones.add(key)
        else:
            if key in deps or key.rsplit("-", 1)[0] != milestone:
                report.error(PLAN, f"duplicate or misplaced task {key}")
            statuses[key], deps[key] = read_task(key, body, report)

    for key in sorted({f"P{n}" for n in range(16)} - phases):
        report.error(PLAN, f"missing phase {key}")
    for phase in sorted(phases - {m.split("-")[0] for m in milestones}):
        report.error(PLAN, f"no milestones for {phase}")
    for milestone in sorted(milestones - {task.rsplit("-", 1)[0] for task in deps}):
        report.error(PLAN, f"no tasks for {milestone}")
    for task, parents in deps.items():
        for parent in sorted(parents):
            if parent not in deps:
                report.error(PLAN, f"{task} has unknown dependency {parent!r}")
            elif statuses[task] in {"READY", "COMPLETED"} and statuses[parent] != "COMPLETED":
                report.error(PLAN, f"{task} requires completed dependency {parent}")
    try:
        TopologicalSorter(deps).prepare()
    except CycleError as error:
        report.error(PLAN, "dependency cycle " + " --> ".join(error.args[1]))
    check_graph(diagrams, deps, report)
    report.milestones = len(milestones)
    report.tasks = len(deps)
    return set(deps)


def audit(root: Path) -> Report:
    report = Report()
    names = inventory(root)
    for name in sorted(REQUIRED):
        if name not in names or not (root / name).is_file():
            report.error(name, "required file missing")
    for folder in (".github/ISSUE_TEMPLATE", ".github/workflows"):
        if not any(
            posixpath.dirname(name) == folder
            and name.endswith((".yml", ".yaml"))
            and name not in ISSUE_CONFIGS
            and (root / name).is_file()
            for name in names
        ):
            report.error(folder + "/", "missing YAML file")
    docs = {}
    diagrams = []
    for name in sorted(names):
        if name == BRIEF or not name.lower().endswith(".md") or not (root / name).is_file():
            continue
        try:
            raw = (root / name).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            report.error(name, f"cannot read UTF-8 ({type(error).__name__})")
            continue
        if not raw.strip():
            report.error(name, "empty document")
        docs[name], blocks = split_markdown(name, raw, report)
        if name == PLAN:
            diagrams = blocks
    report.documents = len(docs)
    if re.findall(r"^## ([A-K])\b", docs.get("state.md", ""), re.MULTILINE) != list("ABCDEFGHIJK"):
        report.error("state.md", "expected sections A through K in order")
    check_links(docs, names, report)
    check_specs(docs, report)
    tasks = check_plan(docs.get(PLAN, ""), diagrams, report)
    for name, body in docs.items():
        references = set(re.findall(rf"\b{TASK}\b", mask_inline_code(body)))
        for unknown in sorted(references - tasks):
            report.error(name, f"unknown task reference {unknown}")
    return report


def main() -> int:
    report = audit(Path(__file__).resolve().parents[1])
    for problem in report.errors:
        print(problem, file=sys.stderr)
    print(
        f"Checked {report.documents} documents, {report.links} local links, "
        f"{report.specs} specifications, {report.milestones} milestones, "
        f"{report.tasks} tasks and {report.edges} dependencies. "
        f"{len(report.errors)} errors."
    )
    return int(bool(report.errors))


if __name__ == "__main__":
    sys.exit(main())
