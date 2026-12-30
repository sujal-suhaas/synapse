"""Run in the CPU tensor profile. No project data or catalog."""

import unittest
from unittest.mock import Mock

from synapse.evaluation.cohort import Pilot, match, np
from synapse.evaluation.controls import NAMES, fit, predict, score


def straight(group="g0"):
    clock = np.arange(75)
    raw = np.zeros((75, 18))
    raw[:, 1] = clock * 62500
    raw[:, 2] = clock
    raw[:, 5] = 16
    anchors = raw[31:, :2].copy()
    labels = np.column_stack((anchors[:-8], np.full(36, 8), np.zeros(36)))
    return match(
        group,
        {
            "observations": raw,
            "anchors": anchors,
            "rounds": np.array([[0, 1000]]),
            "labels": labels,
        },
        {"scale": {"mean": [0] * 6, "scale": [1] * 6}},
    )


class Controls(unittest.TestCase):
    def test_singular(self):
        data = straight()
        weights, rank = fit([data], 1e-10, lambda: None)
        self.assertEqual(rank, 2)
        for name in NAMES:
            y, _ = predict(data, weights, name)
            result = score(data, data.keys, y, audit=True)
            self.assertAlmostEqual(result["mean"], 8 if name == "stationary" else 0)
            with self.assertRaises(ValueError):
                score(data, data.keys[::-1], y)
        with self.assertRaises(ValueError):
            fit([data, data], 1e-10, lambda: None)

    def test_sealed_projection(self):
        pilot = Pilot.__new__(Pilot)
        pilot.groups = [{"partition": "test", "group": "g0"}]
        pilot.transform = {}
        project = Mock(side_effect=PermissionError)
        pilot._project = project
        with self.assertRaises(PermissionError):
            pilot.load("test")
        self.assertNotIn("labels", project.call_args.args[1])


if __name__ == "__main__":
    unittest.main()
