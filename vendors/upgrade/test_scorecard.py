"""Independent cross-check of the 66 replacements and input contract."""
import unittest
from math import comb
from pathlib import Path
import csv
from itertools import product
from collections import Counter
import scorecard as sc

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_examples(self):
        for name, queue, errors, regress in (("one", 1, 2, "D75"), ("five", 5, 0, "R94")):
            t = sc.compare((HERE / (name + ".csv")).read_text())
            self.assertEqual((t["first_correct"], t["current"]["correct"], t["upgrade"]["correct"]), (9, 9, 10))
            self.assertEqual(t["current"]["review"], ["K37", "D75", "G53", "N27"])
            self.assertEqual(t["current"]["unsupported_approval"], ["C28"])
            self.assertEqual(len(t["upgrade"]["review"]), queue)
            self.assertEqual(t["upgrade"]["wrong_agreements"], errors)
            self.assertEqual(len(t["fixed"]), 2)
            self.assertEqual(t["regressed"], [regress])

    def test_evidence(self):
        r = sc.compare((HERE / "one.csv").read_text())
        self.assertEqual(r["upgrade"]["unsupported_approval"], ["C28"])
        self.assertEqual(r["upgrade"]["wrong_rejection"], ["D75"])
        self.assertIn("D75", r["left_review"])
        self.assertIn("C28", sc.compare((HERE / "five.csv").read_text())["entered_review"])

    def test_exhaustive(self):
        key = {r["id"]: r["decision"] for r in read("answer-key.csv")}
        byid = lambda n: {r["id"]: r["decision"] for r in read(n)}
        a, b = byid("trial-first.csv"), byid("trial-loading.csv")
        self.assertEqual({i for i in key if a[i] != key[i]}, {"C28", "K37", "D75"})
        self.assertEqual({i for i in key if b[i] != key[i]}, {"C28", "G53", "N27"})
        results = read("results.csv")
        table = {frozenset([x["wrong_1"], x["wrong_2"]]): x for x in results}
        self.assertEqual(len(table), 66)
        self.assertEqual(len(results), 66)
        for option in product("YN", repeat=len(key)):
            c = dict(zip(key, option))
            wrong = {i for i in key if key[i] != c[i]}
            if len(wrong) != 2:
                continue
            row = table.pop(frozenset(wrong))
            review = {i for i in key if a[i] != c[i]}
            missed = wrong - review
            self.assertEqual(set(row["review_ids"].split()), review)
            self.assertEqual(set(row["wrong_agreement_ids"].split()), missed)
            self.assertEqual(int(row["wrong_agreements"]), len(missed))
            self.assertEqual(int(row["review"]), len(review))
            self.assertEqual(2 * len(missed) + len(review), 5)
            self.assertEqual(int(row["unsupported_approvals"]), sum(key[i] == "N" for i in missed))
            self.assertEqual(int(row["wrong_rejections"]), sum(key[i] == "Y" for i in missed))
            fixed = sum(c[i] == key[i] != b[i] for i in key)
            self.assertEqual((int(row["fixed"]), int(row["regressed"])), (fixed, fixed - 1))
            groups = sorted((r["task"], r["decision"]) for r in read("answer-key.csv") if r["id"] in wrong)
            match = fixed == 2 and groups == [("H", "N"), ("M", "Y")]
            self.assertEqual(int(row["matched_example"]), int(match))
            if match:
                file = "one.csv" if len(review) == 1 else "five.csv"
                data = sc.parse((HERE / file).read_text())
                self.assertEqual(data, {i: (key[i], a[i], b[i], c[i]) for i in key})
        self.assertFalse(table)

    def test_counts(self):
        r = read("results.csv")
        self.assertEqual(Counter(x["review"] for x in r), {"1": comb(3, 2), "3": 3 * 9, "5": comb(9, 2)})
        self.assertEqual(Counter(x["review"] for x in r if x["regressed"] == "1"),
                         {"1": 2, "3": 11, "5": 14})
        self.assertEqual(sum(int(x["matched_example"]) for x in r), 2)
        self.assertEqual(sc.matrix(), (HERE / "results.csv").read_text())

    def test_one_file(self):
        for k, a, b, c in product("YN", repeat=4):
            t = sc.compare(sc.HEAD + "\nCase," + ",".join([k, a, b, c]))
            self.assertEqual(t["upgrade"]["wrong_agreements"], int(k != a == c))
            self.assertEqual(bool(t["left_review"]), a != b and a == c)
            self.assertEqual(bool(t["entered_review"]), a == b and a != c)

    def test_formats(self):
        src = (HERE / "five.csv").read_text()
        self.assertEqual(sc.compare(src), sc.compare("\ufeff" + src.replace("\n", "\r\n")))
        self.assertEqual(sc.compare(src), sc.compare(src.rstrip()))

    def test_invalid(self):
        line = "item,N,Y,Y,N"
        for bad in ["", "x", "1a,N,Y,Y,N", "a,1,1,1,1", " A,N,Y,Y,N", "a,Y,,N,N",
                    "a,N,N,Y", "A,N,Y,Y,N\n", "=A,N,N,N,N", line + "\n" + line.upper(),
                    line + "\n" + line, '<b>,N,Y,Y,N', 'a,N,Y,N,Y,', "x"*33 + ",Y,Y,Y,Y"]:
            with self.assertRaises(ValueError):
                sc.parse(sc.HEAD + "\n" + bad + "\n")
        for bad in [sc.HEAD, "id,key,first,upgrade,current\n" + line, "a" * 500001]:
            with self.assertRaises(ValueError):
                sc.parse(bad)

    def test_limit(self):
        lines = [f"Case{n},N,N,Y,N" for n in range(5001)]
        self.assertEqual(sc.compare("\n".join([sc.HEAD] + lines[:-1]))["cases"], 5000)
        with self.assertRaises(ValueError):
            sc.parse("\n".join([sc.HEAD] + lines))


if __name__ == "__main__":
    unittest.main()
