"""Boundary checks and independent tests of the supplied tables."""
from fractions import Fraction
from itertools import combinations
import unittest

from queues import RULES, ROOT, calculate, cents, encode, grade, load, queue, signals


def example(i, score, estimate=100):
    return dict(id=i, distance=score, estimate=estimate)


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.rows = [example(4, 1), example(3, 5), example(2, 5), example(1, 8)]
        self.targets = {1: 80, 2: 100, 3: 50, 4: 100}

    def test_limit_rounds_down(self):
        self.assertEqual(queue(self.rows, "distance", 20)[1], 0)
        self.assertEqual(queue(self.rows, "distance", 30)[1], 1)

    def test_tie_break(self):
        ordered, count = queue(self.rows, "distance", 50)
        self.assertEqual([r["id"] for r in ordered[:count]], [1, 2])

    def test_tie_bounds(self):
        ordered, count = queue(self.rows, "distance", 50)
        t = grade(ordered, count, self.targets, "distance", 20)
        self.assertEqual((t["flagged"], t["low"], t["high"]), (1, 1, 2))
        self.assertEqual(t["random"], Fraction(1))

    def test_all_tied_bounds(self):
        data = [example(i, 1) for i in range(1, 5)]
        for size in range(5):
            out = grade(data, size, self.targets, "distance", 20)
            counts = [sum(i in (1, 3) for i in subset) for subset in combinations(self.targets, size)]
            self.assertEqual((out["low"], out["high"]), (min(counts), max(counts)))

    def test_inclusive_and_direction(self):
        data = [example(1, 9, 80), example(2, 6, 120), example(3, 4, 119)]
        out = grade(data, 3, {1: 100, 2: 100, 3: 100}, "distance", 20)
        self.assertEqual((out["large"], out["below_sale"], out["above_sale"]), (2, 1, 1))

    def test_invalid_denominator(self):
        with self.assertRaises(ValueError):
            grade([example(1, 5)], 1, {1: 0}, "distance", 20)

    def test_invalid_cutoff(self):
        for x in (0, 101, 2.5, True):
            with self.assertRaises(ValueError):
                grade(self.rows, 1, self.targets, "distance", x)

    def test_bad_rule(self):
        for key in ("actual", "error_sales", "period", "unknown"):
            with self.assertRaises(ValueError):
                queue(self.rows, key, 20)

    def test_invalid_capacity(self):
        for x in (-1, 101, 2.5, True):
            with self.assertRaises(ValueError):
                queue(self.rows, "distance", x)

    def test_price(self):
        self.assertEqual(cents("32.1"), 3210)
        for x in ("-1", "3.111", "Infinity", "NaN"):
            with self.assertRaises(ValueError):
                cents(x)

    def test_prior_only(self):
        c = load("cases.csv")[0]
        rows = [r for r in load("evidence.csv") if r["test_id"] == c["id"]]
        rows[0]["period"] = c["period"]
        with self.assertRaises(ValueError):
            signals(c, rows)

    def test_hide_outcomes(self):
        events = load("evidence.csv")
        for c in load("cases.csv"):
            evidence = [r for r in events if r["test_id"] == c["id"]]
            blinded = {k: v for k, v in c.items() if k != "actual" and "error" not in k}
            self.assertEqual(signals(c, evidence), signals(blinded, evidence))

    def test_aggregate(self):
        results = calculate()["results.csv"]
        self.assertEqual(len(results), len(RULES)*9)
        for row in results:
            self.assertLessEqual(row["low"], row["flagged"])
            self.assertLessEqual(row["flagged"], row["high"])
            self.assertEqual(row["flagged"] + row["missed"], row["large"])
            self.assertEqual(row["flagged"], row["above_sale"] + row["below_sale"])
            self.assertLessEqual(row["high"], row["reviews"])

    def test_byte_rebuild(self):
        for filename, rows in calculate().items():
            self.assertEqual((ROOT / filename).read_bytes(), encode(rows))


if __name__ == "__main__":
    unittest.main()
