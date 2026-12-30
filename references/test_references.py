"""Run with python3 -m unittest discover -s references."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import sys
import unittest
from unittest.mock import patch
import zipfile

import finder
import verify


class Sources(unittest.TestCase):
    def command(self, *args, error=False):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["verify.py", *args]), redirect_stdout(stdout), redirect_stderr(stderr):
            if error:
                with self.assertRaises(SystemExit) as exc:
                    verify.main()
                self.assertEqual(exc.exception.code, 2)
                self.assertFalse(stdout.getvalue())
                return stderr.getvalue()
            verify.main()
            return stdout.getvalue()

    def test_digits(self):
        for value in ("1987", "۱٬۹۸۷", "1,987", "١٩٨٧"):
            self.assertEqual(verify.normal_number(value), "1987")
        self.assertEqual(verify.normal_number("۹۷٫۰۲"), "97.02")
        self.assertEqual(verify.numbers("GPT-4.1 on T013 got 9/10. Seven marks."), ["10", "7", "9"])

    def test_reject_bad_queries(self):
        for value in ("", "4,5", "1,23,456", "45/15", "1e2", "45.", "-45", "45%"):
            with self.assertRaises(ValueError):
                verify.normal_number(value)
        self.assertIn("No match", self.command("--number", "99999", error=True))

    def test_never_guess(self):
        text = self.command("--number", "۴۵")
        self.assertEqual(text.count("--only "), 2)
        for key in ("queues", "extra"):
            self.assertIn("--only " + key, text)
        for ext in ("json", "ris", "bib"):
            self.assertIn("Several findings", self.command("--number", "٤٥", "--format", ext, error=True))
        self.assertIn("No match", self.command("--number", "45", "--only", "context", error=True))

    def test_filter_sources(self):
        for number, name in (("٤٥", "property"), ("3,080", "support")):
            result = self.command("--number", number, "--only", "queues", "--format", "ris")
            self.assertEqual(result, (verify.HERE / "by-result" / ("queues-" + name + ".ris")).read_text(encoding="utf-8"))

    def test_three_additions(self):
        for key, value, source in [("context", "۴۹۵", "benchmark"), ("repeats", "٦٠", "benchmark"),
                                   ("extra", "16", "yeh")]:
            select = ["--only", key] if value == "16" else []
            refs = json.loads(self.command("--number", value, *select, "--format", "json"))
            self.assertEqual({r["id"] for r in refs}, {verify.KEYS[key], verify.KEYS[source]})

    def test_review_peak_and_request_total(self):
        for number in ("۱۸۲", "١٨٠", "179"):
            data = self.command("--number", number, "--format", "ris")
            self.assertEqual(data, (verify.HERE / "by-result/stress.ris").read_text(encoding="utf-8"))
        self.assertIn("Several findings", self.command("--number", "696", "--format", "ris", error=True))

    def test_team_slots(self):
        for number in ("۱۹۳", "١٨٤", "197"):
            data = self.command("--number", number, "--format", "ris")
            self.assertEqual(data, (verify.HERE / "by-result/teams.ris").read_text(encoding="utf-8"))
        for value in ("8", "۱۶", "16", "١٦"):
            self.assertIn("Several findings", self.command("--number", value, "--format", "ris", error=True))
        for key in ("teams", "extra"):
            ris = self.command("--number", "16", "--only", key, "--format", "ris")
            self.assertEqual(ris, (verify.HERE / "by-result" / (key + ".ris")).read_text(encoding="utf-8"))

    def test_import_history(self):
        read = lambda n: (verify.HERE / n).read_text(encoding="utf-8").strip().split("\n\n")
        full = read("works.ris")
        self.assertEqual(len(full), 28)
        self.assertEqual(read("after-nine.ris"), full[9:23])
        self.assertEqual(read("after-23.ris"), full[23:26])
        self.assertEqual(read("after-26.ris"), full[26:27])
        self.assertEqual(read("after-27.ris"), full[27:])

    def test_guard_inputs(self):
        fake = verify.table("references/evidence.csv")
        next(r for r in fake if r["work"] == "context")["sha256"] = "0" * 64
        with patch.object(verify, "table", return_value=fake):
            with self.assertRaisesRegex(ValueError, "Data changed"):
                verify.verify_inputs(["context"], {}, None)

    def test_standalone(self):
        with zipfile.ZipFile(verify.HERE / (finder.NAME + ".zip")) as archive:
            self.assertEqual(archive.namelist(), [finder.NAME + ".html"])
            content = archive.read(finder.NAME + ".html").decode("utf-8")
        self.assertEqual(content, finder.build())
        self.assertEqual(content.count("<article "), 72)
        self.assertNotIn("<script src", content)
        self.assertNotIn("fetch(", content)


if __name__ == "__main__":
    unittest.main()
