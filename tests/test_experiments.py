import sys
import json
import unittest
from fractions import Fraction
from pathlib import Path
import numpy as np
from experiment_witnesses import compare, directed
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES))
class TestExperiments(unittest.TestCase):
    def setUp(self):
        d = json.loads((EXAMPLES / "pairwise.json").read_text())
        self.p = np.array(d["P"])
        self.q = np.array(d["Q"])
    def check_witness(self, p, q, r):
        k = np.array(r["converter"])
        self.assertEqual(k.shape, (p.shape[1], q.shape[1]))
        self.assertTrue((k >= 0).all())
        np.testing.assert_allclose(k.sum(1), 1, atol=1e-9)
        tv = np.abs(p @ k - q).sum(1) / 2
        np.testing.assert_allclose(tv, r["row_tv"], atol=1e-9)
        prior = np.array(r["game"]["prior"])
        payoffs = np.array(r["game"]["payoffs"])
        self.assertAlmostEqual(prior.sum(), 1)
        self.assertTrue((prior >= 0).all() and ((payoffs >= 0) & (payoffs <= 1)).all())
        def value(a):
            return sum(
                max(
                    sum(prior[i] * a[i, j] * u for i, u in enumerate(action))
                    for action in payoffs.T
                )
                for j in range(a.shape[1])
            )
        self.assertAlmostEqual(value(q) - value(p), max(tv))
        self.assertAlmostEqual(max(tv), r["error"])
    def test_pairwise(self):
        r = compare(self.p, self.q, pairs=True)
        self.assertAlmostEqual(r["p_to_q"]["error"], 1 / 6)
        self.assertAlmostEqual(r["q_to_p"]["error"], 1 / 4)
        self.check_witness(self.p, self.q, r["p_to_q"])
        self.check_witness(self.q, self.p, r["q_to_p"])
        self.assertEqual(len(r["pairs"]), 3)
        for row in r["pairs"]:
            self.assertLess(max(row["p_to_q"], row["q_to_p"]), 1e-9)
    def test_exact_certificate(self):
        from exact import verify
        self.assertEqual(verify(), (Fraction(1, 6), Fraction(1, 4)))
    def test_exact_pair_conversions(self):
        from exact import verify_pairs
        self.assertEqual(verify_pairs(), 6)
    def test_identical(self):
        self.assertAlmostEqual(directed(self.p, self.p)["error"], 0)
        self.assertAlmostEqual(directed(self.p, self.p[:, ::-1])["error"], 0)
    def test_lost_information(self):
        a = np.ones((4, 1))
        b = np.eye(4)
        r = compare(a, b)
        self.assertAlmostEqual(r["p_to_q"]["error"], 0.75)
        self.assertAlmostEqual(r["q_to_p"]["error"], 0)
        self.check_witness(a, b, r["p_to_q"])
    def test_random_witnesses(self):
        rng = np.random.default_rng(42)
        for n, m, k in [(1, 2, 4), (2, 4, 2), (3, 3, 5), (4, 2, 3), (5, 5, 4)]:
            p = rng.dirichlet(np.ones(m), n)
            q = rng.dirichlet(np.ones(k), n)
            self.check_witness(p, q, directed(p, q))
            self.check_witness(q, p, directed(q, p))
    def test_curves(self):
        from curves import channels
        r = compare(*channels(3), pairs=True)
        self.assertEqual(len(r["pairs"]), 36)
        self.assertLess(max(max(a["p_to_q"], a["q_to_p"]) for a in r["pairs"]), 1e-9)
        for k in ("p_to_q", "q_to_p"):
            self.assertAlmostEqual(r[k]["error"], 1 / 3)
        with self.assertRaises(ValueError):
            channels(4)
    def test_field_certificate(self):
        from secants import verify_field
        result = verify_field(101)
        self.assertEqual(
            result,
            {
                "states": 10201,
                "pairs": 52025100,
                "coordinate_classes": 5151,
                "differences": 10201,
                "secants": 5050,
                "hits_per_coordinate": 100,
                "cross_success": Fraction(2, 101),
                "error": Fraction(99, 101),
            },
        )
        for q in (0, 1, 2, 4, 9, 15, 3.5):
            with self.assertRaises(ValueError):
                verify_field(q)
    def test_full_secant_converters(self):
        from curves import channels
        from secants import shift
        from itertools import combinations
        for q in (3, 5, 7):
            p, t = (np.rint(c * q).astype(np.int64) for c in channels(q))
            degree = q * (q - 1) // 2
            kernel = np.zeros((q * q, q * q), dtype=np.int64)
            for i in range(q * q):
                a, b = divmod(i, q)
                for r, s in combinations(range(q), 2):
                    u, v = shift(q, r, s)
                    kernel[i, ((a + u) % q) * q + (b + v) % q] += 1
            for source, target, k in ((p, t, kernel), (t, p, kernel.T)):
                np.testing.assert_array_equal(k.sum(1), np.full(q * q, degree))
                scaled = source @ k
                np.testing.assert_array_equal(scaled * target, (q - 1) * target)
                absolute = np.abs(scaled - target * degree).sum(1)
                np.testing.assert_array_equal(absolute, np.full(q * q, 2 * degree * (q - 2)))
    def test_invalid_channels(self):
        for x in (
            [],
            [1],
            [[0.6, 0.6]],
            [[0.1, -0.1, 1]],
            [[float("inf")]],
            [[float("nan")]],
            [[0, 0]],
        ):
            with self.assertRaises(ValueError):
                directed(x, [[1]])
        with self.assertRaises(ValueError):
            directed(self.p, self.q[:2])
    def test_limits(self):
        with self.assertRaises(ValueError):
            compare(self.p, self.q, pairs=True, max_pairs=2)
        with self.assertRaises(ValueError):
            directed(np.ones((600, 1)), np.eye(600))
