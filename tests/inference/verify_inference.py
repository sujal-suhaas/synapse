"""Numerical correctness checks for the CPU profile. No private inputs."""

import unittest

from synapse.evaluation.inference import REPEATS
from synapse.evaluation.inference.benchmark import Linear, difference, measure, np, verify
from synapse.evaluation.inference.replication import timing

MODEL = dict(
    mean=[25.0, -4.0], scale=[2.0, 3.0], weights=[[0.9, 0.2], [0.6, -0.3]], bias=[-5.0, 18.0]
)


class TestFolding(unittest.TestCase):
    def test_equal_paths(self):
        x = np.arange(600, dtype=float).reshape(300, 2)
        m = Linear.prepare(MODEL, 2)
        f = m.fold()
        y = m.reference(x)
        self.assertLess(verify(x, MODEL, m, f, y, 0.0), 1e-9)
        for n in (1, 256):
            row, times = measure(x, m, f, n)
            self.assertEqual([len(t) for t in times], [REPEATS] * 2)
            self.assertEqual(row["batch"], n)
        with self.assertRaises(ValueError):
            measure(x, m, f, 301)

    def test_pipeline_requires_median_and_tail(self):
        result = timing([[110] * 6, [100] * 6], 6)
        self.assertTrue(result["passed"])
        self.assertFalse(timing([[109] * 6, [100] * 6], 6)["passed"])
        self.assertFalse(timing([[110] * 6, [90] * 5 + [150]], 6)["passed"])
        for values in ([[1], [2]], [[1] * 6, [0] * 6], [[2] * 6, [True] * 6]):
            with self.assertRaises(ValueError):
                timing(values, 6)

    def test_bad_weights_and_drift(self):
        for patch in (dict(scale=[1.0, 0.0]), dict(bias=[np.nan, 0.0]), dict(weights=[[1.0]])):
            with self.assertRaises(ValueError):
                Linear.prepare(MODEL | patch, 2)
        a = np.ones((10, 2))
        m = Linear.prepare(MODEL, 2)
        with self.assertRaises(ValueError):
            verify(a, MODEL, m, m.fold(), a, 0.0)
        for b in (a[:-1], a + 1e-6, a * np.nan):
            with self.assertRaises(ValueError):
                difference(a, b)


if __name__ == "__main__":
    unittest.main()
