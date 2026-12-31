"""Small mathematical checks for the optional NumPy CPU profile."""

import json
import unittest

from synapse.agents.team.recorded import evaluate, examples, forecast, np, train


def tracks():
    return np.array(
        [
            [i, 1, i, 2 + i // 2, t * 8, 10 * i + t * (i + 1), i - t]
            for i in range(4)
            for t in range(13)
        ],
        dtype=float,
    )


class TeamChecks(unittest.TestCase):
    def test_order_foreign_and_future(self):
        a = tracks()
        r = examples(a)
        self.assertEqual(len(r.target), 20)
        self.assertTrue(r.pairs.all())
        np.testing.assert_array_equal(r.context, examples(a[::-1]).context)
        b = a.copy()
        b[b[:, 3] == 3, 5:] += 100
        s = examples(b)
        np.testing.assert_array_equal(r.context[:10], s.context[:10])
        b = a.copy()
        b[b[:, 4] > 32, 5:] += 1000
        s = examples(b)
        np.testing.assert_array_equal(r.context[::5], s.context[::5])
        np.testing.assert_array_equal(r.own[::5], s.own[::5])
        self.assertFalse(np.array_equal(r.target, s.target))

    def test_death_does_not_remove_present_teammate(self):
        a = tracks()
        r = examples(a)
        s = examples(a[(a[:, 0] != 1) | (a[:, 4] <= 32)])
        self.assertEqual(s.candidates, 20)
        np.testing.assert_array_equal(r.context[0], s.context[0])
        self.assertTrue(s.pairs[0])
        self.assertEqual(int(s.pairs.sum()), 3)
        self.assertEqual(len(s.target), 11)

    def test_bad_clock_duplicate_and_missing(self):
        a = tracks()
        for bad in (np.delete(a, 2, axis=0), np.vstack([a, a[0]]), a[:8], a * np.nan):
            with self.assertRaises(ValueError):
                examples(bad)

    def test_frozen_fit_and_delay(self):
        a = tracks()
        a[15:, 5] += 8
        r = examples(a)
        model = train([r], pairs_only=True)
        p = forecast(json.loads(json.dumps(model)), r)
        self.assertTrue(all(np.isfinite(v).all() for v in p.values()))
        self.assertIsNone(evaluate(r, p, ~r.pairs)["mean"])
        self.assertEqual(evaluate(r, p, r.pairs)["windows"], 20)
        np.testing.assert_array_equal(r.delayed[2], r.context[0])
        for key, value in forecast(model, r).items():
            np.testing.assert_array_equal(value, p[key])

    def test_missing_opposing_pair(self):
        r = examples(tracks()[:26])
        self.assertFalse(r.pairs.any())
        with self.assertRaises(ValueError):
            train([r], pairs_only=True)


if __name__ == "__main__":
    unittest.main()
