"""Run from this directory with python3 -B -m unittest -v."""
import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path

import check

ROOT = Path(__file__).resolve().parent


def oracle(rows, col):
    # Enumerate all fixed rules independently of the grouping algorithm.
    inputs = sorted({r[col] for r in rows})
    labels = {r[1] for r in rows}
    return max(sum(rule[row[col]] == row[1] for row in rows)
               for outputs in itertools.product(labels, repeat=len(inputs))
               for rule in [dict(zip(inputs, outputs))])


def pairs(rows, col):
    return {(a[0], b[0]) for a,b in itertools.combinations(rows, 2)
            if a[1] != b[1] and a[col] == b[col]}


class TestDecisions(unittest.TestCase):
    def test_exhaustive_binary(self):
        for data in itertools.product(list(itertools.product("01", repeat=3)), repeat=4):
            rows = [[str(i), *values] for i, values in enumerate(data)]
            result = check.check(rows, 75)
            self.assertEqual(result["original"]["max_matches"], oracle(rows, 2))
            self.assertEqual(result["revised"]["max_matches"], oracle(rows, 3))
            a, b = pairs(rows, 2), pairs(rows, 3)
            self.assertEqual(result["pairs"], dict(separated=len(a-b),
                still_together=len(a&b), newly_joined=len(b-a)))

    def test_examples(self):
        for lang in ("en", "fa", "ar"):
            for name, x, y in (("recent-note",5,7), ("note-full",7,8),
                               ("note-repair",7,8), ("recent-id",5,8)):
                file = ROOT / "examples" / f"{name}.{lang}.jsonl"
                rows = check.parse(file.read_bytes())
                self.assertEqual(len(rows), 8)
                result = check.check(rows, 90)
                self.assertEqual(result["required"], 8)
                for key, expect in (("original",x),("revised",y)):
                    self.assertEqual(result[key]["max_matches"], expect)
                    self.assertEqual(result[key]["shortfall"], 8-expect)
                if name == "note-repair":
                    self.assertEqual([r[0] for r in rows if r[2] != r[3]], ["Q82-A","Q82-B"])
                    self.assertIn("Q83",rows[-1][3])
                if name == "recent-id":
                    self.assertTrue(all(r[3] == r[2] + "\nID " + r[0] for r in rows))

    def test_exact(self):
        raw = [["a","A","é"], ["b","B","e\u0301"], ["c","B","é "], ["d","B","é"],
               ["e","A","é"], ["f","A","é\n"], ["g","a","\u2028"]]
        rows = check.parse(("\ufeff" + "\r\n".join(
            json.dumps(r, ensure_ascii=False) for r in raw)).encode())
        self.assertEqual(rows, raw)
        stats = check.check(rows, 86)
        self.assertEqual(stats["original"], dict(distinct_inputs=5, conflict_groups=1,
            cases_in_conflict=3, max_matches=6, min_misses=1, conflicting_pairs=2, shortfall=1))
        self.assertNotIn("revised", stats)

    def test_boundaries(self):
        rows = [[str(i),str(i%2),"same"] for i in range(check.ROWS)]
        data = "\n".join(map(json.dumps,rows)).encode()
        self.assertEqual(check.check(check.parse(data),0)["original"]["shortfall"],0)
        self.assertEqual(check.check(rows,100)["original"]["shortfall"],2048)
        for p in [-1, 101, 0.1, True]:
            with self.assertRaises(ValueError):
                check.check(rows,p)
        with self.assertRaises(ValueError):
            check.parse(data+b'\n["extra","Q","more"]')

    def test_invalid(self):
        a = b'["a","b","c"]'
        for example in (b'', b'{}', b'[]', b'[', b'\xff', b'["x",null,"t"]',
                        b'["a",1,"b"]', b'["a"," ","b"]', b'["a","x","\\ud800"]',
                        a+b'\n'+a, a+b'\n["x","y","z","s"]', b' '*(check.LIMIT+1)):
            with self.assertRaises(ValueError):
                check.parse(example)

    def test_cli(self):
        for target, code in ((90,1),(87,0),(88,1),(101,2)):
            result = subprocess.run([sys.executable,str(ROOT/"check.py"),"--target",
                str(target),"--fail-below",str(ROOT/"examples/recent-note.en.jsonl")],
                capture_output=True)
            self.assertEqual(result.returncode, code)
            self.assertNotIn(b"Q82",result.stdout+result.stderr)


if __name__ == "__main__":
    unittest.main()
