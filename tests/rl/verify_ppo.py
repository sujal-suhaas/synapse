"""Run in the locked CPU profile without pytest."""

from pathlib import Path
from tempfile import TemporaryDirectory

from synapse.reinforcement.ppo.learner import Learner, T
from synapse.reinforcement.rewards import Weights
from synapse.reinforcement.transfer import demonstrations

ROOT = Path(__file__).resolve().parents[2]


def check():
    pass


def reject(task):
    try:
        task()
    except ValueError:
        return
    raise AssertionError("expected rejection")


def verify(folder):
    weights = Weights.read(ROOT)

    def fresh():
        return Learner(17, weights, "recovery-test")

    demo = demonstrations(check)
    live = fresh()
    reject(lambda: live.clone(demo._replace(schema=("forecast",)), check))
    live.train(check)
    path = folder / "one.pt"
    digest = live.save(path)
    expected = live.train(check)
    resumed = fresh()
    reject(lambda: resumed.restore(path, digest, 2))
    reject(
        lambda: Learner(17, Weights.read(ROOT, "outcome"), "recovery-test").restore(path, digest, 1)
    )
    resumed.restore(path, digest, 1)
    actual = resumed.train(check)
    for key in expected:
        if key != "rate":
            assert expected[key] == actual[key], key
    assert all(
        T.equal(p, q) for p, q in zip(live.net.parameters(), resumed.net.parameters(), strict=True)
    )
    path.write_bytes(b"broken")
    reject(lambda: resumed.restore(path, digest, 1))
    print(
        "Resume matches the uninterrupted rollout, losses and weights. Bad schemas, rewards, update and bytes refused."
    )


if __name__ == "__main__":
    T.set_num_threads(1)
    T.use_deterministic_algorithms(True)
    with TemporaryDirectory() as tmp:
        verify(Path(tmp))
