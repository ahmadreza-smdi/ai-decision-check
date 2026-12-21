"""Tests for the local order comparison, using the standard library."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import json
import unittest
from compare import build, compare, read_export, study, LABELS

BASE = Path(__file__).parent / "examples"
FIXED = ("LINK", "LINK", "CHECK", "CHECK")


class ScoreComparison(unittest.TestCase):
    def setUp(self):
        self.start = build("357-852-00", FIXED)
        self.end = build("357-852-23", FIXED)

    def test_export_examples(self):
        for name, changed in [("same", 0), ("mixed", 2), ("reversed", 4)]:
            left = read_export((BASE / "first.json").read_bytes())
            right = read_export((BASE / (name + ".json")).read_bytes())
            result = compare(left, right)
            self.assertTrue(result["same_counts"] and result["same_sequence"])
            self.assertEqual(result["changed"], changed)
            self.assertEqual(result["fixed"], result["lost"])
            self.assertEqual(result["fixed"], changed // 2)
            self.assertNotIn("357", json.dumps(result["rows"]))
            self.assertNotIn("852", json.dumps(result["rows"]))

    def test_every_order(self):
        rows = list(study())
        self.assertEqual(len({row["cases"] for row in rows}), 24)
        self.assertEqual(Counter(row["correct"] for row in rows), {0: 4, 2: 16, 4: 4})
        others = [r for r in rows if not r["original"] and r["same_counts"]]
        self.assertEqual(Counter(r["changed"] for r in others), {0: 3, 2: 8, 4: 4})

    def test_every_reference_with_two_correct_and_two_attach(self):
        # Keep positions fixed. For each possible reference sequence with
        # two correct, one wrong attachment and one unnecessary review,
        # test the other 23 orders.
        refs = 0
        for replies in set(permutations(FIXED)):
            runs = [build(f"357-852-{i:02d}", replies) for i in range(24)]
            for i, left in enumerate(runs):
                if left["counts"]["correct"] != 2:
                    continue
                refs += 1
                bucket = Counter(compare(left, right)["changed"] for j, right
                                 in enumerate(runs) if j != i and left["counts"] == right["counts"])
                self.assertEqual(bucket, {0: 3, 2: 8, 4: 4})
        self.assertEqual(refs, 96)

    def test_all_one_run_outputs(self):
        for i in range(24):
            for replies in product(LABELS, repeat=4):
                run = build(f"999-100-{i:02d}", replies)
                self.assertEqual(read_export(json.dumps(run).encode()), run)
                self.assertEqual(sum(run["counts"].values()), 4)
                comparison = compare(run, run)
                self.assertEqual((comparison["moved"], comparison["changed"]), (0, 0))

    def test_match_keys_not_positions(self):
        flipped = build("852-357-00", FIXED[::-1])
        result = compare(self.start, flipped)
        self.assertFalse(result["same_sequence"])
        self.assertEqual([result["changed"], result["moved"]], [0, 4])
        with self.assertRaises(ValueError):
            compare(self.start, build("357-900-00", FIXED))

    def test_other_is_not_silence(self):
        run = build("357-852-23", ["OTHER", "NONE", "NONE", "LINK"])
        report = compare(self.start, run)
        self.assertEqual(report["second"]["other"], 1)
        self.assertEqual(report["second"]["missing"], 2)
        self.assertEqual(report["second"]["correct"] - report["first"]["correct"],
                         report["fixed"] - report["lost"])
        self.assertIn("different_error", [x["change"] for x in report["rows"]])

    def test_invalid(self):
        raw = json.dumps(self.start)
        for text in [raw + "x", raw.replace('"correct": 2', '"correct": 2.0'),
                     raw.replace('"wrong_attachment": 1', '"wrong_attachment": true'),
                     raw.replace('"missing": 0', '"missing": 0, "missing": 0'),
                     raw.replace('"missing": 0', '"missing": -0'), raw.replace('357', '000'),
                     raw.replace('852', '357'), raw.replace('"LINK"', '"IGNORED"', 1),
                     raw.replace('852-00', '852-01'), raw.replace('852-00', '852-24'),
                     raw.replace('852-00', '852-０1'), raw.replace('property-photos/1', 'test'),
                     raw.replace('"code"', '"name":"sample","code"'), 'null', ' ' * 16385]:
            with self.assertRaises(ValueError):
                read_export(text.encode())
        self.assertEqual(read_export(raw.encode("utf-8-sig")), self.start)


if __name__ == "__main__":
    unittest.main()
