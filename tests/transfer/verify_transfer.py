"""Offline invariants for the optional numerical profile. No match files needed."""

import unittest

from synapse.evaluation.transfer.paired import np, paired, summarize


def sample():
    return np.array(
        [[i, 1, i, 2 + i // 2, 8 * t, i + t * t, t - i] for i in range(4) for t in range(15)],
        dtype=float,
    )


class TransferChecks(unittest.TestCase):
    def test_same_target_exact_horizon_and_keys(self):
        fast, slow, n = paired(sample()[::-1])
        self.assertEqual(n, 28)
        self.assertEqual(len(slow.target), 16)
        self.assertTrue(slow.pairs.all())
        np.testing.assert_array_equal(fast.meta, slow.meta)
        np.testing.assert_array_equal(fast.target, slow.target)
        np.testing.assert_array_equal(slow.target[0], [48, 4])
        self.assertEqual(slow.own[0, 0], 48)
        self.assertEqual(fast.own[0, 0], 56)

    def test_no_odd_samples_or_future_in_probe(self):
        a = sample()
        fast, slow, _ = paired(a)
        a[a[:, 4] % 16 != 0, 5] += 500
        b, c, _ = paired(a)
        self.assertFalse(np.array_equal(fast.own, b.own))
        np.testing.assert_array_equal(slow.own, c.own)
        np.testing.assert_array_equal(slow.context, c.context)
        a[a[:, 4] > 32, 5] += 10
        _, d, _ = paired(a)
        np.testing.assert_array_equal(slow.own[0], d.own[0])
        np.testing.assert_array_equal(slow.context[0], d.context[0])
        self.assertFalse(np.array_equal(slow.target[0], d.target[0]))

    def test_missing_tick_or_duplicate_rejected(self):
        a = sample()
        for invalid in (np.delete(a, 5, axis=0), np.vstack([a, a[0]])):
            with self.assertRaises(ValueError):
                paired(invalid)

    def test_round_weighting_and_missing_support(self):
        rnd = np.array([0, 0, 0, 1])
        x = np.zeros((4, 3))
        y = x.copy()
        y[-1] = 10
        result = summarize(rnd, x, y)
        self.assertEqual(result, summarize(rnd, x, y))
        score = result["scores"][0]
        self.assertEqual(score["round_gap"], 5)
        self.assertEqual(score["probe"], 2.5)
        self.assertEqual(score["worse"], 1)
        self.assertIsNone(summarize(rnd[:1], x[:1], y[:1])["scores"][0]["interval"])
        self.assertEqual(summarize(rnd[:0], x[:0], y[:0])["scores"], [])
        with self.assertRaises(ValueError):
            summarize(rnd, x, y[:-1])


if __name__ == "__main__":
    unittest.main()
