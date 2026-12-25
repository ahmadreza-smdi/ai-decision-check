"""Run python3 -B -m unittest -v test_trial inside this folder."""
from pathlib import Path
import csv
import json
import tempfile
import unittest
from trial import prepare, score, DEFAULT, rows, inputs, tables
from study import outcome
from labels import SCRIPTS, digits

HERE = Path(__file__).resolve().parent


class Trial(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "study"
        self.reply = Path(tmp.name) / "answers.csv"
        prepare(self.folder, DEFAULT)
        self.rows = rows((HERE / "example.csv").read_bytes())

    def trial(self, data):
        with self.reply.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(data)
        return score(self.folder, self.reply)

    def test_recorded_example_values(self):
        result = score(self.folder, HERE / "example.csv")
        self.assertEqual(result, json.loads((HERE / "example.json").read_text()))
        self.assertEqual(result["changes"], dict(in_to_in=155, in_to_out=399,
                                                out_to_in=0, out_to_out=346))
        self.assertEqual(result["per_format"]["ascii"]["first"], 217)

    def test_rows_can_arrive_in_reverse(self):
        result = self.trial(self.rows[:1] + self.rows[:0:-1])
        self.assertEqual(result["changes"]["in_to_out"], 399)

    def test_missing_duplicate_and_bad_header(self):
        for v in (self.rows[:-1], self.rows+[self.rows[1]], self.rows[:-1]+[self.rows[1]],
                  self.rows[1:2]+self.rows[1:], self.rows[:-1]+[["x"]]):
            with self.assertRaises(ValueError):
                self.trial(v)

    def test_bad_requests_and_lists(self):
        for col, val in [(0, ""), (0, "Q"), (1, "UNKNOWN"), (1, "TIMEOUT"),
                         (2, ""), (2, self.rows[1][3]), (11, "UNKNOWN"), (3, "=1+1")]:
            row = self.rows[1].copy()
            row[col] = val
            with self.assertRaises(ValueError):
                self.trial([self.rows[0], row] + self.rows[2:])

    def test_blank_return(self):
        with self.assertRaises(ValueError):
            score(self.folder, self.folder / "return.csv")

    def test_explicit_empty_and_timeout(self):
        data = [self.rows[0]] + [[r[0], "TIMEOUT" if j % 2 else "EMPTY"] +
                               [""]*10 for j, r in enumerate(self.rows[1:])]
        result = self.trial(data)
        self.assertEqual(result["changes"]["out_to_out"], 900)
        for key in ["empty", "timeout"]:
            self.assertEqual(sum(r[key] for r in result["per_format"].values()), 900)

    def test_different_question_or_seed(self):
        for col, val in enumerate(("en", "kitchen", "persian", "persian", 300)):
            settings = list(DEFAULT)
            settings[col] = val
            alt = self.folder.parent / f"run{col}"
            prepare(alt, settings)
            with self.assertRaises(ValueError):
                score(alt, HERE / "example.csv")

    def test_mutated_register(self):
        for n in ("listings.csv", "queries.csv"):
            p = self.folder / n
            before = p.read_bytes()
            p.write_bytes(before.replace(b"0", b"Z", 1))
            with self.assertRaises(ValueError):
                score(self.folder, HERE / "example.csv")
            p.write_bytes(before)

    def test_identity_first(self):
        records = tables(DEFAULT)
        import re
        def number(text):
            return int(re.search(r"\d+", text).group())
        idmap = {number(t): k for k, t in records["listings.csv"][1:]}
        data = [self.rows[0]]
        for k, text in records["queries.csv"][1:]:
            first = idmap[number(text)]
            others = [r for r in idmap.values() if r != first][:9]
            data.append([k, "LIST", first, *others])
        result = self.trial(data)
        self.assertEqual(result["changes"]["in_to_in"], 900)
        for v in result["per_format"].values():
            self.assertEqual(v["first"], 900)

    def test_digits(self):
        self.assertEqual([digits(357, s) for s in SCRIPTS], ["357", "٣٥٧", "۳۵۷"])
        for n in (True, None, 357.0, "357", 99, 1000):
            with self.assertRaises(ValueError):
                digits(n, "ascii")

    def test_invalid_seed(self):
        for n in (-1, True, 2**32):
            with self.assertRaises(ValueError):
                inputs(*DEFAULT[:-1], n)

    def test_boundary_ties(self):
        r = {"best_rank": 9, "worst_rank": 11}
        self.assertEqual([outcome(r, k) for k in (8, 9, 10, 11)], ["out", "tie", "tie", "in"])

    def test_existing_folder_is_preserved(self):
        with self.assertRaises(FileExistsError):
            prepare(self.folder, DEFAULT)
