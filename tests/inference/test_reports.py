from itertools import product
from pathlib import Path
from shutil import copyfile

import pytest

import synapse.evaluation.inference as inference
from synapse.api.inference import inference_report
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum, encode, inventory


def test_integrity_and_decision(tmp_path, monkeypatch):
    assert inference_report(tmp_path) is None
    for name in inference.FILES:
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        copyfile(Path(name), dst)
    inference.protocol(tmp_path)
    base = tmp_path / "checkpoints/inference" / ("a" * 32)
    base.mkdir(parents=True)
    seal = tmp_path / "complete.json"
    seal.write_bytes(b"transfer")
    monkeypatch.setattr(inference, "latest", lambda root: root)
    manifest = dict(transfer=checksum(seal), files=inventory(tmp_path, inference.FILES))
    (base / "manifest.json").write_bytes(encode(manifest))
    assert inference_report(tmp_path) is None

    def save(folded=1.0, corrupt=False):
        rows = [
            dict(
                rate=rate,
                model=model,
                batch=batch,
                full_error=0.0,
                max_error=0.0,
                setup_us=4.0,
                reference_us=2.0,
                reference_p95_us=2.0,
                folded_us=folded,
                folded_p95_us=folded,
            )
            for rate, model, batch in product(inference.RATES, inference.MODELS, inference.BATCHES)
        ]
        timing = [[[2000] * 400, [int(folded * 1000)] * 400] for _ in rows]
        if corrupt:
            timing[-1][0] = [55] * 400
        (base / "report.json").write_bytes(
            encode(dict(rows=rows, windows=300, seconds=0.1, peak_bytes=1))
        )
        (base / "timings.json").write_bytes(encode(dict(nanoseconds=timing)))
        (base / "complete.json").write_bytes(encode(inventory(base, inference.OUTPUTS)))

    save()
    assert inference_report(tmp_path).retained
    save(2.0)
    assert not inference_report(tmp_path).retained
    save(2.0, True)
    with pytest.raises(Fault):
        inference_report(tmp_path)
    save()
    for f in (seal, base / "timings.json", tmp_path / inference.CONFIG):
        old = f.read_bytes()
        f.write_bytes(b"bad")
        with pytest.raises(Fault):
            inference_report(tmp_path)
        f.write_bytes(old)
        assert inference_report(tmp_path).retained
    monkeypatch.setattr(inference, "latest", lambda root: None)
    with pytest.raises(Fault):
        inference_report(tmp_path)
