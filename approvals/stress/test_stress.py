"""Independent checks for the review capacity exercise. Run python3 -m unittest -v."""
import csv
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import stress


def dynamic(matrix):
    # For each possible target and every achievable total, keep the lowest
    # number of touched tasks needed. No sorting or greedy choices.
    best = {}
    for trial in range(4):
        cost = {0: 0}
        for values in matrix.values():
            new = {}
            for total, n in cost.items():
                for x in set(values):
                    k = n + int(x != values[trial])
                    new[total + x] = min(new.get(total + x, k), k)
            cost = new
        for total, n in cost.items():
            best[total] = min(n, best.get(total, n))
    return best


def brute(matrix):
    choices = []
    for row in matrix.values():
        versions = {tuple(row)}
        for i, j in combinations(range(4), 2):
            new = list(row)
            new[i], new[j] = row[j], row[i]
            versions.add(tuple(new))
        choices.append(versions)
    possible = {}
    for candidate in product(*choices):
        n = sum(tuple(before) != after for before, after in zip(matrix.values(), candidate))
        possible[n] = max(possible.get(n, 0), max(map(sum, zip(*candidate))))
    return [max(possible[i] for i in possible if i <= k) for k in range(len(possible))]


def apply(matrix, row):
    working = {case: list(counts) for case, counts in matrix.items()}
    changed = set()
    for pair in filter(bool, row["swaps"].split("|")):
        case, trials = pair.split(":")
        a, b = [int(x) - 1 for x in trials.split(">")]
        if case in changed or a == b or b != row["target"] - 1 or a not in range(4) or b not in range(4):
            raise ValueError("Invalid swap")
        changed.add(case)
        values = working[case]
        values[a], values[b] = values[b], values[a]
    return changed, working


class Bounds(unittest.TestCase):
    def test_dynamic_all_budgets(self):
        for agent, group, matrix in stress.panels():
            with self.subTest(agent=agent, group=group):
                best = dynamic(matrix)
                curve = list(stress.frontier(matrix))
                for k, item in enumerate(curve):
                    self.assertEqual(item["allowed"], k)
                    self.assertEqual(item["peak"], max(t for t, n in best.items() if n <= k))
                for cap in range(curve[0]["peak"] - 1, curve[-1]["peak"] + 2):
                    row = stress.breach(curve, cap)
                    least = min((n for t, n in best.items() if t > cap), default=None)
                    self.assertEqual(row["allowed"] if row else None, least)

    def test_all_witnesses(self):
        for _, _, matrix in stress.panels():
            for row in stress.frontier(matrix):
                changed, result = apply(matrix, row)
                self.assertEqual(len(changed), row["used"])
                self.assertLessEqual(len(changed), row["allowed"])
                self.assertEqual(max(stress.totals(result)), row["peak"])
                self.assertEqual(stress.totals(result), tuple(row[t] for t in stress.TRIALS))
                for key in changed:
                    self.assertEqual(sorted(result[key]), sorted(matrix[key]))

    def test_small_exhaustive(self):
        for values in product(range(2), repeat=8):
            sample = {"T001": values[:4], "T002": values[4:]}
            self.assertEqual([x["peak"] for x in stress.frontier(sample)], brute(sample))

    def test_different_target(self):
        sample = {"T001": (10, 0, 0, 0), "T002": (2, 6, 0, 0), "T003": (1, 5, 0, 0)}
        first, second, third, fourth = stress.frontier(sample)
        self.assertEqual((first["target"], first["peak"]), (1, 13))
        self.assertEqual((second["target"], second["peak"]), (2, 21))
        self.assertEqual(third["used"], 2)
        self.assertEqual(fourth["peak"], 21)

    def test_no_variation(self):
        curve = list(stress.frontier({"T001": (0, 0, 0, 0), "T002": (2, 2, 2, 2)}))
        self.assertEqual(len(curve), 1)
        self.assertIsNone(stress.breach(curve, 2))
        self.assertEqual(stress.breach(curve, 1)["allowed"], 0)

    def test_order_and_tie(self):
        sample = {"T002": (2, 1, 0, 1), "T001": (0, 1, 2, 1)}
        a = list(stress.frontier(sample))
        self.assertEqual(a, list(stress.frontier(dict(reversed(list(sample.items()))))))
        self.assertEqual(a[1]["swaps"], "T001:3>1")

    def test_input_limits(self):
        for sample in ({}, {"T001": [2, 1]}, {"T003": [0, -1, 0, 0]},
                       {"T001": [1.5] * 4}, {"T001": [True] * 4},
                       {"T001": [1000001] * 4}, {"client": [1] * 4}):
            with self.assertRaises(ValueError):
                list(stress.frontier(sample))
        for cap in (-1, 2.5, True):
            with self.assertRaises(ValueError):
                stress.breach([], cap)

    def test_local_counts(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "input.csv"
            head = ",".join(stress.TRIALS) + "\n"
            for value in ("", "1,2,3,4", head, head + "1,2,3,\n", head + "+1,1,1,1",
                          head + "1,2,3,4,5", head + "1,2,3,4\n\n", head + "1,2,3,4\n" * 501):
                f.write_text(value, encoding="utf-8")
                with self.assertRaises(ValueError):
                    stress.custom(f)
            f.write_text(head + "2,1,1,2\n2,3,2,2\n", encoding="utf-8")
            self.assertEqual(stress.custom(f), {"T001": (2, 1, 1, 2), "T002": (2, 3, 2, 2)})

    def test_public_files(self):
        for name, rows in stress.datasets().items():
            with (stress.HERE / name).open(encoding="utf-8", newline="") as stream:
                self.assertEqual(list(csv.DictReader(stream)), [{k: str(x) for k, x in r.items()} for r in rows])
            self.assertEqual((stress.HERE / name).read_bytes(), stress.encode(rows))

    def test_four_equal_totals(self):
        matrix = next(m for a, g, m in stress.panels() if a.startswith("claude") and g == "passing")
        self.assertEqual(stress.totals(matrix), (97,) * 4)
        self.assertEqual([r["peak"] for r in stress.frontier(matrix)], [97, 98, 99, 100, 101, 101, 101])

    def test_179(self):
        matrix = next(m for a, g, m in stress.panels() if a == stress.AGENTS[1] and g == "all")
        self.assertEqual(matrix["T096"], (2, 0, 2, 3))
        curve = list(stress.frontier(matrix))
        self.assertEqual(stress.totals(matrix), (171, 179, 175, 171))
        self.assertEqual(stress.breach(curve, 180)["swaps"], "T096:4>2")
        self.assertEqual(stress.breach(curve, 182)["allowed"], 2)


if __name__ == "__main__":
    unittest.main()
