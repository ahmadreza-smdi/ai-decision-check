from pathlib import Path
import tempfile
import unittest

from review import build, details, options, ROOT


class Lookup(unittest.TestCase):
    def test_artifacts_match_original_ranks(self):
        self.assertEqual((ROOT / "review-lookup.csv").read_bytes(), build())
        self.assertEqual((ROOT / "by-request.csv").read_bytes(), details())

    def test_cost_of_one_miss(self):
        # The fourth result is outside a three-result review, inside ten.
        self.assertEqual(5 * 3 + 60, workload(4, 3))
        self.assertEqual(5 * 4, workload(4, 10))
        self.assertEqual(60, workload(4, 0))

    def test_distribution(self):
        import csv
        import io
        from collections import Counter
        data = list(csv.DictReader(io.StringIO(details().decode())))
        for language, counts, seconds in [("fa", (288, 525, 87), 1630), ("ar", (346, 381, 173), 4400)]:
            group = [r for r in data if r["language"] == language]
            diffs = [int(r["seconds_saved_by_shorter"]) for r in group]
            totals = Counter((d > 0) - (d < 0) for d in diffs)
            self.assertEqual((totals[1], totals[0], totals[-1]), counts)
            self.assertEqual(sum(diffs), seconds)
            self.assertEqual(len({r["ascii_id"] for r in group}), 900)
            for row in group:
                rank, k = int(row["rank"]), int(row["short_limit"])
                self.assertEqual(workload(rank, k), int(row["short_seconds"]))
                self.assertEqual(workload(rank, 10), int(row["ten_seconds"]))

    def test_reject_malformed_input(self):
        import csv
        import io
        from review import SOURCE
        rows = list(csv.reader(io.StringIO(SOURCE.read_text())))
        with tempfile.TemporaryDirectory() as work:
            target = Path(work) / "rows.csv"
            for index, value in [(2, rows[2][2]), (1, "ascii"), (4, "11"), (3, "0")]:
                changed = rows[1][:]
                changed[index] = value
                with target.open("w", newline="") as out:
                    csv.writer(out).writerows([rows[0], changed, *rows[2:]])
                with self.assertRaises(ValueError):
                    list(options(target))


def workload(rank, limit):
    for i in range(1, limit + 1):
        if i == rank:
            return i * 5
    return limit * 5 + 60


if __name__ == "__main__":
    unittest.main()
