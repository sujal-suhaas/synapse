"""Optional locked CPU or CUDA profile. Tiny generated data only."""

import json
import sys
from pathlib import Path

from synapse.core.resources import Profile
from synapse.imitation.engine import Engine
from synapse.models.movement import COUNTS, torch
from synapse.monitoring.qualification import select_device
from synapse.monitoring.telemetry import Telemetry, guard

root = Path(__file__).resolve().parents[2]
config = json.loads((root / "configs/training/movement.json").read_bytes())


def verify(name, device, check):
    cpu = Engine(name, 17, config, "cpu")
    x = torch.randn((16, 32, 16), generator=torch.Generator().manual_seed(100))
    y = x[:, -1, 3:5] * 3
    expected = cpu.predict(x)
    engine = Engine(name, 17, config, device)
    x, y = x.to(device), y.to(device)
    torch.testing.assert_close(engine.predict(x).cpu(), expected, atol=1e-4, rtol=1e-4)
    single = engine.predict(x[:1])
    engine.predict(x.flip(0))
    assert torch.equal(single, engine.predict(x[:1]))
    for invalid in [x[:0], x[:, :31], x[:, :, :15], x * float("nan")]:
        try:
            engine.predict(invalid)
        except ValueError:
            continue
        raise AssertionError("invalid history accepted")
    for target in [y[:1], y * float("nan")]:
        try:
            engine.update(x, target)
        except ValueError:
            continue
        raise AssertionError("invalid label accepted")
    for step in range(120):
        if step % 20 == 0:
            check()
        engine.update(x, y)
    ratio = ((engine.predict(x) - y) ** 2).mean() / ((expected - y.cpu()) ** 2).mean().item()
    print(name, device, COUNTS[name], "loss fraction", float(ratio), flush=True)
    assert ratio < 0.2
    for v in (1, 2, 2, 2, 2):
        engine.progress.validate(v)
    assert not engine.progress.done(config)
    saved = engine.snapshot("test")
    engine.update(x[:3], y[:3])
    after = engine.predict(x)
    engine.progress.validate(2)
    restored = Engine(name, 17, config, device)
    try:
        restored.restore(saved, "changed")
    except ValueError:
        pass
    else:
        raise AssertionError("incompatible checkpoint")
    restored.restore(saved, "test")
    restored.update(x[:3], y[:3])
    restored.progress.validate(2)
    assert engine.progress == restored.progress and restored.progress.done(config)
    tol = 0 if device == "cpu" else 1e-5
    torch.testing.assert_close(restored.predict(x), after, atol=tol, rtol=tol)
    for key, value in engine.model.state_dict().items():
        torch.testing.assert_close(value, restored.model.state_dict()[key], atol=tol, rtol=tol)
    check()


if __name__ == "__main__":
    device = select_device(torch, "cuda" if "--cuda" in sys.argv else "cpu", root)
    profile = Profile.load(root / "configs/hardware/laptop.json")
    with Telemetry(root, torch, device) as sensor:

        def check():
            if "--ci" not in sys.argv or device.index is not None:
                guard(sensor.sample(0), profile, gpu=device.index is not None, stop_c=80)

        check()
        for name in COUNTS:
            verify(name, device.target, check)
        print("Tiny fit, parity, finite tensors, state reset, recovery and patience passed.")
