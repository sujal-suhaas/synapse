"""Inspect committed or staged blobs, independent of the local private workspace."""

import argparse
import re
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ROOTS = {".github", "configs", "docs", "frontend", "scripts", "specs", "src", "tests", "tools"}
DOTFILES = {".gitattributes", ".gitignore", ".node-version", ".python-version"}
TEXT = {".md", ".py", ".toml", ".tsx", ".ts", ".css", ".html", ".mjs", ".js", ".ps1", ".yml"}
SPECIAL = {
    "uv.lock",
    "scripts/uv-bootstrap.txt",
    "configs/parsers/awpy.txt",
    "configs/parsers/demoparser2.txt",
    "frontend/package.json",
    "frontend/package-lock.json",
    "frontend/tsconfig.json",
    "frontend/biome.json",
    "docs/api/v1.json",
    "frontend/public/mark.svg",
    "docs/benchmarks/console-latency.svg",
    "docs/benchmarks/throughput.svg",
}
FORBIDDEN = {
    "private",
    "checkpoints",
    "recordings",
    "dist",
    "node_modules",
    "__pycache__",
    ".runtime",
}
SENSITIVE = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}|[A-Za-z]:[\\/]Users[\\/][^<>\s\\/]{2,}[\\/]",
    re.IGNORECASE,
)


def allowed(name: str) -> bool:
    path = PurePosixPath(name)
    if (
        not name
        or str(path) != name
        or path.is_absolute()
        or "\\" in name
        or ":" in name
        or ".." in path.parts
    ):
        return False
    if len(path.parts) == 1:
        return name in DOTFILES | {"uv.lock", "pyproject.toml"} or path.suffix == ".md"
    if name == "src/synapse/storage/checkpoints/__init__.py":
        return True
    if path.parts[0] not in ROOTS or FORBIDDEN.intersection(p.casefold() for p in path.parts):
        return False
    if path.name in DOTFILES or name in SPECIAL:
        return True
    if path.parts[0] == "configs":
        return (
            len(path.parts) == 3
            and path.suffix == ".json"
            and path.parts[1]
            in {
                "datasets",
                "evaluation",
                "hardware",
                "models",
                "reinforcement",
                "simulation",
                "training",
            }
        )
    return path.suffix in TEXT


def audit(name: str, mode: str, data: bytes) -> None:
    if mode != "100644" or not allowed(name) or len(data) > 1_048_576:
        raise ValueError("unreviewed type, mode, location or size")
    text = data.decode("utf-8")
    if (
        "\x00" in text
        or SENSITIVE.search(text)
        or text.startswith("version https://git-lfs.github.com/")
    ):
        raise ValueError("sensitive marker, binary or external pointer")


def git(*args: str, stdin: bytes = b"") -> bytes:
    return subprocess.run(
        ["git", *args], input=stdin, stdout=subprocess.PIPE, check=True, cwd=ROOT
    ).stdout


def inspect(tree: str) -> int:
    records = git("ls-tree", "-rz", tree).split(b"\0")[:-1]
    files = []
    for record in records:
        header, raw = record.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split()
        name = raw.decode("utf-8")
        if kind != "blob" or mode != "100644" or not allowed(name):
            raise ValueError("unreviewed tracked path or mode. Review the tree locally.")
        files.append((name, mode, oid))
    if not files or len({name.casefold() for name, _, _ in files}) != len(files):
        raise ValueError("empty tree or case collision")
    request = "".join(oid + "\n" for _, _, oid in files).encode("ascii")
    sizes = [
        int(s) for s in git("cat-file", "--batch-check=%(objectsize)", stdin=request).splitlines()
    ]
    if max(sizes) > 1_048_576 or sum(sizes) > 32 * 1024**2:
        raise ValueError("review source size before reading")
    raw = git("cat-file", "--batch", stdin=request)
    pos = 0
    for number, ((name, mode, oid), size) in enumerate(zip(files, sizes, strict=True), 1):
        end = raw.index(b"\n", pos)
        if raw[pos:end] != f"{oid} blob {size}".encode():
            raise ValueError("blob order changed")
        pos = end + 1
        try:
            audit(name, mode, raw[pos : pos + size])
        except ValueError:
            raise ValueError(f"review tracked entry {number} locally") from None
        pos += size + 1
    if pos != len(raw):
        raise ValueError("incomplete tree")
    return len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--staged", action="store_true")
    args = parser.parse_args()
    tree = (git("write-tree") if args.staged else git("rev-parse", "HEAD^{tree}")).decode().strip()
    print("Checked", inspect(tree), "tracked text files in tree", tree)
