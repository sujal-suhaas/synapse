"""Optional Gymnasium adapter. Only the isolated checker needs the extra wheels."""

from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Any

from synapse.simulation.env.relay import RAYS, Observation, Relay
from synapse.simulation.world.scenario import scenario


def make(root: Path, layout: str = "switchyard", cap: int = 288) -> Any:
    gym = import_module("gymnasium")
    np = import_module("numpy")

    class Adapter(gym.Env):  # type: ignore[misc, name-defined]
        action_space = gym.spaces.MultiDiscrete([3, 3, 3, 2])
        observation_space = gym.spaces.Box(-1.0, 1.0, shape=(11 + RAYS + 6,), dtype=np.float32)
        world: Relay | None = None

        @staticmethod
        def array(obs: Observation) -> Any:
            return np.array(obs.vector(), dtype=np.float32)

        def reset(
            self, *, seed: int | None = None, options: dict[str, Any] | None = None
        ) -> tuple[Any, dict[str, Any]]:
            super().reset(seed=seed)
            chosen = (
                int(self.np_random.integers(0, 1_000_000)) if seed is None else seed % 1_000_000
            )
            self.world = Relay(scenario(root, layout, chosen, cap=cap))
            return self.array(self.world.reset()), {}

        def step(self, action: Any) -> tuple[Any, float, bool, bool, dict[str, Any]]:
            if self.world is None:
                raise RuntimeError("reset required")
            if not self.action_space.contains(action) or not np.issubdtype(
                np.asarray(action).dtype, np.integer
            ):
                raise ValueError("invalid discrete action")
            f, lateral, t, fire = map(int, action)
            obs, r, end, cap, events = self.world.step((f - 1, lateral - 1, t - 1, fire))
            return self.array(obs), float(r), end, cap, {"events": events}

    return Adapter()
