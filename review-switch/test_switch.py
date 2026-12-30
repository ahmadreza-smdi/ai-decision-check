from itertools import product
from unittest import TestCase
import unittest
from switch import GROUPS, FIELDS, MAXIMUM, HERE, compare, make_rows, encode


class SwitchTests(TestCase):
    def setUp(self):
        self.items = list(make_rows())
        self.inputs = [[20, 7, 0], [25, 8, 0], [25, 0, 25], [87, 0, 87]]

    def test_examples(self):
        self.assertEqual(len(self.items), 48)
        self.assertEqual(len({(r["example"], r["view"]) for r in self.items}), 48)
        self.assertEqual(encode(), (HERE / "examples.csv").read_bytes())

    def test_property(self):
        r = compare(self.inputs)
        self.assertEqual([r[k] for k in ("min_b", "max_b", "delta_low", "delta_high",
                                         "unresolved_difference", "unresolved_total")],
                         [7, 32, -8, 17, 25, 112])

    def test_known(self):
        self.inputs[2] = [25, 8, 0]
        r = compare(self.inputs)
        self.assertEqual(r["result"], "tie")
        self.assertEqual((r["missed_b_min"], r["missed_b_max"]), (8, 95))

    def test_support(self):
        a, b, c = [r for r in self.items if r["example"] == "support-all-words-pairs"]
        self.assertEqual((a["delta_low"], a["delta_high"]), (-98, 74))
        self.assertEqual((b["delta_low"], b["delta_high"]), (5, 5))
        self.assertEqual((c["missed_b_min"], c["missed_b_max"]), (388, 388))

    def test_unknown_shared_outcomes_cancel(self):
        self.inputs[0] = [20, 0, 20]
        r = compare(self.inputs)
        self.assertEqual((r["delta_low"], r["delta_high"]), (-8, 17))
        self.assertLess(r["min_b"] - r["max_a"], r["delta_low"])

    def test_identical_lists(self):
        result = compare([(100, 0, 100), (0, 0, 0), (0, 0, 0), (2, 0, 2)])
        self.assertEqual(result["result"], "tie")
        self.assertEqual(result["unresolved_difference"], 0)

    def test_different_capacity(self):
        self.inputs[2] = [12, 9, 3]
        r = compare(self.inputs)
        self.assertEqual((r["slots_a"], r["slots_b"], r["result"]), (45, 32, "proposed"))

    def test_boundary(self):
        for errors, unknown, expected in [(7, 1, "current_or_tie"), (8, 4, "proposed_or_tie"),
                                          (7, 0, "current"), (9, 0, "proposed"),
                                          (8, 0, "tie"), (7, 2, "either")]:
            self.inputs[2] = (25, errors, unknown)
            self.assertEqual(compare(self.inputs)["result"], expected)

    def test_order_reversal(self):
        for row in self.items:
            shared, a, b, outside = [[row[g+"_"+f] for f in FIELDS] for g in GROUPS]
            rev = compare([shared, b, a, outside])
            self.assertEqual(rev["delta_low"], -row["delta_high"])
            self.assertEqual(rev["delta_high"], -row["delta_low"])

    def test_wrong_shape(self):
        for bad in [self.inputs[:3], self.inputs*2, self.inputs[:3]+[[1, 0]]]:
            with self.assertRaises(ValueError):
                compare(bad)

    def test_invalid_integer(self):
        for n in (False, None, "20", 20.0, -1, MAXIMUM+1):
            self.inputs[0][0] = n
            with self.assertRaises(ValueError):
                compare(self.inputs)

    def test_no_cases(self):
        with self.assertRaises(ValueError):
            compare([(0, 0, 0)] * 4)

    def test_invalid_total(self):
        self.inputs[2] = [25, 1, 25]
        with self.assertRaises(ValueError):
            compare(self.inputs)

    def test_maximum(self):
        row = compare([(MAXIMUM, 0, MAXIMUM)] * 4)
        self.assertEqual(row["total"], 4*MAXIMUM)
        self.assertEqual(row["delta_high"], MAXIMUM)

    def test_views_are_nested(self):
        for i in range(0, 48, 3):
            current, union, full = self.items[i:i+3]
            self.assertEqual(union["delta_low"], full["delta_high"])
            self.assertLessEqual(current["delta_low"], full["delta_low"])
            self.assertGreaterEqual(current["delta_high"], full["delta_high"])
            self.assertEqual(union["unresolved_difference"], 0)
            self.assertEqual(full["unresolved_total"], 0)
            self.assertEqual(full["slots_a"], full["slots_b"])

    def test_all_small_completions(self):
        # Exhaust every assignment of the unknown cases in groups of up to two.
        valid = [(n, e, u) for n, e, u in product(range(3), repeat=3) if 0 <= e+u <= n]
        tested = 0
        for groups in product(valid, repeat=4):
            if not any(n for n, e, u in groups):
                continue
            r = compare(groups)
            outcomes = set()
            missed = set()
            for s, a, b, o in product(*(range(e, e+u+1) for n, e, u in groups)):
                outcomes.add((s+b) - (s+a))
                missed.add(a+o)
            self.assertEqual(outcomes, set(range(r["delta_low"], r["delta_high"]+1)))
            self.assertEqual(missed, set(range(r["missed_b_min"], r["missed_b_max"]+1)))
            tested += 1
        self.assertEqual(tested, 9999)


if __name__ == "__main__":
    unittest.main()
