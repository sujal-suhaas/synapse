"""CPU-only checks with generated motion. No pilot or recording access."""

import json
import unittest
from pathlib import Path

from synapse.datasets.speed import Sample, audit, sample
from synapse.evaluation.cohort import match, np
from synapse.imitation.behavior import controls, decision, fit, folds, prepare
from synapse.models.behavior import ARMS, build, forward, loss
from synapse.models.movement import torch


def fixture():
    raw = np.zeros((192, 18))
    raw[:, 0] = np.repeat([1, 2], 96)
    raw[:, 1] = np.tile(np.arange(96), 2) * 62500
    raw[:, 2] = np.arange(192) * 5
    raw[:, 7] = np.arange(192) % 20
    i = np.r_[31:96, 127:192]
    j = np.r_[31:88, 127:184]
    labels = np.column_stack([raw[j, :2], raw[j + 8, 2:4] - raw[j, 2:4]])
    data = match(
        "generated",
        dict(observations=raw, anchors=raw[i, :2], labels=labels, rounds=[]),
        dict(scale=dict(mean=0, scale=1)),
    )
    native = np.column_stack([raw[:, :2], raw[:, 0] + 1, raw[:, 7]])
    return data, native


class Behavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.cfg = json.loads(Path("configs/models/behavior.json").read_bytes())
        cls.gates = json.loads(Path("configs/datasets/speed.json").read_bytes())
        cls.gates.update(min_labels_per_side=24, minimum_regime_labels=5)

    def test_side_and_missingness(self):
        data, native = fixture()
        review = audit(data, native, self.gates)
        self.assertEqual(sum(r["missing"] for r in review["strata"]), 16)
        for column in (1, 2, 3):
            edited = native.copy()
            edited[5, column] += 77
            with self.assertRaises(ValueError):
                audit(data, edited, self.gates)
        with self.assertRaises(ValueError):
            audit(data, native, {**self.gates, "minimum_regime_labels": 40})
        x = sample(data, 130)
        self.assertTrue(np.isnan(x.speed[~x.valid]).all())
        self.assertTrue(np.isnan(x.movement[~x.valid]).all())
        self.assertEqual(x.speed[0], data.raw[39, 7])

    def test_future_and_metadata_independence(self):
        data, _ = fixture()
        before = sample(data, 130)
        data.raw[32:, 7] += 100
        after = sample(data, 130)
        self.assertNotEqual(before.speed[0], after.speed[0])
        np.testing.assert_array_equal(before.history[0], after.history[0])
        x = prepare([before], self.cfg)
        after.history[:, :, :3] = 999
        after.history[:, :, 9:] = 999
        y = prepare([after], self.cfg)
        self.assertTrue(torch.equal(x.x[0], y.x[0]))
        self.assertEqual(x.x.shape, (130, 32, 6))
        self.assertTrue(all(held not in train and 3 not in train for train, held in folds()))

    def test_mask_gradient_and_empty_batch(self):
        xy = torch.ones((3, 2), requires_grad=True)
        speed = torch.ones(3, requires_grad=True)
        mask = torch.tensor([[True, False], [False, True], [False, False]])
        target = torch.tensor([float("nan"), 0.0, float("nan")])
        err = loss((xy, speed), torch.zeros_like(xy), target, mask, 0.25)
        err.backward()
        self.assertEqual(speed.grad.tolist(), [0.0, 1.0, 0.0])
        self.assertEqual(xy.grad[:, 0].tolist(), [0.5, 0.0, 0.0])
        mask[:] = False
        self.assertIsNone(loss((xy, speed), xy, target, mask, 0.25))
        mask[0, 0] = True
        self.assertTrue(loss((xy, speed), xy.detach(), target, mask, 0.25).isfinite())

    def test_masked_training_and_replay(self):
        data, _ = fixture()
        part = sample(data, 130)
        cfg = {**self.cfg, "epochs": 2, "readout_repeats": 3, "batch": 32}
        x = prepare([part], cfg)
        threshold = 0.05
        # Validation outcomes must have no effect on fitted weights.
        changed = prepare(
            [Sample(part.history, part.movement + 200, part.speed + 20, part.valid)], cfg
        )
        self.assertEqual(controls(x, changed, cfg, threshold)["persistence"]["movement_n"], 114)
        for arm in ARMS:
            a, net = fit(arm, 17, x, x, cfg, threshold, lambda: 1)
            b, other = fit(arm, 17, x, changed, cfg, threshold, lambda: 1)
            self.assertEqual(a["speed"]["n"], 114)
            self.assertNotEqual(a["speed"]["mae"], b["speed"]["mae"])
            for key, value in net.state_dict().items():
                self.assertTrue(torch.equal(value, other.state_dict()[key]))
        left, right = build("shared", 64, 17), build("specialist", 64, 17)
        for a, b in zip(left.parameters(), right.parameters(), strict=True):
            self.assertTrue(torch.equal(a, b))
        with torch.no_grad():
            right["speed"].bias.copy_(torch.tensor([2.0, 3.0]))
        _, speed = forward(right, x.x, True, threshold)
        self.assertTrue(
            torch.allclose(speed - x.x[:, -1, 2], torch.where(x.x[:, -1, 2] < threshold, 2.0, 3.0))
        )

    def test_decision_requires_paired_support(self):
        results = []
        for _, held in folds():
            scores = [
                dict(
                    arm=arm,
                    seed=s,
                    distance=10.0,
                    speed=dict(mae=9.0 if arm == "specialist" else 10.0),
                    rss=1,
                    p95_ms=1.0,
                )
                for s in self.cfg["seeds"]
                for arm in ARMS
            ]
            results.append(dict(held=held, scores=scores))
        self.assertTrue(decision(results, self.cfg)["retain"])
        results[0]["scores"][-1]["distance"] = 15.0
        self.assertFalse(decision(results, self.cfg)["retain"])
        results[0]["scores"].pop()
        with self.assertRaises(ValueError):
            decision(results, self.cfg)


if __name__ == "__main__":
    unittest.main()
