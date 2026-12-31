"""One scripted policy for the original offline Relay curriculum and team arena."""

from math import atan2, cos, hypot, pi, sin
from typing import Literal

from synapse.agents.team import UNKNOWN, Action, Contact, View
from synapse.simulation.env.relay import Observation

type Mission = Literal["observe", "clear", "capture"]


def command(
    mission: Mission,
    goal: Contact,
    foes: tuple[Contact, ...],
    friends: tuple[Contact, ...],
    ready: bool,
    detour: float = 0.0,
) -> Action:
    if mission not in ("observe", "clear", "capture"):
        raise ValueError("unknown objective")
    visible, remaining, course = goal if goal[0] else UNKNOWN
    targets = [t for t in foes if t[0]]

    # Favor the same edge of a visible formation as teammates move toward the goal.
    def priority(t: Contact) -> float:
        return t[2] if friends else t[1]

    seen, distance, angle = min(targets, key=priority, default=UNKNOWN)
    aim = angle if seen else course if visible else 0.0
    turn = 1 if aim > 0.09 else -1 if aim < -0.09 else 0
    blocked = any(
        known and gap < distance + 0.5 and abs(theta - turn * 0.18) < 0.35
        for known, gap, theta in friends
    )
    fire = int(
        seen and ready and mission != "observe" and not blocked and abs(aim - turn * 0.18) < 0.19
    )
    if (
        mission == "observe"
        or (mission == "clear" and seen and distance < 4.5)
        or (
            mission == "capture" and visible and seen and not friends and abs(angle - course) > 0.91
        )
        or (mission == "capture" and visible and remaining < 0.82)
    ):
        return 0, 0, turn, fire
    travel = detour if detour else course if visible and mission == "capture" else 0.0
    sector = round((travel - 0.18 * turn) / (pi / 4)) * pi / 4
    return round(cos(sector)), round(sin(sector)), turn, fire


def solo(obs: Observation, mission: Mission) -> Action:
    def contact(values: tuple[float, ...]) -> Contact:
        known, x, y = values
        return (True, 10 * hypot(x, y), atan2(y, x)) if known else UNKNOWN

    goal = contact(obs.goal)
    detour = 0.0
    if mission == "capture":
        center = obs.rays[len(obs.rays) // 2]
        if not goal[0] and center < 0.6:
            detour = -pi / 4
        elif goal[0] and goal[1] > 2 and min(obs.rays[5:8]) * 10 < min(2.5, goal[1]):
            detour = -pi / 4 if sum(obs.rays[:6]) >= sum(obs.rays[7:]) else pi / 4
    return command(
        mission,
        goal,
        (contact(obs.contact),),
        (),
        obs.motion[7] > 0 and obs.motion[8] <= 1 / 7,
        detour,
    )


def pair(view: View) -> Action:
    return command("capture", view.goal, view.enemies, (view.partner,), view.ready)
