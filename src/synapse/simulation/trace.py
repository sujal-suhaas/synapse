"""Record once, then verify replay before returning any presentation frames."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from typing import Any

from synapse.simulation.env.relay import Action, Event, Observation, Relay, State
from synapse.simulation.env.scripts import Script
from synapse.simulation.world.scenario import HEIGHT, WIDTH, Scenario

type Record = dict[str, Any]


def digest(value: object) -> str:
    data = json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


class Mismatch(ValueError):
    def __init__(self, step: int, version: str):
        self.step = step
        super().__init__(f"Replay mismatch at frame {step} under {version}")


def frame(state: State, obs: Observation, events: tuple[Event, ...], spectator: bool) -> Record:
    g = state.guard
    runner = state.runner
    return dict(
        pos=runner.pos,
        velocity=runner.velocity,
        heading=runner.heading,
        hp=runner.hp,
        ammo=runner.ammo,
        cooldown=runner.cooldown,
        progress=state.progress,
        events=[e._asdict() for e in events],
        rays=obs.rays,
        goal=obs.goal,
        contact=obs.contact,
        sentry=g._asdict() if spectator else None,
    )


def episode(
    cfg: Scenario, mode: str, *, view: str = "headless", record: Record | None = None
) -> Record:
    if view not in ("headless", "runner", "spectator"):
        raise ValueError("unknown view")
    controller = Script(mode, cfg.route)
    manifest = asdict(cfg)
    binding = digest([manifest, mode])
    env = Relay(cfg)
    obs = env.reset()
    hashes = []
    actions: list[Action] = []
    frames = []
    events: tuple[Event, ...] = ()
    reward = 0
    if record is not None and (record["version"] != cfg.version or record["binding"] != binding):
        raise Mismatch(0, cfg.version)
    while True:
        state = env.state
        i = state.step
        signature = digest([binding, actions[-1] if actions else None, asdict(state), events, obs])
        if record is not None and (i >= len(record["hashes"]) or record["hashes"][i] != signature):
            raise Mismatch(i, cfg.version)
        hashes.append(signature)
        if view != "headless":
            frames.append(frame(state, obs, events, view == "spectator"))
        if state.outcome != "running":
            if record is not None and (
                len(record["actions"]) != i or len(record["hashes"]) != i + 1
            ):
                raise Mismatch(i, cfg.version)
            break
        if record is None:
            action = controller.choose(obs)
        else:
            if i >= len(record["actions"]):
                raise Mismatch(i + 1, cfg.version)
            action = tuple(record["actions"][i])
        actions.append(action)
        obs, score, _, _, events = env.step(action)
        reward += score
    # Return course geometry to the viewer. The policy receives Observation alone.
    course = dict(
        width=WIDTH,
        height=HEIGHT,
        walls=cfg.walls,
        goal=cfg.goal if view == "spectator" else None,
        dt=cfg.dt * cfg.substeps,
        radius=cfg.radius,
        sight=cfg.sight,
        half_fov=cfg.half_fov,
        hold=cfg.hold,
        goal_radius=cfg.goal_radius,
        timeout=cfg.timeout,
    )
    return dict(
        course=course,
        outcome=state.outcome,
        steps=state.step,
        reward=reward,
        frames=frames,
        view=view,
        trace=dict(
            layout=cfg.layout,
            seed=cfg.seed,
            mirrored=cfg.mirrored,
            mode=mode,
            cap=cfg.cap,
            version=cfg.version,
            binding=binding,
            actions=actions,
            hashes=hashes,
        ),
    )
