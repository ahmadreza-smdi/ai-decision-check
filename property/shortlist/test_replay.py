"""Offline integrity and decision checks. Uses the standard library only."""
import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
import compare_ids as pairs
import replay

HERE = Path(__file__).resolve().parent
RANKS = HERE / "results/ranks.csv"


class TestListing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all = list(replay.reproduce())

    def test_every_listing(self):
        self.assertEqual(len(self.all), 4)
        for _, _, order in self.all:
            self.assertEqual([r for r, _, _ in order], list(range(1, 901)))
            self.assertEqual(sorted(k for _, k, _ in order), list(range(100, 1000)))
            self.assertEqual(order, sorted(order, key=lambda x: (-float(x[2]), x[1])))

    def test_published_ranks(self):
        replay.check(self.all, HERE / "results/case357.csv")
        self.assertEqual([next(r for r, k, _ in order if k == 357)
                          for _, _, order in self.all], [1, 762, 1, 506])

    def test_all_scores(self):
        # Canonical score ledger. Each line gives language, digit set, rank, ID and score.
        lines = [f"{lang},{script},{rank},{key},{score}\n"
                 for lang, script, order in self.all for rank, key, score in order]
        self.assertEqual(hashlib.sha256("".join(lines).encode()).hexdigest(), "9542fa1463e93921993b3367d75b6e7ce12b46ec95618751d22a19f792cf279f")

    def test_modified_input(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "bad.html"
            p.write_bytes(replay.SOURCE.read_bytes().replace(b'application/octet-stream">',
                                                            b'application/octet-stream">AAAA', 1))
            with self.assertRaises(ValueError):
                replay.read_vectors(p)

    def test_wrong_table(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "bad.csv"
            p.write_bytes((HERE / "results/case357.csv").read_bytes().replace(
                b"357,762,762,", b"357,762,763,", 1))
            with self.assertRaises(ValueError):
                replay.check(self.all, p)

    def test_cutoff_tie(self):
        a, b = pairs.read(RANKS, "ar")
        self.assertEqual(b[756], (24, 25))
        with self.assertRaises(ValueError):
            pairs.included(b, 24)
        self.assertIn(756, pairs.included(b, 25))

    def test_paired_ids(self):
        with (HERE / "results/paired_ids.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1800)
        for lang, script in pairs.VARIANTS.items():
            a, b = pairs.read(RANKS, lang)
            self.assertEqual([(x["variant"], int(x["source"]), int(x["before_best"]),
                               int(x["before_worst"]), int(x["after_best"]), int(x["after_worst"]))
                              for x in rows if x["language"] == lang],
                             [(script, n, *a[n], *b[n]) for n in pairs.IDS])

    def test_earliest_limits(self):
        for lang, expected in [("ar", [105, 554, 554, 447, 107, 107, 239]),
                               ("fa", [122, 612, 613, 471, 141, 142, 146])]:
            a, b = pairs.read(RANKS, lang)
            rows = pairs.compare(a, b)
            self.assertEqual(list(rows[-1].values()), expected)
            # Search all smaller cutoffs to check the order statistic.
            self.assertTrue(all(sum(hi <= i for _, hi in b.values()) < expected[1]
                                for i in range(1, expected[0])))
            for r in rows:
                self.assertEqual(r["retained"] + r["lost"], r["before"])
                self.assertEqual(r["retained"] + r["gained"], r["after"])
                self.assertEqual(r["before"] + r["gained"] + r["neither"], 900)

    def test_example_in_context(self):
        from statistics import median
        for language, n, typical, tail in [("ar", 554, 29, 10), ("fa", 612, 38, 25)]:
            a, b = pairs.read(RANKS, language)
            selected = pairs.included(a, 10)
            self.assertEqual(len(selected), n)
            for bound in (0, 1):
                positions = [b[k][bound] for k in selected]
                self.assertEqual(median(positions), typical)
                self.assertEqual(sum(v >= b[357][bound] for v in positions), tail)

    def test_missing_or_repeated(self):
        lines = RANKS.read_text(encoding="utf-8").splitlines()
        subset = [lines[0]] + [l for l in lines if l.startswith(
            ("ar,roof,ascii,ascii,", "ar,roof,arabic,ascii,"))]
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "test.csv"
            for altered in (subset[:-1], subset + [subset[-1]]):
                p.write_text("\n".join(altered), encoding="utf-8")
                with self.assertRaises(ValueError):
                    pairs.read(p, "ar")


if __name__ == "__main__":
    unittest.main()
