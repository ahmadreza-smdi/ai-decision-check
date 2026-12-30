"""Run with python3 -m unittest -v in this directory."""
import contextlib
import io
import itertools
import json
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

import extra


HERE = Path(__file__).resolve().parent
SALES = extra.read_data((HERE / "review-capacity.csv").read_bytes())


class NewReviews(unittest.TestCase):
    def test_skip_even_if_first(self):
        self.assertEqual(extra.additions("AB", "ABCDEF", "BFADCE", 2),
                         (["C", "D"], ["F", "D"]))

    def test_zero_and_full(self):
        self.assertEqual(extra.additions([1], [1], [1], 0), ([], []))
        self.assertEqual(extra.additions([], [1, 2], [2, 1], 2), ([1, 2], [2, 1]))

    def test_bad_capacity(self):
        for k in (-1, 2, 1.0, True):
            with self.assertRaises(ValueError):
                extra.additions("A", "AB", "BA", k)

    def test_mismatched_lists(self):
        for locked, a, b in [("A", "AB", "BC"), ("Z", "AB", "BA"), ("A", "AB", "A")]:
            with self.assertRaises(ValueError):
                extra.additions(locked, a, b, 0)

    def test_duplicate_files(self):
        for args in [("AA", "AB", "BA"), ("A", "ABB", "BA"), ("A", "AB", "BAB")]:
            with self.assertRaises(ValueError):
                extra.additions(*args, 1)
        with self.assertRaises(ValueError):
            extra.choose(SALES + SALES[:1])

    def test_boundary_inclusive_and_relative_to_observation(self):
        example = [dict(id=i, estimate_x100=v, unit_price_x100=100)
                   for i, v in enumerate([80, 81, 119, 120])]
        self.assertEqual(list(extra.labels(example).values()), [1, 0, 0, 1])
        with self.assertRaises(ValueError):
            extra.labels([dict(id=1, estimate_x100=10, unit_price_x100=0)])

    def test_freeze_choices_without_labels(self):
        ranks = [{k: s[k] for k in ("id", "period", "distance_mm", "price_range_x100")} for s in SALES]
        for rule in extra.RULES:
            self.assertEqual(extra.choose(ranks[::-1], rule), extra.choose(SALES, rule))

    def test_missing_labels_never_become_zero(self):
        y = extra.labels(SALES)
        del y[221]
        with self.assertRaises(ValueError):
            extra.score(extra.choose(SALES), y)
        y[221] = None
        with self.assertRaises(ValueError):
            extra.score(extra.choose(SALES), y)

    def test_equal_places_and_no_double_review(self):
        for rule in extra.RULES:
            p = extra.choose(SALES, rule)
            self.assertEqual([len(x["locked"]) for x in p], [5, 11, 9, 4])
            for group in ("keep", "switch"):
                self.assertEqual([len(x[group]) for x in p], [3, 6, 5, 2])
                for x in p:
                    self.assertFalse(set(x[group]) & set(x["locked"]))

    def test_outcomes_and_overlap(self):
        for rule, expected in [("distance", (13, 2, 5, 3, 0)), ("spread", (9, 6, 8, 7, 4))]:
            r = extra.score(extra.choose(SALES, rule), extra.labels(SALES))[-1]
            self.assertEqual((r["initial_errors"], r["keep_errors"], r["switch_errors"],
                              r["shared"], r["shared_errors"]), expected)

    def test_first_group(self):
        p = extra.choose(SALES)[0]
        self.assertEqual(p["locked"], [332, 171, 222, 213, 114])
        self.assertEqual(p["keep"], [196, 378, 216])
        self.assertEqual(p["switch"], [221, 380, 319])
        self.assertEqual(sum(extra.labels(SALES)[i] for i in p["switch"]), 2)

    def test_cutoffs_and_ties(self):
        for first, gains in [("distance", [1, 3, 3]), ("spread", [2, 2, 1])]:
            for rev in (False, True):
                plan = extra.choose(SALES, first, rev)
                actual = [extra.score(plan, extra.labels(SALES, t))[-1]["change"] for t in (10, 20, 30)]
                self.assertEqual(actual, gains)
        self.assertNotEqual(extra.choose(SALES, "spread"), extra.choose(SALES, "spread", True))

    def test_not_always_a_gain(self):
        p = extra.choose(SALES)
        self.assertEqual([r["change"] for r in extra.score(p, extra.labels(SALES, 10))[:-1]],
                         [1, -1, 1, 0])

    def test_exact_draws_by_enumeration(self):
        groups = [([1, 1, 0, 0, 0], 2), ([0, 1, 0], 1)]
        rows = [dict(period=str(i), files=len(y), errors=sum(y), initial=0, initial_errors=0, extra=k)
                for i, (y, k) in enumerate(groups)]
        outcomes = [list(itertools.combinations(y, k)) for y, k in groups]
        counts = Counter(sum(a) + sum(b) for a, b in itertools.product(*outcomes))
        self.assertEqual(extra.reference(rows), {k: Fraction(n, sum(counts.values())) for k, n in counts.items()})

    def test_random_reference_mean(self):
        rows = extra.score(extra.choose(SALES), extra.labels(SALES))
        expectation = sum(Fraction((r["errors"] - r["initial_errors"]) * r["extra"],
                                   r["files"] - r["initial"]) for r in rows[:-1])
        prob = extra.reference(rows)
        self.assertEqual(sum(prob.values()), 1)
        self.assertEqual(sum(k * p for k, p in prob.items()), expectation)

    def test_rebuild(self):
        for name, rows in extra.tables(SALES).items():
            self.assertEqual((HERE / name).read_bytes(), extra.encode(rows))
        with self.assertRaises(ValueError):
            extra.read_data(b"wrong file")


if __name__ == "__main__":
    unittest.main()
