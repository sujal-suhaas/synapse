"""Check complete-team alignment separately from the private replay."""

import unittest
from dataclasses import replace

from synapse.agents.team.recorded import examples, np
from synapse.evaluation.formation import evaluate, groups


def tracks():
    return np.array(
        [[i, 1, i, 2 + i // 2, t * 8, t + i, i - t] for i in range(4) for t in range(13)],
        dtype=float,
    )


def sample():
    return examples(tracks())


class FormationChecks(unittest.TestCase):
    def test_translation_and_pair_error(self):
        data = sample()
        arms = dict.fromkeys(("shared", "team", "velocity", "dropped", "delayed"), data.target + 2)
        arms["team"] = data.target.copy()
        arms["team"][data.meta[:, 2] == 0, 0] += 4
        result = evaluate(data, arms)
        self.assertEqual(result["complete"], 5)
        self.assertEqual(result["metrics"]["shared"]["mean"], 0.0)
        self.assertEqual(result["metrics"]["team"]["mean"], 2.0)
        self.assertEqual(result["metrics"]["team"]["ct"], 0.0)

    def test_paired_rates_and_invalid_predictions(self):
        from synapse.evaluation.transfer.paired import paired

        normal, slow, _ = paired(tracks())
        self.assertTrue(np.array_equal(normal.delayed, slow.delayed))
        self.assertEqual(len(groups(normal)[0]), 3)
        with self.assertRaises(ValueError):
            evaluate(normal, dict(velocity=normal.target * np.nan))

    def test_partial_clocks_and_roster(self):
        data = sample()
        data.pairs[0] = False
        ids, n = groups(data)
        self.assertEqual((len(ids), n), (4, 5))
        data.meta[5:10, 2] = 0
        with self.assertRaises(ValueError):
            groups(data)
        empty = replace(data, pairs=np.zeros_like(data.pairs))
        self.assertIsNone(evaluate(empty, {})["metrics"])


if __name__ == "__main__":
    unittest.main()
