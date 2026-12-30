import csv
import itertools
from pathlib import Path
import tempfile
import unittest

import teams as tm


class TestTeams(unittest.TestCase):
    def setUp(self):
        self.b = tm.read(tm.HERE / "batches.csv")

    def test_batch_totals(self):
        self.assertEqual(len(self.b), 16)
        self.assertEqual(sum(map(sum, self.b.values())), 2757)
        self.assertEqual(max(map(sum, self.b.values())), 190)

    def test_exhaustive_assignments(self):
        # Give each action one of five coloured stickers. Forget the colours.
        assignments = set()
        for labels in itertools.product(range(5), repeat=5):
            groups = sorted(tuple(i for i, t in enumerate(labels) if t == k) for k in set(labels))
            assignments.add(tuple(groups) + ((5,),))
        self.assertEqual(len(assignments), 52)
        self.assertEqual(len(list(tm.partitions())), 52)
        self.assertEqual(assignments, set(tm.partitions()))

    def test_increasing_width(self):
        self.assertEqual([tm.winners(self.b, w)[0][0] for w in range(1, 6)],
                         [206, 197, 193, 192, 190])

    def test_two_types(self):
        (total, caps, groups), = tm.winners(self.b, 2)
        self.assertEqual((total, caps), (197, (76, 96, 23, 2)))
        self.assertEqual(tm.names(groups), "cancel+items|exchange+return|address|payment")

    def test_no_spare_transfers(self):
        o = list(tm.omissions(self.b))
        self.assertEqual(len(o), 16)
        self.assertTrue(all(v[1] == 1 and v[3] >= v[5] for v in o))
        self.assertEqual([v[-1] for v in o if v[-1]], [5, 1, 1, 4, 8])
        self.assertEqual(o[10], ("gpt-4.1-mini-2025-04-14_3", 1,
                                 "cancel+items|exchange+address|return|payment",
                                 193, "76|64|51|2", 184, "67|72|44|1", 8))

    def test_every_csv_cell(self):
        for name, grid in tm.tables(self.b).items():
            with (tm.HERE / name).open(encoding="utf-8", newline="") as stream:
                self.assertEqual(list(csv.reader(stream)), [list(map(str, r)) for r in grid])

    def test_all_ties(self):
        zeros = {"A": (0,) * 6, "B": (0,) * 6}
        self.assertEqual([len(tm.winners(zeros, w)) for w in range(1, 6)], [1, 26, 46, 51, 52])
        self.assertEqual(len(list(tm.omissions(zeros))), 52)

    def test_different_shortfalls_when_tied(self):
        # Sharing a queue helps only for two types in the same team.
        data = {"A": (4, 0, 0, 0, 0, 0), "B": (0, 4, 0, 0, 0, 0)}
        self.assertEqual({r[-1] for r in tm.omissions(data)}, {0, 4})

    def test_small_example(self):
        b = tm.read(tm.HERE / "example.csv")
        self.assertEqual(sum(b["C"]), 15)
        self.assertTrue(all(q[-1] > 0 for q in tm.omissions(b) if q[0] == "C"))

    def test_malformed_input(self):
        header = "batch," + ",".join(tm.ACTIONS) + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.csv"
            for bad in ["A,2,4,0,3,1", "A,2,4,0,,1,0", "A,0,0,0,0,0,-1",
                        "A,0,0,0,0,0,2.1", "A,0,0,0,0,0,1000000", "=x,0,0,0,0,0,0",
                        "A,0,0,0,0,0,0\nA,0,0,0,0,0,0", ""]:
                p.write_text(header + bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    tm.read(p)
            p.write_text(header.replace("items", "orders") + "A,0,0,0,0,0,0", encoding="utf-8")
            with self.assertRaises(ValueError):
                tm.read(p)

    def test_bad_assignments(self):
        for groups in [((0, 1, 2, 3, 4, 5),), ((0, 1, 2), (3, 3, 4), (5,)), ((0,), (5,)), ()]:
            with self.assertRaises(ValueError):
                tm.profile(self.b, groups)

    def test_bad_width(self):
        for width in [True, -1, 0, 6, 2.2]:
            with self.assertRaises(ValueError):
                tm.winners(self.b, width)

    def test_maximum_and_empty(self):
        with self.assertRaises(ValueError):
            tm.winners({}, 1)
        with self.assertRaises(ValueError):
            tm.winners({i: (0,) * 6 for i in range(501)}, 2)
        self.assertEqual(tm.winners({"A": (999999,) * 6}, 4)[0][0], 5999994)
        with self.assertRaises(ValueError):
            list(tm.omissions({"A": (0,) * 6}))


if __name__ == "__main__":
    unittest.main()
