"""Independent enumeration of pass and fail completions for small trials."""
import itertools as it
import json
from pathlib import Path
import subprocess
import sys
import unittest

from pilot import compare

ROOT = Path(__file__).resolve().parent
LABELS = ["A", "B", "tie", "neither"]


def all_possible(rules, left, right):
    def scores(report):
        result = set()
        for fill in it.product([0, 1], repeat=report.count(None)):
            values = iter(fill)
            trial = [next(values) if v is None else v for v in report]
            disqualified = any(r and not v for r, v in zip(rules, trial))
            result.add(-1 if disqualified else sum(trial))
        return result

    seen = set()
    for a, b in it.product(scores(left), scores(right)):
        if a == b:
            seen.add("neither" if a == -1 else "tie")
        else:
            seen.add("A" if a > b else "B")
    return [k for k in LABELS if k in seen]


def to_text(values, labels):
    return "".join(f"T{i} {labels[v]}\n" for i, v in enumerate(values) if v is not None)


def trials():
    for n in range(1, 4):
        for rules in it.product([0, 1], repeat=n):
            for grades in it.product([0, 1, None], repeat=2*n):
                a, b = grades[:n], grades[n:]
                yield (rules, a, b), [to_text(rules, ["standard", "must"]),
                                      to_text(a, ["fail", "pass"]), to_text(b, ["fail", "pass"])]


class PilotTests(unittest.TestCase):
    def test_examples(self):
        plan, a, b = [(ROOT / "example" / (f + ".tsv")).read_text(encoding="utf-8")
                      for f in ("plan", "a", "b")]
        result = compare(plan, a, b)
        self.assertEqual(result["possible"], ["A", "B"])
        self.assertEqual([x["ids"] for x in result["requests"] if x["decisive"]], [["S10"]])
        for extra, winner in [("S09 pass\nS10 fail", "B"), ("S09 fail\nS10 pass", "A")]:
            full = compare(plan, a + extra, b)
            self.assertEqual((full["A"]["passed"], full["B"]["passed"]), (9, 8))
            self.assertEqual(full["possible"], [winner])

    def test_exhaustive(self):
        count = 0
        for (rules, a, b), texts in trials():
            actual = compare(*texts)
            self.assertEqual(actual["possible"], all_possible(rules, a, b))
            seen = set()
            for group in actual["requests"]:
                choices = []
                side = int(group["supplier"] == "B")
                for ident in group["ids"]:
                    pos = int(ident[1:])
                    self.assertNotIn((side, pos), seen)
                    seen.add((side, pos))
                    self.assertEqual(group["type"], "must" if rules[pos] else "standard")
                    for grade in (0, 1):
                        pair = [list(a), list(b)]
                        self.assertIsNone(pair[side][pos])
                        pair[side][pos] = grade
                        required = all_possible(rules, *pair)
                        self.assertEqual(group[["fail", "pass"][grade]], required)
                        choices.append(len(required))
                self.assertEqual(group["decisive"], len(actual["possible"]) > 1 and max(choices) == 1)
            self.assertEqual(len(seen), a.count(None) + b.count(None))
            count += 1
        self.assertEqual(count, 6174)

    def test_plan_and_reports(self):
        plan = "\ufeffH1\tmust\r\nH2 standard\r\n"
        self.assertEqual(compare(plan, "", "")["possible"], LABELS)
        self.assertEqual(compare("X must\rY standard", "", ""), compare("X must\nY standard", "", ""))
        self.assertEqual(compare(plan, "H1 fail", "H1 fail")["possible"], ["neither"])
        self.assertEqual(compare(plan, "H1 pass\nH2 fail", "H1 pass\nH2 fail")["possible"], ["tie"])
        self.assertEqual(compare(plan, "H1 fail", "H1 pass")["possible"], ["B"])
        self.assertEqual(compare(plan, "H1 pass", "")["B"]["open"], 2)

    def test_invalid_inputs(self):
        for case in [("", "", ""), ("A must\nA standard", "", ""), ("A must\na must", "", ""),
                     ("A must", "a pass", ""), ("=x must", "", ""), ("A pass", "", ""),
                     ("A must", "", "A pass\nA fail"), ("A must", "A ok", ""),
                     ("A must", "B pass", ""), ("A must", "A pass\n\n", ""),
                     ("x" * 41 + " must", "", ""), ("A" * 65537, "", ""),
                     ("A must", "A",""), ("A must", "", "A pass other"),
                     (to_text([1] * 1001, ["standard", "must"]), "", "")]:
            with self.assertRaises(ValueError):
                compare(*case)

    def test_same_id_missing_from_both(self):
        result = compare("A must\nB must", "A pass", "A pass")
        self.assertEqual(result["possible"], LABELS)
        self.assertEqual([s["ids"] for s in result["requests"]], [["B"], ["B"]])

    def test_large_plan(self):
        plan = to_text([1, 0] * 500, ["standard", "must"])
        large = compare(plan, "", "")
        self.assertEqual(len(large["requests"]), 4)
        self.assertEqual(large["possible"], LABELS)

    def test_command_line(self):
        args = [sys.executable, "-B", str(ROOT / "pilot.py")]
        files = [str(ROOT / "example" / (f + ".tsv")) for f in ("plan", "a", "b")]
        self.assertEqual(json.loads(subprocess.check_output(args + files))["planned"], 10)
        run = subprocess.run(args + files[::-1], capture_output=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, b"")


if __name__ == "__main__":
    unittest.main()
