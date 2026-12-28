from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import register as r

EX = Path(__file__).parent / "examples"


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root / "approved.json"
        self.trusted = self.root / "reference"
        shutil.copytree(EX / "trusted", self.trusted)
        self.receipt = r.freeze(self.trusted, self.file)
        self.saved = self.receipt["reference_sha256"]

    def compare(self, name):
        return r.check(self.file, self.saved, EX / name)

    def test_same_total_wrong_listing(self):
        batch = self.compare("swap")
        self.assertTrue(batch["counts_equal"] and batch["contents_equal"])
        self.assertFalse(batch["assignments_equal"])
        self.assertEqual((batch["retained"], batch["missing"], batch["unexpected"]), (2, 2, 2))
        self.assertEqual({i["id"] for i in batch["issues"]}, {"304", "403"})

    def test_reference_can_move_offline(self):
        shutil.rmtree(self.trusted)
        self.assertTrue(self.compare("rename")["assignments_equal"])
        self.assertEqual(self.compare("missing")["missing"], 2)

    def test_copy_does_not_replace_other_file(self):
        self.assertEqual(self.compare("copy")["unexpected"], 1)
        self.assertIn("extra", {i["issue"] for i in self.compare("copy")["issues"]})

    def test_bad_reference_also_passes(self):
        bad = self.root / "copied.json"
        saved = r.freeze(EX / "swap", bad)["reference_sha256"]
        self.assertEqual(r.check(bad, saved, EX / "swap")["retained"], 4)
        self.assertEqual(self.compare("swap")["retained"], 2)
        with self.assertRaises(ValueError):
            r.check(bad, self.saved, EX / "swap")

    def test_drift_stops_before_reading_batch(self):
        self.file.write_bytes(self.file.read_bytes() + b"\n")
        with patch.object(r, "scan", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                self.compare("swap")

    def test_preserve_multiplicity(self):
        ref = self.root / "copy.json"
        pin = r.freeze(EX / "copy", ref)["reference_sha256"]
        self.assertTrue(r.check(ref, pin, EX / "copy")["assignments_equal"])
        self.assertEqual(r.check(ref, pin, EX / "trusted")["missing"], 1)

    def test_sensitive_names_omitted(self):
        data = self.file.read_text() + json.dumps(self.compare("swap"))
        for token in ("kitchen", ".txt", str(self.trusted), "balcony", "entrance"):
            self.assertNotIn(token, data)
        self.assertEqual(len(json.loads(self.file.read_bytes())[1]), 4)

    def test_keep_saved_copy(self):
        with self.assertRaises(FileExistsError):
            r.freeze(EX / "swap", self.file)
        self.assertEqual(sha256(self.file.read_bytes()).hexdigest(), self.saved)

    def test_reject_nested_paths(self):
        for path in (self.trusted / "register.json", self.trusted / "304" / "data"):
            with self.assertRaises(ValueError):
                r.freeze(self.trusted, path)
            self.assertFalse(path.exists())

    def test_reject_links(self):
        link = self.root / "alias"
        try:
            link.symlink_to(self.file)
        except (NotImplementedError, OSError):
            self.skipTest("Links unavailable")
        with self.assertRaises(ValueError):
            r.check(link, self.saved, EX / "swap")

    def test_invalid_format_even_with_fresh_checksum(self):
        for body in [b"{}", b"\xff", b"[]", b"[" * 1500, r.encode([]), r.encode([("a", "x")]),
                     r.encode([("../", "a" * 64)]), r.encode([("a", "1" * 64, 15)]),
                     r.encode([("a", "b" * 64)]) + b" ", b'["listing-copies-v1", [null]]']:
            with self.subTest(data=body[:20]):
                self.file.write_bytes(body)
                with self.assertRaises(ValueError):
                    r.check(self.file, sha256(body).hexdigest(), EX / "swap")

    def test_register_size(self):
        with patch.object(r, "LIMIT", 30):
            with self.assertRaises(ValueError):
                self.compare("rename")
            with self.assertRaises(ValueError):
                r.freeze(self.trusted, self.root / "too-big")

    def test_rename_is_same_reference(self):
        self.assertEqual(self.receipt, r.freeze(EX / "rename", self.root / "r.json"))

    def test_id_scripts_are_distinct(self):
        (self.trusted / "304").rename(self.trusted / "۳۰۴")
        self.assertEqual(r.check(self.file, self.saved, self.trusted)["changed_ids"], 2)

    def test_empty_reference_cannot_pass(self):
        empty = self.root / "empty"
        empty.mkdir()
        with self.assertRaises(ValueError):
            r.freeze(empty, self.root / "other.json")


if __name__ == "__main__":
    unittest.main()
