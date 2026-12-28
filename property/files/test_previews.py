import unittest

from compare_previews import measure, read, revise


class PreviewSnapshots(unittest.TestCase):
    def setUp(self):
        self.rows = read("Page-images.csv")
        self.changes = read("Nine-charts.csv")

    def test_controlled_change(self):
        updated = revise(self.rows, self.changes)
        self.assertEqual(len(self.rows), 360)
        self.assertEqual(sum(a != b for a, b in zip(self.rows, updated)), 9)
        self.assertEqual(measure(self.rows), (124, 64620, 4794, 59826))
        self.assertEqual(measure(updated), (133, 64620, 3975, 60645))

    def test_rejects_repeated_id(self):
        with self.assertRaisesRegex(ValueError, "repeated ID"):
            revise(self.rows, self.changes + self.changes[:1])

    def test_rejects_wrong_page(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            revise(self.rows, [dict(self.changes[0], page="other")])

    def test_rejects_missing_original(self):
        with self.assertRaisesRegex(ValueError, "Unknown"):
            revise(self.rows, [dict(self.changes[0], id="missing")])

    def test_rejects_bad_fingerprint(self):
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            revise(self.rows, [dict(self.changes[0], sha256="")])

    def test_rejects_unchanged_entry(self):
        with self.assertRaisesRegex(ValueError, "identical"):
            revise(self.rows, self.rows[:1])


if __name__ == "__main__":
    unittest.main()
