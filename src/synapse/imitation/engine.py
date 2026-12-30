"""One reproducible optimizer stream. No filesystem or held-out data access."""

from __future__ import annotations

import io
import math
import random
from dataclasses import asdict, dataclass
from typing import Any

from synapse.evaluation.cohort import np
from synapse.models.movement import build, forward, torch


@dataclass
class Progress:
    epoch: int = 0
    cursor: int = 0
    step: int = 0
    squared: float = 0.0
    best: float | None = None
    best_epoch: int = 0
    wait: int = 0

    def validate(self, mean: float) -> bool:
        if not math.isfinite(mean) or mean < 0:
            raise ValueError("invalid validation error")
        self.epoch += 1
        self.cursor = 0
        self.squared = 0.0
        improved = self.best is None or mean < self.best
        if improved:
            self.best, self.best_epoch, self.wait = mean, self.epoch, 0
        else:
            self.wait += 1
        return improved

    def done(self, config: dict[str, Any]) -> bool:
        return bool(self.epoch >= config["epochs"] or self.wait >= config["patience"])


class Engine:
    def __init__(self, name: str, seed: int, config: dict[str, Any], device: str) -> None:
        torch.set_num_threads(2)
        torch.use_deterministic_algorithms(True)
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        self.gpu = device.startswith("cuda")
        self.device = device
        self.seed = seed
        self.config = config
        self.name = name
        self.model = build(name, config["dropout"]).to(device)
        self.optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=config["learning_rate"],
            weight_decay=config["weight_decay"],
            foreach=False,
        )
        self.progress = Progress()

    def order(self, n: int) -> Any:
        generator = torch.Generator().manual_seed(self.seed + 1009 * self.progress.epoch)
        return torch.randperm(n, generator=generator).to(self.device)

    def update(self, x: Any, y: Any) -> float:
        if y.shape != (len(x), 2) or y.dtype != torch.float32 or not torch.isfinite(y).all():
            raise ValueError("invalid target")
        self.model.train()
        self.optimizer.zero_grad(set_to_none=True)
        loss = (forward(self.model, x) - y).square().mean()
        if not torch.isfinite(loss):
            raise ArithmeticError("nonfinite loss")
        loss.backward()
        if any(p.grad is None for p in self.model.parameters()):
            raise ArithmeticError("missing gradient")
        torch.nn.utils.clip_grad_norm_(
            self.model.parameters(), self.config["clip"], error_if_nonfinite=True
        )
        self.optimizer.step()
        actual = float(loss.detach().item())
        self.progress.cursor += len(x)
        self.progress.squared += actual * len(x)
        self.progress.step += 1
        return actual

    def predict(self, x: Any) -> Any:
        self.model.eval()
        with torch.no_grad():
            return forward(self.model, x)

    def snapshot(self, binding: str) -> bytes:
        buf = io.BytesIO()
        a, b, c, d, e = np.random.get_state()
        torch.save(
            dict(
                schema=1,
                binding=binding,
                device=self.device,
                model=self.name,
                seed=self.seed,
                config=self.config,
                progress=asdict(self.progress),
                weights=self.model.state_dict(),
                optimizer=self.optimizer.state_dict(),
                scheduler=None,
                scaler=None,
                python=random.getstate(),
                array=(a, b.tolist(), c, d, e),
                cpu=torch.get_rng_state(),
                gpu=torch.cuda.get_rng_state(self.device) if self.gpu else None,
            ),
            buf,
        )
        return buf.getvalue()

    def restore(self, payload: bytes, binding: str) -> None:
        if not 0 < len(payload) <= 8_000_000:
            raise ValueError("checkpoint size")
        state = torch.load(io.BytesIO(payload), map_location="cpu", weights_only=True)
        for name, expected in dict(
            schema=1,
            binding=binding,
            device=self.device,
            model=self.name,
            seed=self.seed,
            config=self.config,
            scheduler=None,
            scaler=None,
        ).items():
            if state[name] != expected:
                raise ValueError("incompatible checkpoint")
        self.model.load_state_dict(state["weights"], strict=True)
        self.optimizer.load_state_dict(state["optimizer"])
        self.progress = Progress(**state["progress"])
        if self.progress.step < 0 or self.progress.cursor < 0 or self.progress.wait < 0:
            raise ValueError("invalid cursor")
        random.setstate(state["python"])
        a, b, c, d, e = state["array"]
        np.random.set_state((a, np.asarray(b, dtype=np.uint32), c, d, e))
        torch.set_rng_state(state["cpu"])
        if self.gpu:
            torch.cuda.set_rng_state(state["gpu"], self.device)
