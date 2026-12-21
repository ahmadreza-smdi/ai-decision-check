"""Enumerate every binary lookup table independently of the grouping formula."""
import csv
import io
import itertools
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

import retest as rt

HERE = Path(__file__).resolve().parent


def exhaustive(first, second, field):
    targets = 0
    keys = []
    for i, case in enumerate(rt.ORDERS[first] + rt.ORDERS[second]):
        targets |= int(case in ("AA", "BB")) << i
        key = i % 4
        if field is not None:
            key += 4 * int(case[field] == "B")
        keys.append(key)
    scores = []
    for table in range(16 if field is None else 256):
        predictions = sum(((table >> key) & 1) << i for i, key in enumerate(keys))
        scores.append(8 - bin(predictions ^ targets).count("1"))
    return max(scores)


class Retest(unittest.TestCase):
    def test_independent_enumeration(self):
        for first, second in itertools.permutations(range(24), 2):
            row = rt.compare_orders(first, second)
            for field, key in [(None, "position"), (0, "position_listing"), (1, "position_source")]:
                self.assertEqual(row[key], exhaustive(first, second, field), (first, second, key))

    def test_whole_table(self):
        csv_text = (HERE / "retests.csv").read_text(encoding="utf-8")
        lines = list(csv.DictReader(io.StringIO(csv_text)))
        self.assertEqual(len(lines), 552)
        self.assertEqual(lines, [{k: str(v) for k, v in row.items()}
                                 for a in range(24) for row in rt.options(a)])
        self.assertEqual(Counter(r["better_shortcut"] for r in lines),
                         {"6": 48, "7": 192, "8": 312})

    def test_all_starting_orders(self):
        for n in range(24):
            self.assertEqual(len(rt.best(n)), 2)
            self.assertEqual(Counter(r["better_shortcut"] for r in rt.options(n)),
                             {6: 2, 7: 8, 8: 13})
            for r in rt.best(n):
                self.assertEqual((r["position"], r["position_listing"], r["position_source"]),
                                 (4, 6, 6))

    def test_limits(self):
        for n in range(24):
            for r in rt.options(n):
                self.assertEqual(r["position_listing"] + r["position_source"],
                                 r["position"] + 8)
                self.assertEqual(r["position"], sum(rt.answer(x) == rt.answer(y)
                                 for x, y in zip(rt.ORDERS[n], rt.ORDERS[int(r["second"])])) + 4)

    def test_reversed_rows(self):
        result = rt.compare_orders(0, 23)
        self.assertEqual(result["position"], 8)
        self.assertEqual([z["second"] for z in rt.best(0)], ["10", "13"])
        self.assertEqual(rt.compare_orders(0, 7)["position_source"], 8)

    def test_replay(self):
        rows = (HERE / "one-field.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual([json.loads(x) for x in rows], rt.examples(0, 10))

    def test_by_row_pairs(self):
        for pair in itertools.combinations(range(24), 2):
            self.assertEqual(rt.by_row(pair), 8)

    def test_three_suggested_orders(self):
        for i in range(24):
            fixed = [int(z["second"]) for z in rt.best(i)]
            self.assertEqual(rt.by_row([i] + fixed), 8)

    def test_triplet_table(self):
        csv_text = (HERE / "triples.csv").read_text(encoding="utf-8")
        lines = list(csv.DictReader(io.StringIO(csv_text)))
        self.assertEqual(len(lines), 2024)
        self.assertEqual(lines, [{k: str(v) for k, v in row.items()} for row in rt.triples()])
        self.assertEqual(Counter(int(r["field_by_position"]) for r in lines),
                         {8: 96, 9: 320, 10: 576, 11: 960, 12: 72})

    def test_all_triplets_by_explicit_policy(self):
        # At each position, select a field and specify both responses.
        rules = list(itertools.product((0, 1), (0, 1), (0, 1)))
        for orders in itertools.combinations(range(24), 3):
            total = 0
            for cases in zip(*(rt.ORDERS[i] for i in orders)):
                total += max(sum((a if c[col] == "A" else b) == (c in ("AA", "BB"))
                                 for c in cases) for col, a, b in rules)
            self.assertEqual(rt.by_row(orders), total)

    def test_bad_sets(self):
        for orders in [(0, 0, 1), (0,), (), (0, 1, 2, 3), (0, 1, -3), (1, 0, 24)]:
            with self.assertRaises(ValueError):
                rt.by_row(orders)

    def test_bad_pairs(self):
        for pair in [(0, 0), (0, 24), (24, 0), (-1, 0), (None, 1), (False, 2), (0, 1.0)]:
            with self.assertRaises(ValueError):
                rt.examples(*pair)

    def test_code_validation(self):
        for code in ["", "123-123-00", "123-456-24", "123-000-00", "123-456-01\n"]:
            r = subprocess.run([sys.executable, "-B", str(HERE / "retest.py"), "--code", code],
                               capture_output=True)
            self.assertEqual(r.returncode, 2)
        r = subprocess.check_output([sys.executable, "-B", str(HERE / "retest.py"),
                                     "--code", "852-357-00"])
        self.assertEqual([x.split()[0] for x in r.splitlines()[:2]], [b"852-357-10", b"852-357-13"])


if __name__ == "__main__":
    unittest.main()
