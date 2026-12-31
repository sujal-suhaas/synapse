"""Scoped 5v5 movement adaptations with actor-private turn integration."""

from dataclasses import dataclass
from math import atan2, cos, pi, sin

from synapse.agents.rally import pair
from synapse.agents.team import Action, View

HISTORY = ("shared", "straight", "tracked")


@dataclass
class Lane:
    role: int
    version: str = "distance"
    heading: float = 0.0
    delay: int = 0
    tick: int = 0

    def __post_init__(self) -> None:
        if self.role not in range(-2, 3) or self.version not in (*HISTORY, "stagger", "distance"):
            raise ValueError("unknown role or revision")

    def decide(self, local: View) -> Action:
        if self.tick != local.tick:
            raise ValueError("stale view")
        self.tick += 1
        f, lateral, t, b = pair(local)
        if self.version == "shared":
            return f, lateral, t, b
        known, distance, bearing = local.goal
        if self.version == "stagger" and local.tick == 0 and known and abs(self.role) < 2:
            self.delay = int(distance * cos(bearing) < 6.0)
        if self.version == "distance" and local.tick == 0 and known:
            self.delay = int(distance * cos(bearing) < (6.25, 6.0, 5.8)[abs(self.role)])
        if local.tick < self.delay:
            f, lateral = 0, 0
        elif local.tick < 22 + self.delay:
            travel = 0.0
            if known and self.version != "straight":
                spacing = 1.2 if self.version == "tracked" else 1.15
                error = distance * sin(bearing + self.heading) + self.role * spacing
                travel = atan2(2 * error, 1.0)
            angle = round((travel - self.heading - 0.18 * t) / (pi / 4)) * pi / 4
            f, lateral = round(cos(angle)), round(sin(angle))
        self.heading += t * 0.18
        return f, lateral, t, b
