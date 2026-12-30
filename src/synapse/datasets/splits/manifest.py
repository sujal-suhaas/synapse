"""Versioned canonical assignment. No raw names, files or outcomes enter the planner."""

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Literal

type Partition = Literal["train", "validation", "test"]
ORDER: tuple[Partition, ...] = ("train", "validation", "test")
VERSION = "reviewed-groups-v1"


@dataclass(frozen=True, slots=True)
class Recording:
    digest: str
    match: str
    group: str
    inspected: bool
    reviewed: bool


@dataclass(frozen=True, slots=True)
class Assignment:
    group: str
    partition: Partition
    members: tuple[Recording, ...]


@dataclass(frozen=True, slots=True)
class Plan:
    seed: int
    groups: tuple[Assignment, ...]
    retired: tuple[Assignment, ...]
    parent: str | None

    def encode(self) -> bytes:
        return json.dumps(
            {"algorithm": VERSION, **asdict(self)}, sort_keys=True, separators=(",", ":")
        ).encode("ascii")

    @property
    def checksum(self) -> str:
        return hashlib.sha256(self.encode()).hexdigest()

    def partition(self, group: str) -> Partition:
        for entry in self.groups:
            if entry.group == group:
                return entry.partition
        raise ValueError("group outside assignment")


def counts(size: int) -> tuple[int, int, int]:
    """Hamilton allocation with equal remainders resolved in ORDER."""
    if type(size) is not int or size < 5:
        raise ValueError("need five independent groups")
    if size == 5:
        return 3, 1, 1
    quotas = [size * w for w in (70, 15, 15)]
    result = [q // 100 for q in quotas]
    for i in sorted(range(3), key=lambda i: -(quotas[i] % 100))[: size - sum(result)]:
        result[i] += 1
    return result[0], result[1], result[2]


def _group(rows: Iterable[Recording]) -> dict[str, tuple[Recording, ...]]:
    matches: dict[str, str] = {}
    seen: dict[str, Recording] = {}
    for row in rows:
        if row.reviewed is not True or type(row.inspected) is not bool:
            raise ValueError("unresolved review")
        if not re.fullmatch("[0-9a-f]{64}", row.digest) or any(
            not re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", key) for key in (row.match, row.group)
        ):
            raise ValueError("invalid identity")
        if matches.setdefault(row.match, row.group) != row.group:
            raise ValueError("match crosses groups")
        prior = seen.get(row.digest)
        if prior:
            if (prior.match, prior.group) != (row.match, row.group):
                raise ValueError("content identity conflict")
            if prior.inspected:
                continue
        seen[row.digest] = row
    members: dict[str, list[Recording]] = {}
    for digest in sorted(seen):
        r = seen[digest]
        members.setdefault(r.group, []).append(r)
    return {key: tuple(members[key]) for key in sorted(members)}


def freeze(
    rows: Iterable[Recording],
    seed: int,
    *,
    previous: Plan | None = None,
    retire: Iterable[str] = (),
) -> Plan:
    """Use a complete reviewed inventory, including any retired groups, for every revision."""
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError("invalid seed")
    members = _group(rows)
    retired = {a.group: a for a in previous.retired} if previous else {}
    old = {a.group: a for a in previous.groups} if previous else {}
    if previous and seed != previous.seed:
        raise ValueError("seed changed")
    for key in retire:
        if key not in old or old[key].partition == "train":
            raise ValueError("retire an existing holdout")
        retired[key] = old[key]
    for a in (*old.values(), *retired.values()):
        current = {r.digest: r for r in members.get(a.group, ())}
        for prior in a.members:
            item = current.get(prior.digest)
            if (
                item is None
                or item.match != prior.match
                or (prior.inspected and not item.inspected)
            ):
                raise ValueError("prior membership changed")
    active = sorted(members.keys() - retired.keys())
    limits = dict(zip(ORDER, counts(len(active)), strict=True))
    fixed: dict[str, Partition] = {}
    for key in active:
        if key in old:
            fixed[key] = old[key].partition
        if any(r.inspected for r in members[key]):
            if fixed.get(key, "train") != "train":
                raise ValueError("retire inspected holdout")
            fixed[key] = "train"
    available = []
    for part in ORDER:
        need = limits[part] - sum(x == part for x in fixed.values())
        if need < 0:
            raise ValueError("insufficient untouched groups or fixed quota exceeded")
        available.extend([part] * need)

    def rank(key: str) -> tuple[bytes, str]:
        return hashlib.sha256(f"{VERSION}/{seed}/{key}".encode("ascii")).digest(), key

    free = sorted((key for key in active if key not in fixed), key=rank)
    fixed.update(zip(free, available, strict=True))
    groups = tuple(Assignment(k, fixed[k], members[k]) for k in active)
    history = tuple(Assignment(k, retired[k].partition, members[k]) for k in sorted(retired))
    return Plan(seed, groups, history, previous.checksum if previous else None)


def verify(
    payload: bytes,
    checksum: str,
    rows: Iterable[Recording],
    seed: int,
    *,
    previous: Plan | None = None,
    retire: Iterable[str] = (),
) -> Plan:
    """Rebuild from independent inputs. A self-consistent file alone is insufficient."""
    expected = freeze(rows, seed, previous=previous, retire=retire)
    if checksum != expected.checksum or payload != expected.encode():
        raise ValueError("assignment mismatch")
    return expected
