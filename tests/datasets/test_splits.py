from collections import Counter
from dataclasses import replace
from hashlib import sha256
from random import Random

import pytest

from synapse.datasets.splits import Recording, counts, freeze, verify


def records(n):
    return [
        Recording(sha256(str(i).encode()).hexdigest(), f"m{i}", f"g{i}", False, True)
        for i in range(n)
    ]


def test_deterministic_pilot(tmp_path):
    source = records(6)
    source[5] = replace(source[5], match="m0", group="g0", inspected=True)
    source.append(replace(records(7)[6], group="g0"))
    plan = freeze(source, 17)
    assert plan.partition("g0") == "train"
    assert len(plan.groups[0].members) == 3
    assert Counter(g.partition for g in plan.groups) == {"train": 3, "validation": 1, "test": 1}
    for seed in range(10):
        Random(seed).shuffle(source)
        assert freeze([*source, source[1]], 17) == plan
    path = tmp_path / "split.json"
    path.write_bytes(plan.encode())
    assert verify(path.read_bytes(), plan.checksum, source, 17) == plan
    for payload, checksum in [(plan.encode()[:-1], plan.checksum), (plan.encode(), "0" * 64)]:
        with pytest.raises(ValueError, match="mismatch"):
            verify(payload, checksum, source, 17)


def test_rounding_and_disjointness():
    assert counts(6) == (4, 1, 1)
    assert counts(10) == (7, 2, 1)
    assert counts(20) == (14, 3, 3)
    for n in range(5, 101):
        a, b, c = counts(n)
        assert min(a, b, c) >= 1 and a + b + c == n
        plan = freeze(records(n), 2)
        assert len({a.group for a in plan.groups}) == n
        assert len({row.digest for g in plan.groups for row in g.members}) == n
        assert [
            sum(g.partition == x for g in plan.groups) for x in ("train", "validation", "test")
        ] == [a, b, c]


def test_ambiguous_or_inspected_cohort():
    rows = records(5)
    for extra in (
        replace(rows[0], reviewed=False),
        replace(rows[0], match="m9"),
        replace(records(6)[5], match="m0"),
        replace(rows[0], digest="bad"),
    ):
        with pytest.raises(ValueError):
            freeze([*rows, extra], 1)
    with pytest.raises(ValueError, match="five"):
        freeze(rows[:4] * 2, 2)
    with pytest.raises(ValueError, match="untouched"):
        freeze(rows + [replace(r, inspected=True) for r in rows[:4]], 2)


def test_preserve_expand_and_retire():
    v1 = freeze(records(5), 11)
    v2 = freeze(records(10), 11, previous=v1)
    assert v2.parent == v1.checksum and all(v2.partition(g.group) == g.partition for g in v1.groups)
    test = next(g.group for g in v1.groups if g.partition == "test")
    v3 = freeze(records(11), 11, previous=v2, retire=[test])
    assert v3.retired[0].group == test
    with pytest.raises(ValueError, match="outside"):
        v3.partition(test)
    with pytest.raises(ValueError, match="membership"):
        freeze(records(9), 11, previous=v2)
    with pytest.raises(ValueError, match="seed"):
        freeze(records(10), 12, previous=v2)
    with pytest.raises(ValueError, match="retire"):
        freeze(
            [*records(10), replace(records(11)[10], inspected=True, group=test)], 11, previous=v2
        )
    assert freeze(records(12), 11, previous=v3).retired == v3.retired
    inspected = [replace(r, inspected=r.group == test) for r in records(11)]
    with pytest.raises(ValueError, match="retire"):
        freeze(inspected, 11, previous=v2)
    assert freeze(inspected, 11, previous=v2, retire=[test]).retired[0].members[0].inspected
