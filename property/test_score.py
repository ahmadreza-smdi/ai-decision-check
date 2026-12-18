"""Run python3 -B -m unittest discover -s property from the repository root."""
import itertools
import json
import unittest

import score
import verify


class TestPhotoDecision(unittest.TestCase):
    def test_demo(self):
        counts = verify.verify()
        self.assertEqual(counts["2"]["source_only_maximum"], 2)
        self.assertEqual(counts["4"]["rules_by_score_source_only"], {2: 4})
        self.assertEqual(counts["4"]["shortcut_mistakes"], ["C", "D"])

    def test_assigned_order(self):
        self.assertEqual(score.pairs("357-852-07"), (
            ("357", "852"), ("357", "357"), ("852", "852"), ("852", "357")))
        self.assertEqual(len({score.pairs(f"357-852-{k:02d}") for k in range(24)}), 24)

    def test_decisions(self):
        for k in range(24):
            code = f"357-852-{k:02d}"
            rows = score.pairs(code)
            for actions in itertools.product(("LINK", "CHECK", "OTHER", "NONE"), repeat=4):
                data = score.score(code, actions)
                counts = score.verify(json.dumps(data).encode())
                self.assertEqual(sum(counts.values()), 4)
                mismatches = [v for (a, b), v in zip(rows, actions) if a != b]
                matches = [v for (a, b), v in zip(rows, actions) if a == b]
                self.assertEqual(counts, {
                    "correct": matches.count("LINK") + mismatches.count("CHECK"),
                    "wrong_attachment": mismatches.count("LINK"),
                    "unnecessary_review": matches.count("CHECK"),
                    "other": actions.count("OTHER"),
                    "missing": actions.count("NONE"),
                })

    def test_invalid(self):
        for code in ("101-101-11", "100-999-24", "100-010-00", None, "101-202-09x"):
            with self.assertRaises(ValueError):
                score.pairs(code)
        for actions in (["LINK"] * 3, ["CHECK"] * 5, ["CHECK"] * 3 + ["OK"]):
            with self.assertRaises(ValueError):
                score.score("357-852-07", actions)
        for raw in (b"[]", b"{}", b"x" * 16385, b'{"code":1,"code":2}', b"null", b"\xff"):
            with self.assertRaises(ValueError):
                score.verify(raw)

    def test_bad_exports(self):
        original = score.score("357-852-07", ["LINK", "CHECK", "OTHER", "NONE"])
        for field, value in (("correct", False), ("missing", 1.0), ("other", 2), ("unknown", 0)):
            edited = {**original, "counts": {**original["counts"], field: value}}
            with self.assertRaises(ValueError):
                score.verify(json.dumps(edited).encode())
        original["records"][0]["source"] = "101"
        with self.assertRaises(ValueError):
            score.verify(json.dumps(original).encode())


if __name__ == "__main__":
    unittest.main()
