"""Project projections expose only approved headings, fixed issue codes and revision IDs."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path
from threading import Lock
from time import monotonic

from synapse.core.jobs.domain import Fault, Object, stamp
from synapse.core.resources import Refused
from synapse.storage.files import inspect_file

from .roadmap import TASKS

PLAN = "IMPLEMENTATION_PLAN.md"
LEDGER = "state.md"
ISSUES = ("K01", "K05", "K07", "K14")
KNOWN_REVISION = "a5958ac90ddb5411d6edad11ed331109396377ac"
STATUSES = {
    "NOT_STARTED",
    "READY",
    "IN_PROGRESS",
    "PAUSED",
    "TESTING",
    "BLOCKED",
    "DEFERRED",
    "COMPLETED",
}


def tasks(plan: str) -> list[Object]:
    headings = re.split(r"^#### ", plan, flags=re.M)[1:]
    if len(headings) != len(TASKS):
        return []
    result = []
    for (key, label), section in zip(TASKS.items(), headings, strict=True):
        heading, _, body = section.partition("\n")
        matches = re.findall(r"^- \*\*Status\*\* ([A-Z_]+)$", body, re.M)
        if heading != f"{key} · {label}" or len(matches) != 1 or matches[0] not in STATUSES:
            return []
        result.append({"id": key, "title": label, "status": matches[0]})
    return result


def document(path: Path) -> bytes | None:
    try:
        inspect_file(path, limit=512 * 1024)
        return path.read_bytes().replace(b"\r\n", b"\n")
    except (OSError, Refused, Fault):
        return None


def revisions(root: Path, files: dict[str, bytes | None]) -> tuple[list[str], str]:
    tool = shutil.which("git")
    if not tool or not (root / ".git").exists() or root in Path(tool).resolve().parents:
        return [], "unavailable"
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_OPTIONAL_LOCKS="0",
        GIT_TERMINAL_PROMPT="0",
        GIT_NO_LAZY_FETCH="1",
        GIT_NO_REPLACE_OBJECTS="1",
    )

    def read(*args: str) -> list[str]:
        data = subprocess.run(
            [tool, "--no-pager", *args],
            cwd=root,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=2,
        ).stdout
        return data.decode("ascii").splitlines()

    try:
        commits = read("log", "--max-count=6", "--no-show-signature", "--format=%H", "HEAD", "--")
        if (
            not commits
            or len(commits) > 6
            or not all(re.fullmatch("[a-f0-9]{40}", value) for value in commits)
        ):
            return [], "unavailable"
        tree = read("ls-tree", commits[0], "--", PLAN, LEDGER)
        for name, content in files.items():
            if content is None:
                return commits, "unavailable"
            # Match a normalized local document to Git's object identity.
            body = f"blob {len(content)}\0".encode() + content
            identity = hashlib.sha1(body, usedforsecurity=False).hexdigest()
            if f"100644 blob {identity}\t{name}" not in tree:
                return commits, "local_edits"
        return commits, "matched"
    except (subprocess.SubprocessError, OSError, UnicodeError):
        return [], "unavailable"


def projection(root: Path) -> Object:
    files = {name: document(root / name) for name in (PLAN, LEDGER)}
    commits, source = revisions(root, files)
    try:
        entries = tasks((files[PLAN] or b"").decode("utf8"))
    except UnicodeError:
        entries = []
    try:
        ledger = (files[LEDGER] or b"").decode("utf8")
    except UnicodeError:
        ledger = ""
    issue_ids = re.findall(r"^\| (K[0-9]{2,3}) · ", ledger, re.M)
    approved = [key for key in ISSUES if key in issue_ids]
    return {
        "schema": 1,
        "observed_at": stamp(),
        "revisions": commits,
        "last_verified": KNOWN_REVISION,
        "source": source,
        "tasks": entries,
        "issues": approved,
        "ledger_complete": set(issue_ids) == set(ISSUES) and len(issue_ids) == len(ISSUES),
    }


class Tracker:
    def __init__(self, root: Path):
        self.root = root
        self.lock = Lock()
        self.data: Object | None = None
        self.time = 0.0

    def snapshot(self) -> Object:
        with self.lock:
            if self.data is None or monotonic() - self.time >= 30:
                self.data = projection(self.root)
                self.time = monotonic()
            return self.data
