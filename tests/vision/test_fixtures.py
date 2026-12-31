from synapse.vision.fixture import build


def test_cold_splits():
    splits = build()
    assert splits == build()
    seen = set()
    for part, size in zip(("train", "validation", "test"), (384, 128, 128), strict=True):
        rows = splits[part]
        assert len(rows) == size and sum(r.label for r in rows) == size / 2
        families = {int(r.session.split("-")[1]) // 2 for r in rows}
        assert not seen.intersection(families)
        seen.update(families)
        for r in rows:
            assert len(r.pixels) == 14400
            assert int(r.pixels.index(max(r.pixels)) % 160 > 80) == r.label
