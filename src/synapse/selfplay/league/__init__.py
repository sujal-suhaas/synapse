"""A paired round robin. Ratings are descriptive and never promote a model."""

from collections import Counter
from collections.abc import Callable
from itertools import combinations
from math import dist, log2
from random import Random
from statistics import mean
from typing import Any, NamedTuple

from synapse.selfplay.duel import Frame, control, field, start, step
from synapse.selfplay.population import Frozen, digest

PAIRS = 50
NAMES = ("G1", "G2", "Sprinter", "Anchor", "Flanker")
type Data = dict[str, Any]
type Move = tuple[int, int]


class Match(NamedTuple):
    left: str
    right: str
    seed: int
    result: int
    cause: str
    moves: tuple[Move, ...]
    binding: str


def schedule() -> list[tuple[str, str, int]]:
    return [
        (left, r, seed)
        for a, b in combinations(NAMES, 2)
        for seed in range(700000, 700000 + PAIRS)
        for left, r in ((a, b), (b, a))
    ]


def play(left: Frozen, right: Frozen, seed: int) -> Match:
    cfg = field(seed)
    state = start(cfg)
    frames = [state]
    moves = []
    policies = (left, right)
    rng = Random(seed)
    while state.result is None:
        a, b = state.view(cfg, 0), state.view(cfg, 1)
        m, n = policies[0].choose(a, rng), policies[1].choose(b, rng)
        moves.append((m, n))
        state = step(cfg, state, (control(a, m), control(b, n)))
        frames.append(state)
    return Match(
        left.name, right.name, seed, state.result, state.cause, tuple(moves), seal(frames, moves)
    )


def seal(frames: list[Frame], moves: list[Move]) -> str:
    return digest([moves, [(f.actors, f.progress, f.result) for f in frames]])


def replay(match: Match) -> list[Frame]:
    cfg = field(match.seed)
    state = start(cfg)
    frames = [state]
    for m, n in match.moves:
        state = step(cfg, state, (control(state.view(cfg, 0), m), control(state.view(cfg, 1), n)))
        if dist(state.actors[0].pos, state.actors[1].pos) < 2 * cfg.radius - 1e-8:
            raise ValueError("overlap")
        frames.append(state)
    if state.result is None or (state.result, state.cause, seal(frames, list(match.moves))) != (
        match.result,
        match.cause,
        match.binding,
    ):
        raise ValueError("replay mismatch")
    return frames


def rate(a: float, b: float, score: float) -> tuple[float, float]:
    change = 16 * (score - 1 / (1 + 10 ** ((b - a) / 400)))
    return a + change, b - change


def bounds(pairs: list[float]) -> tuple[float, float]:
    if not pairs:
        raise ValueError("missing pairs")
    rng = Random(11)
    draws = sorted(sum(rng.choices(pairs, k=len(pairs))) / len(pairs) for _ in range(2000))
    return draws[49], draws[1949]


def cycles(scores: dict[tuple[str, str], float]) -> list[list[str]]:
    return [
        [a, b, c]
        for a, b in sorted(scores)
        for c in sorted({x for x, _ in scores})
        if a < min(b, c)
        and b != c
        and min(scores[a, b], scores.get((b, c), 0), scores.get((c, a), 0)) > 0.5
    ]


def ordered(matches: list[Match]) -> list[Match]:
    receipts: dict[tuple[str, str, int], Match] = {}
    for m in matches:
        k = m.left, m.right, m.seed
        if (
            receipts.setdefault(k, m) != m
            or type(m.result) is not int
            or m.result not in (-1, 0, 1)
        ):
            raise ValueError("conflicting receipt")
    plan = schedule()
    if set(receipts) != set(plan):
        raise ValueError("missing or unexpected draw")
    return [receipts[k] for k in plan]


def report(
    matches: list[Match], retention: dict[str, list[int]], check: Callable[[], None] | None = None
) -> Data:
    games = ordered(matches)
    ratings = {name: 1500.0 for name in NAMES}
    actions: dict[str, Counter[int]] = {name: Counter() for name in NAMES}
    lanes: dict[str, Counter[int]] = {name: Counter() for name in NAMES}
    capture = Counter[str]()
    for g in games:
        if check:
            check()
        frames = replay(g)
        ratings[g.left], ratings[g.right] = rate(
            ratings[g.left], ratings[g.right], (1 + g.result) / 2
        )
        for side, player in enumerate((g.left, g.right)):
            actions[player].update(move[side] for move in g.moves)
            lanes[player].update(int(f.actors[side].pos[1] // 2) for f in frames[1:])
            capture[player] += int(g.cause == "capture" and g.result == (1 - 2 * side))
    matrix: list[Data] = []
    scores = {}
    for a, b in combinations(NAMES, 2):
        rows = [m for m in games if {m.left, m.right} == {a, b}]
        results = [(1 + m.result * (1 if m.left == a else -1)) / 2 for m in rows]
        paired = [(x + y) / 2 for x, y in zip(results[::2], results[1::2], strict=True)]
        lo, hi = bounds(paired)
        scores[a, b] = mean(paired)
        scores[b, a] = 1 - scores[a, b]
        matrix.append(
            dict(
                a=a,
                b=b,
                wins=results.count(1),
                draws=results.count(0.5),
                losses=results.count(0),
                left=mean(results[::2]),
                right=mean(results[1::2]),
                low=lo,
                high=hi,
            )
        )
    first = matrix[0]
    reasons = []
    if len(games) < 100 or 1 - first["high"] <= 0.5:
        reasons.append("confidence")
    if any(scores["G1", op] - scores["G2", op] > 0.1 + 1e-9 for op in NAMES[2:]):
        reasons.append("regression")
    if not retained(retention):
        reasons.append("retention")
    stats = []
    for name in NAMES:
        counts = actions[name]
        entropy = -sum((n / counts.total()) * log2(n / counts.total()) for n in counts.values())
        stats.append(
            dict(
                name=name,
                rating=ratings[name],
                entropy=entropy,
                lanes=len(lanes[name]),
                captures=capture[name],
            )
        )
    return dict(
        stats=stats, matrix=matrix, cycles=cycles(scores), reasons=reasons, retention=retention
    )


def retained(values: dict[str, list[int]]) -> bool:
    if set(values) != {"G1", "G2"} or any(
        len(row) != 2 or any(type(v) is not int or not 0 <= v <= 50 for v in row)
        for row in values.values()
    ):
        return False
    return min(values["G2"]) >= 45 and sum(values["G1"]) - sum(values["G2"]) <= 10
