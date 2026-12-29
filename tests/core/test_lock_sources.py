"""Check the source policy against the complete lock and adversarial mutations."""

import tomllib
from pathlib import Path

import pytest

from tools.check_lock import review_sources


def test_actual_lock() -> None:
    review_sources(tomllib.loads(Path("uv.lock").read_text(encoding="utf-8")))


@pytest.mark.parametrize("case", ["hash", "index", "alternate_host", "missing_wheel", "build"])
def test_reject_source_changes(case: str) -> None:
    lock = tomllib.loads(Path("uv.lock").read_text(encoding="utf-8"))
    package = next(p for p in lock["package"] if p["name"] == "torch")
    match case:
        case "hash":
            del package["wheels"][0]["hash"]
        case "index":
            package["source"] = {"registry": "https://example.invalid"}
        case "alternate_host":
            package["wheels"][0]["url"] = "https://download.pytorch.org.example.invalid/pkg"
        case "missing_wheel":
            package["wheels"] = [w for w in package["wheels"] if "win_amd64" not in w["url"]]
        case "build":
            package["version"] = "unreviewed"
    with pytest.raises(ValueError):
        review_sources(lock)
