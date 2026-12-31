"""Paired schedules, private per-life memory and spectator traces for Crosswind."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from time import perf_counter_ns

from synapse.agents.team import Controller, Decision, accept
from synapse.datasets.artifacts import encode
from synapse.simulation.team import SEATS, World, arena, start, step, view
from synapse.simulation.world.scenario import Scenario


@dataclass(frozen=True)
class Lineup:
    name: str
    styles: tuple[str, str]
    swap: bool = False
    delay: int = 0


ARMS = (
    Lineup("independent", ("press", "guard")),
    Lineup("shared", ("shared", "shared")),
    Lineup("roles", ("roles", "roles")),
    Lineup("swap", ("roles", "roles"), True),
    Lineup("signal", ("signal", "signal"), delay=1),
    Lineup("drop", ("signal", "signal")),
    Lineup("late", ("signal", "signal"), delay=4),
    Lineup("partner", ("roles", "wide")),
    Lineup("partner-signal", ("signal", "wide-signal"), delay=1),
)


class Episode:
    """No mutable controller survives its episode or crosses an actor boundary."""

    def __init__(self, arm: Lineup, side: int):
        if side not in (0, 1) or arm.delay not in (0, 1, 4):
            raise ValueError("invalid schedule")
        self.side = side
        self.delay = arm.delay
        self.actors = {
            i: Controller(
                arm.styles[i % 2] if i // 2 == side else ("press", "guard")[i % 2],
                bool(i % 2) ^ (i // 2 == side and arm.swap),
            )
            for i in SEATS
        }
        self.queue: set[tuple[int, int]] = set()

    def decide(
        self,
        cfg: Scenario,
        state: World,
        order: tuple[int, ...],
        timing: Callable[[int], None] | None = None,
    ) -> dict[int, Decision]:
        active = state.active
        if len(order) != len(active) or set(order) != set(active):
            raise ValueError("invalid schedule")
        for i in set(self.actors) - set(active):
            del self.actors[i]
        self.queue = {
            (t, i) for t, i in self.queue if t >= state.tick and i in active and (i ^ 1) in active
        }
        commands = {}
        for i in order:
            obs = view(cfg, state, i, (state.tick, i) in self.queue)
            begin = perf_counter_ns()
            cmd = self.actors[i].decide(obs)
            duration = perf_counter_ns() - begin
            if timing and i // 2 == self.side:
                timing(duration)
            commands[i] = cmd
            if self.delay and cmd.send and state.tick % 4 == 0 and (i ^ 1) in active:
                self.queue.add((state.tick + self.delay, i ^ 1))
        return commands


@dataclass(frozen=True)
class Result:
    seed: int
    side: int
    outcome: int
    cause: str
    ticks: int
    damage: int
    friendly: int
    shots: int
    scores: tuple[float, float]
    entered: tuple[bool, bool]
    deaths: tuple[bool, bool]
    delay: int | None
    sends: int
    digest: str


def play(
    arm: Lineup,
    seed: int,
    side: int,
    *,
    reverse: bool = False,
    timing: Callable[[int], None] | None = None,
    trace: list[World] | None = None,
) -> Result:
    cfg = arena(seed)
    state = start(cfg)
    if trace is not None:
        trace.append(state)
    session = Episode(arm, side)
    audit = sha256()
    first = [-1, -1]
    scores = [0.0, 0.0]
    damage = friendly = shots = sends = 0
    while state.result is None:
        order = state.active
        commands = session.decide(cfg, state, order[::-1] if reverse else order, timing)
        actions = {i: accept(c, state.tick) for i, c in commands.items()}
        sends += sum(c.send and i // 2 == side and state.tick % 4 == 0 for i, c in commands.items())
        state, events = step(cfg, state, actions)
        if trace is not None:
            trace.append(state)
        audit.update(
            encode(
                [
                    [(i, commands[i].action) for i in order],
                    state.players,
                    state.holds,
                    events.hits,
                    events.zone,
                    events.lost,
                    events.reward,
                    state.result,
                    state.cause,
                ]
            )
        )
        shots += sum(i // 2 == side for i in events.shots)
        for h in events.hits:
            if h.source // 2 == side:
                damage += 1
                friendly += int(h.target // 2 == side)
        for j in (0, 1):
            seat = 2 * side + j
            scores[j] += events.reward[seat]
            if first[j] < 0 and seat in events.zone:
                first[j] = state.tick
    deaths = (not state.players[2 * side].hp, not state.players[2 * side + 1].hp)
    return Result(
        seed,
        side,
        state.result * (1 - 2 * side),
        state.cause,
        state.tick,
        damage,
        friendly,
        shots,
        (scores[0], scores[1]),
        (first[0] >= 0, first[1] >= 0),
        deaths,
        abs(first[0] - first[1]) if min(first) >= 0 else None,
        sends,
        audit.hexdigest(),
    )
