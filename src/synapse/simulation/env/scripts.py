"""Route cards use known waypoints and the runner's observation only."""

from math import atan2, cos, hypot, pi, sin

from synapse.simulation.env.relay import WAIT, Action, Observation, angle
from synapse.simulation.world.geometry import Point
from synapse.simulation.world.scenario import HEIGHT, WIDTH


class Script:
    def __init__(self, mode: str, route: tuple[Point, ...]):
        if mode not in ("courier", "direct", "hold", "escort"):
            raise ValueError("unknown controller")
        self.mode = mode
        self.route = route[-1:] if mode == "direct" else route
        self.index = 0

    def choose(self, obs: Observation) -> Action:
        x, y, _, _, c, s, *_ = obs.motion
        x *= WIDTH
        y *= HEIGHT
        while True:
            tx, ty = self.route[self.index]
            dx, dy = tx - x, ty - y
            if hypot(dx, dy) > 0.62:
                break
            if (
                self.index == len(self.route) - 1
                or self.mode == "hold"
                and self.index == len(self.route) - 2
            ):
                return WAIT
            self.index += 1
        diff = angle(atan2(dy, dx) - atan2(s, c))
        seen, f, lateral = obs.contact
        aim = atan2(lateral, f) if seen and self.mode == "escort" else diff
        turn = 1 if aim > 0.09 else -1 if aim < -0.09 else 0
        sector = round((diff - turn * 0.18) / (pi / 4)) * pi / 4
        return (
            round(cos(sector)),
            round(sin(sector)),
            turn,
            int(self.mode == "escort" and seen and abs(aim) < 0.22),
        )
