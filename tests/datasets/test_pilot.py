from pathlib import Path
from unittest.mock import patch

import pytest

from scripts import build_pilot
from synapse.acquisition.rights.ledger import Grant
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.datasets.review import replay, summary
from synapse.datasets.splits import Recording, freeze
from synapse.storage.catalog import Catalog
from tests.api.test_service import service


def test_pilot_is_private_and_optional(tmp_path: Path):
    with service(tmp_path) as client:
        client.call("/pilot", expected=401)
        client.call("/pilot/replay", expected=401)
        client.call("/pilot/forecast", expected=401)
        client.pair()
        assert client.call("/pilot") is None
        assert client.call("/pilot/replay") is None
        assert client.call("/pilot/forecast") is None


def test_verify_refuses_corrupt_shard(tmp_path: Path):
    f = tmp_path / "rows"
    f.write_bytes(b"record")
    meta = inventory(tmp_path, ("rows",))
    verify_inventory(tmp_path, ("rows",), meta)
    f.write_bytes(b"damaged")
    with pytest.raises(ValueError, match="artifact mismatch"):
        verify_inventory(tmp_path, ("rows",), meta)
    assert f.read_bytes() == b"damaged"


def test_interrupt_resume_verify_and_revocation(tmp_path: Path):
    # Stand-in readers, real reservations, checksums and filesystem publication.
    from shutil import copyfile

    from synapse.core.resources import Profile

    book = Catalog(tmp_path, Profile.load(Path("configs/hardware/laptop.json")))
    book.initialize()
    for name in [
        *(f"scripts/datasets/{s}.py" for s in build_pilot.STAGES),
        "src/synapse/features/motion.py",
        "src/synapse/datasets/windows/index.py",
        "src/synapse/parsing/audit.py",
        "configs/parsers/awpy.txt",
        "configs/parsers/demoparser2.txt",
    ]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(name, target)
    cohort = []
    assignments = []
    for i in range(5):
        path = tmp_path / f"demo{i}"
        path.write_bytes(bytes([i]))
        g = {"group": f"g{i}", "demo": "d", "source": "s", "inspected": i == 0}
        cohort.append((g, Grant("s", "scope", "analysis", "a", "b"), path, checksum(path), 10680))
        assignments.append(Recording(checksum(path), f"m{i}", f"g{i}", i == 0, True))
    plan = freeze(assignments, 17)
    calls = []

    def run(book, stage, cwd, *args):
        if stage == "compile_rows":
            calls.append(args[0])
            if len(calls) == 2:
                raise RuntimeError("interrupted")
            for f in build_pilot.FILES:
                (cwd / f).write_bytes(b"test")
            (cwd / "quality.json").write_bytes(
                encode(
                    dict(
                        observations=500, anchors=400, labels=300, excluded={}, rounds=1, segments=5
                    )
                )
            )
        if stage == "validate":
            (cwd / "transform.json").write_bytes(
                encode({"train": [g.group for g in plan.groups if g.partition == "train"]})
            )

    with (
        patch.object(build_pilot, "resolve", return_value=(cohort, plan)),
        patch.object(build_pilot, "authorize") as grant,
        patch.object(build_pilot, "run", side_effect=run),
    ):
        with pytest.raises(RuntimeError):
            build_pilot.publish(book, {})
        base = tmp_path / "datasets/private-pilots"
        assert not list(base.glob("*/manifest.json"))
        build_pilot.publish(book, {})
        assert len(calls) == 6 and calls.count(str(cohort[0][2])) == 1
        final = build_pilot.publish(book, {}, True)
        private = tmp_path / "configs/private"
        private.mkdir()
        config = private / "pilot.json"
        assert summary(book) is None
        build_pilot.select_version(config, final)
        with patch("synapse.datasets.review.authorize") as review:
            report = summary(book)
            assert report and report.labels == 1500 and report.train == 3
            assert review.call_count == 5
            import hashlib
            import json

            from synapse.storage.files import directory

            clips = directory(tmp_path, "datasets", "private-previews")
            pointer = private / "pilot-preview.txt"
            manifest = json.loads((final / "manifest.json").read_bytes())
            for key in ["g0", next(g.group for g in plan.groups if g.partition == "test")]:
                data = encode(
                    dict(
                        version=final.name,
                        group=key,
                        receipt=manifest["groups"][key],
                        data=dict(ticks=32, tracks=[[[1, 2, 3, 45]] * 8] * 2, deaths=[12]),
                    )
                )
                digest = hashlib.sha256(data).hexdigest()
                (clips / (digest + ".json")).write_bytes(data)
                pointer.write_text(digest)
                if key == "g0":
                    view = replay(book)
                    assert view and view.kind == "training" and view.deaths_us == [187500]
                    review.side_effect = Fault("permission_withdrawn", 403)
                    assert replay(book) is None
                    review.side_effect = None
                else:
                    assert replay(book) is None
            review.side_effect = Fault("permission_withdrawn", 403)
            assert summary(book) is None
        pointer = private / "pilot-version.txt"
        pointer.write_text("invalid")
        with pytest.raises(ValueError):
            build_pilot.select_version(config, final)
        assert summary(book) is None
        grant.side_effect = Fault("permission_withdrawn", 403)
        with pytest.raises(Fault):
            build_pilot.publish(book, {}, True)
        grant.side_effect = None
        shard = next(base.glob("*/g1/labels.parquet"))
        shard.write_bytes(b"corrupt")
        with pytest.raises(ValueError):
            build_pilot.publish(book, {}, True)
        assert shard.read_bytes() == b"corrupt"
