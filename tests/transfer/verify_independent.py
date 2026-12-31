"""Small numerical checks. Never substitute these rows for evaluation."""

import unittest

from synapse.agents.team.recorded import np
from synapse.evaluation.heldout_scores import metrics, summarize
from synapse.evaluation.transfer import MODELS


class IndependentChecks(unittest.TestCase):
    def test_coordinate_units(self):
        result = metrics(np.array([[3.0, 4.0]]))
        self.assertEqual(result["mean"], 5.0)
        self.assertEqual(result["mae"], 3.5)
        self.assertAlmostEqual(result["rmse"], 12.5**0.5)
        with self.assertRaises(ValueError):
            metrics(np.array([[0.0, np.nan]]))

    def test_match_weight_and_missing_support(self):
        matches = []
        for i in range(5):
            row = dict(anchors=str(i), windows=i + 1, players_2v2=0, rounds=1)
            for j, k in enumerate(("hz8", "hz4")):
                row[k] = dict(
                    scores={arm: dict(overall=dict(mean=i + j)) for arm in MODELS},
                    formation=dict(complete=0),
                )
            matches.append(row)
        result = summarize(matches)
        self.assertIsNone(result["pairs"])
        cell = result["overall"]["team"]
        self.assertEqual(cell["hz8"]["mean"], 2.0)
        self.assertAlmostEqual(cell["pooled8"], 40 / 15)
        self.assertEqual(cell["slower_minus_faster"]["interval"], [1.0, 1.0])
        self.assertEqual(summarize(matches), result)
        with self.assertRaises(ValueError):
            summarize([matches[0]] * 5)


if __name__ == "__main__":
    unittest.main()
