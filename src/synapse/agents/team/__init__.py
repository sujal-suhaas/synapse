"""Standalone Crosswind actor export. Only local, masked input and standard library."""

from dataclasses import dataclass
from math import cos, pi, sin

type Action = tuple[int, int, int, int]
type Contact = tuple[bool, float, float]
UNKNOWN: Contact = (False, 0.0, 0.0)
IDLE: Action = (0, 0, 0, 0)
VERSION = "crosswind-1"
STYLES = ("shared", "press", "guard", "roles", "signal", "wide", "wide-signal")


@dataclass(frozen=True)
class View:
    tick: int
    goal: Contact
    partner: Contact
    enemies: tuple[Contact, Contact]
    ready: bool
    message: bool = False


@dataclass(frozen=True)
class Decision:
    tick: int
    action: Action
    send: bool


@dataclass
class Controller:
    style: str
    support: bool
    last_tick: int = -1
    last_turn: int = 0
    last_seen: int = -10

    def __post_init__(self) -> None:
        if self.style not in STYLES:
            raise ValueError("unknown controller")

    def decide(self, view: View) -> Decision:
        if view.tick != self.last_tick + 1:
            raise ValueError("stale observation or missing reset")
        self.last_tick = view.tick
        seen, distance, angle = view.enemies[0]
        goal, remaining, course = view.goal
        if seen:
            self.last_seen = view.tick
            self.last_turn = 1 if angle > 0 else -1
        cover = self.style == "guard" or (self.style in ("roles", "signal") and self.support)
        if self.style in ("signal", "wide-signal") and view.message:
            cover = True
        aim = angle if seen else course
        turn = 1 if aim > 0.09 else -1 if aim < -0.09 else 0
        if not seen and not goal and view.tick - self.last_seen <= 3:
            turn = self.last_turn
        friend, gap, offset = view.partner
        obstructed = friend and gap < distance and abs(offset - 0.18 * turn) <= 0.26
        fire = int(
            seen
            and view.ready
            and abs(angle - 0.18 * turn) < 0.18
            and (self.style == "press" or not obstructed)
        )
        travel = course
        if self.style in ("wide", "wide-signal") and seen:
            travel += 0.8
        sector = round((travel - 0.18 * turn) / (pi / 4)) * pi / 4
        f, s = round(cos(sector)), round(sin(sector))
        if (goal and remaining < 0.52) or (cover and seen) or (not goal and seen):
            f, s = 0, 0
        send = self.style in ("signal", "wide-signal") and goal and remaining < 2.2
        return Decision(view.tick, (f, s, turn, fire), send)


def accept(command: Decision, tick: int) -> Action:
    if command.tick != tick:
        return IDLE
    return command.action
