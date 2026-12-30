"""Single-threaded CPU. Recreate the learner at each checkpoint, including the RNG."""

import io
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from time import perf_counter
from typing import Any

from synapse.datasets.artifacts import encode
from synapse.reinforcement.ppo.returns import Sample, advantages
from synapse.reinforcement.rewards import Ledger, Weights
from synapse.reinforcement.transfer import SCHEMA, Check, Demo, course, vector
from synapse.simulation.env.relay import Action, Observation, Relay
from synapse.storage.files import inspect_file, write_new

T = import_module("torch")
STEPS = 1024
UPDATES = 4
EPOCHS = 5
BATCH = 64
type Metrics = dict[str, Any]


def indices(a: Action) -> list[int]:
    return [a[0] + 1, a[1] + 1, a[2] + 1, a[3]]


def decode(a: list[int]) -> Action:
    return a[0] - 1, a[1] - 1, a[2] - 1, a[3]


def heads(y: Any) -> Any:
    return y[..., :11].split((3, 3, 3, 2), dim=-1)


def probability(y: Any, a: Any) -> tuple[Any, Any]:
    logp = 0
    entropy = 0
    for j, h in enumerate(heads(y)):
        lp = h.log_softmax(-1)
        logp = logp + lp.gather(1, a[:, j : j + 1]).squeeze(1)
        entropy = entropy - (lp.exp() * lp).sum(1)
    return logp, entropy


class Learner:
    def __init__(self, seed: int, weights: Weights, binding: str):
        T.manual_seed(seed)
        self.seed = seed
        self.binding = binding
        self.weights = weights
        self.update = 0
        self.cursor = 0
        self.net = T.nn.Sequential(T.nn.Linear(30, 32), T.nn.Tanh(), T.nn.Linear(32, 12))
        self.opt = T.optim.Adam(self.net.parameters(), lr=0.0003)

    def choose(self, obs: Observation) -> Action:
        with T.no_grad():
            y = self.net(T.tensor(vector(obs)))
            return decode([int(h.argmax()) for h in heads(y)])

    def clone(self, demo: Demo, check: Check) -> float:
        if demo.schema != SCHEMA or len(demo.actions) != len(demo.observations) or not demo.actions:
            raise ValueError("incompatible demonstrations")
        x = T.tensor(demo.observations)
        a = T.tensor([indices(u) for u in demo.actions])
        if x.shape[1] != 30 or not T.isfinite(x).all():
            raise ValueError("invalid demonstrations")
        opt = T.optim.Adam(self.net.parameters(), lr=0.003)
        for _ in range(20):
            check()
            for i in T.randperm(len(x)).split(BATCH):
                logp, _ = probability(self.net(x[i]), a[i])
                loss = -logp.mean()
                opt.zero_grad()
                loss.backward()
                T.nn.utils.clip_grad_norm_(self.net.parameters(), 0.5, error_if_nonfinite=True)
                opt.step()
        self.finite()
        return float(loss.detach())

    def finite(self) -> None:
        if not all(T.isfinite(p).all() for p in self.net.parameters()):
            raise ValueError("nonfinite network")

    def train(self, check: Check) -> Metrics:
        if self.update >= UPDATES:
            raise ValueError("budget exhausted")
        start = perf_counter()
        rows: list[Sample] = []
        x, a, lp, episodes = [], [], [], []
        with T.no_grad():
            while len(rows) < STEPS:
                check()
                cfg = course(self.seed * 5000 + self.cursor, min(STEPS - len(rows), 64))
                self.cursor += 1
                env = Relay(cfg)
                obs = env.reset()
                ledger = Ledger(self.weights, env.state)
                y = self.net(T.tensor(vector(obs)))
                while env.state.outcome == "running":
                    x.append(vector(obs))
                    logits = heads(y)
                    choice = [int(T.multinomial(h.softmax(-1), 1)) for h in logits]
                    a.append(choice)
                    lp.append(
                        sum(
                            float(h.log_softmax(-1)[v]) for h, v in zip(logits, choice, strict=True)
                        )
                    )
                    obs, _, done, cut, events = env.step(decode(choice))
                    cents = ledger.record(env.state, events)
                    after = self.net(T.tensor(vector(obs)))
                    rows.append(
                        Sample(
                            cents / 10000,
                            float(y[-1]),
                            float(after[-1]),
                            done,
                            cut,
                            env.state.step == 1,
                        )
                    )
                    y = after
                episodes.append(
                    dict(
                        outcome=env.state.outcome,
                        steps=env.state.step,
                        seed=cfg.seed,
                        cents=sum(e.cents for e in ledger.entries),
                        credits=ledger.entries,
                    )
                )
        adv = T.tensor(advantages(rows))
        old = T.tensor([r.value for r in rows])
        target = adv + old
        adv = (adv - adv.mean()) / (adv.std() + 1e-8)
        obs_batch, actions, previous = T.tensor(x), T.tensor(a), T.tensor(lp)
        metrics = []
        for _ in range(EPOCHS):
            check()
            for i in T.randperm(STEPS).split(BATCH):
                out = self.net(obs_batch[i])
                new, entropy = probability(out, actions[i])
                delta = new - previous[i]
                ratio = delta.exp()
                policy = -T.minimum(adv[i] * ratio, adv[i] * ratio.clamp(0.8, 1.2)).mean()
                value = (target[i] - out[:, -1]).square().mean()
                loss = policy + 0.5 * value - 0.01 * entropy.mean()
                self.opt.zero_grad()
                loss.backward()
                grad = T.nn.utils.clip_grad_norm_(
                    self.net.parameters(), 0.5, error_if_nonfinite=True
                )
                self.opt.step()
                metrics.append(
                    T.stack(
                        [policy, value, entropy.mean(), (ratio - 1 - delta).mean(), grad]
                    ).detach()
                )
        self.finite()
        self.update += 1
        elapsed = perf_counter() - start
        names = ["policy_loss", "value_loss", "entropy", "kl", "grad"]
        result = dict(zip(names, T.stack(metrics).mean(0).tolist(), strict=True))
        result.update(
            episodes=episodes,
            update=self.update,
            rate=STEPS / elapsed,
            variance=float(1 - (target - old).var() / target.var()) if target.var() > 0 else None,
        )
        encode(result)
        return result

    def save(self, path: Path) -> str:
        data = io.BytesIO()
        T.save(
            dict(
                model=self.net.state_dict(),
                optimizer=self.opt.state_dict(),
                seed=self.seed,
                cursor=self.cursor,
                update=self.update,
                rng=T.get_rng_state(),
                binding=self.binding,
                weights=self.weights.values,
                schema=SCHEMA,
            ),
            data,
        )
        raw = data.getvalue()
        write_new(path, raw)
        return sha256(raw).hexdigest()

    def restore(self, path: Path, digest: str, update: int) -> None:
        inspect_file(path, limit=1_000_000)
        data = path.read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError("snapshot digest")
        state = T.load(io.BytesIO(data), weights_only=True, map_location="cpu")
        if (
            state["binding"],
            state["schema"],
            state["weights"],
            state["seed"],
            state["update"],
        ) != (self.binding, SCHEMA, self.weights.values, self.seed, update):
            raise ValueError("snapshot mismatch")
        self.net.load_state_dict(state["model"])
        self.opt.load_state_dict(state["optimizer"])
        self.cursor, self.update = state["cursor"], update
        self.finite()
        T.set_rng_state(state["rng"])
