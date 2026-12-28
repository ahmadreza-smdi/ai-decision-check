from datetime import datetime, timedelta
from fractions import Fraction
from itertools import combinations, product
import csv
import tempfile
import unittest

import numpy as np
from retail import (
    CUTOFFS,
    PERIOD,
    TRAIN,
    END,
    HERE,
    classify,
    read_book,
    snapshot,
    fit,
    scores,
    weights,
    moved,
    points,
    evaluate,
)


class Inputs(unittest.TestCase):
    def reason(self, buyer=1, invoice=1, quantity=1, price=1):
        return classify(
            (invoice, None, None, quantity, datetime(2011, 2, 1), price, buyer, None)
        )

    def test_missing_first(self):
        self.assertEqual(self.reason(buyer=None, invoice="C1"), "missing_id")

    def test_cancelled(self):
        for i in ("C1", " c123", ""):
            self.assertEqual(self.reason(invoice=i), "cancelled_or_missing_invoice")

    def test_quantity(self):
        for q in (0, -1):
            self.assertEqual(self.reason(quantity=q), "nonpositive_or_missing_quantity")

    def test_price(self):
        for price in (-1, 0, None):
            self.assertEqual(self.reason(price=price), "nonpositive_or_missing_price")

    def test_small(self):
        self.assertEqual(self.reason(price=0.001), "positive")

    def test_hash(self):
        with tempfile.TemporaryDirectory() as t:
            path = type(HERE)(t) / "wrong.xlsx"
            path.write_bytes(b"test")
            with self.assertRaises(ValueError):
                read_book(path)


class Window(unittest.TestCase):
    def test_cutoffs(self):
        self.assertEqual(len(CUTOFFS), 10)
        self.assertEqual(str(CUTOFFS[0]), "2011-02-24")
        self.assertEqual(str(CUTOFFS[TRAIN]), "2011-08-11")
        self.assertEqual(CUTOFFS[-1] + PERIOD, END)
        for a, b in zip(CUTOFFS, CUTOFFS[1:]):
            self.assertEqual(a + PERIOD, b)

    def test_edges(self):
        cut = CUTOFFS[TRAIN]
        at = lambda i: cut + timedelta(days=i)
        x, y = snapshot(
            {
                "one": {at(-85): 9, at(-84): 2, at(-1): 3, at(0): 80},
                "two": {at(-1): 1, at(28): 40},
                "three": {at(-7): 8, at(27): 6},
                "four": {at(0): 10},
            },
            cut,
        )
        np.testing.assert_array_equal(x, [[1, 2, 5], [1, 1, 1], [7, 1, 8]])
        np.testing.assert_array_equal(y, [1, 0, 1])

    def test_no_future_features(self):
        cut = CUTOFFS[TRAIN]
        original = {0: {cut - PERIOD: 1}}
        future = {0: {cut - PERIOD: 1, cut: 500}}
        x, y = snapshot(original, cut)
        a, b = snapshot(future, cut)
        np.testing.assert_array_equal(x, a)
        self.assertNotEqual(y[0], b[0])

    def test_repeated_id(self):
        cut = CUTOFFS[TRAIN]
        history = {0: {cut - PERIOD: 1, cut: 1}}
        a, y = snapshot(history, cut)
        b, z = snapshot(history, cut + PERIOD)
        self.assertEqual((a[0, 1], b[0, 1], y[0], z[0]), (1, 2, 1, 0))


class Ranking(unittest.TestCase):
    def test_model_gradient(self):
        x = np.array([[5, 8], [6, 9], [7, 3], [8, 1], [9, 1]])
        y = np.array([1, 1, 0, 1, 0])
        model = fit(x, y)
        design = (np.log1p(x) - model[0]) / model[1]
        residual = 1 / (1 + np.exp(-np.asarray(scores(model, x)))) - y
        self.assertAlmostEqual(sum(residual), 0, places=7)
        np.testing.assert_allclose(design.T @ residual + model[2][1:], 0, atol=1e-7)

    def test_constant(self):
        with self.assertRaises(ValueError):
            fit(np.ones((4, 2)), np.array([0, 1, 1, 0]))

    def test_split_tie(self):
        w = weights([9, 8, 8, 8, 2], 2)
        self.assertEqual(w, [1, Fraction(1, 3), Fraction(1, 3), Fraction(1, 3), 0])
        self.assertEqual(points(w, [1, 1, 0, 1, 1]), Fraction(5, 3))

    def test_invalid_budget(self):
        for k in (0, 4):
            with self.assertRaises(ValueError):
                weights([2, 3, 1], k)

    def test_exhaustive_ties(self):
        for ranking in product(range(3), repeat=5):
            for k in range(1, 6):
                subsets = list(combinations(range(5), k))
                scores = [sum(ranking[i] for i in group) for group in subsets]
                winners = [p for p, v in zip(subsets, scores) if v == max(scores)]
                expected = [
                    Fraction(sum(i in p for p in winners), len(winners))
                    for i in range(5)
                ]
                self.assertEqual(weights(list(ranking), k), expected)

    def test_shift(self):
        a, b = weights([2, 1, 1], 2), weights([2, 2, 0], 2)
        self.assertEqual(moved(a, b), Fraction(1, 2))
        self.assertEqual(moved(a, b), moved(b, a))
        self.assertEqual(moved(a, a), 0)

    def test_model_frozen(self):
        rng = np.random.default_rng(42)
        samples = [
            (rng.integers(1, 18, (220, 3)), rng.integers(0, 2, 220)) for _ in range(10)
        ]
        before = evaluate(samples)
        samples[6] = (samples[6][0], np.ones(220, dtype=int))
        after = evaluate(samples)
        self.assertEqual(
            before["results.csv"].splitlines()[4:],
            after["results.csv"].splitlines()[4:],
        )

    def test_weighted_totals(self):
        with (HERE / "summary.csv").open(encoding="utf-8") as f:
            summary = list(csv.DictReader(f))
        with (HERE / "results.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for item in summary:
            budget = int(item["slots_per_period"])
            group = [x for x in rows if int(x["slots"]) == budget]
            self.assertEqual(len(group), 4)
            for name in (
                "RFM",
                "RF",
                "recent",
                "frequent",
                "shifted_weight",
                "RFM_minus_RF",
            ):
                self.assertAlmostEqual(
                    sum(float(x[name]) for x in group),
                    float(item[name]),
                    delta=0.000003,
                )


if __name__ == "__main__":
    unittest.main()
