"""Run in this directory with python3 -B -m unittest -v."""
import copy
import unittest
import repeat as r


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = r.source().read_bytes()
        cls.rows = r.input_rows(cls.raw)
        cls.tables = r.tables(cls.rows)

    def test_bytes(self):
        for name, records in self.tables.items():
            self.assertEqual((r.HERE / name).read_bytes(), r.render(records))

    def test_membership(self):
        self.assertEqual(len(self.rows), 1824)
        self.assertEqual(len(self.tables['groups.csv']), 456)
        for t in self.tables['tiers.csv']:
            self.assertEqual(sum(t[f'passed_{i}'] for i in range(5)), 114)

    def test_requests(self):
        q = [s for s in self.tables['summary.csv'] if s['unit'] == 'requests']
        self.assertEqual([(t['all_pass'], t['variable'], t['active']) for t in q],
                         [(68, 6, 61), (60, 7, 54), (44, 9, 38), (52, 8, 46)])

    def test_invariants(self):
        for t in self.tables['summary.csv']:
            self.assertEqual(t['short'], t['spare'])
            self.assertEqual(t['short'] + t['exact'] + t['spare'], 12 * t['all_pass'])
            self.assertEqual(t['always_zero'] + t['active'], t['all_pass'])
            self.assertLessEqual(t['variable'], t['active'])
        for t in self.tables['capacity.csv']:
            self.assertLessEqual(t['pooled_gap'], t['fixed_gap'])
            self.assertEqual(t['short'] + t['exact'] + t['spare'], t['tasks'])

    def test_matched_example(self):
        item = next(t for t in self.tables['groups.csv'] if t['agent'] == r.AGENTS[1]
                    and t['passes'] == 4 and t['requests_range'])
        self.assertEqual(item['case'], 'T013')
        self.assertEqual([item['requests_' + str(i)] for i in r.TRIALS], [0, 1, 0, 0])

    def test_transfer(self):
        p = r.capacity([[2, 1, 1, 2], [2, 3, 2, 2]], 1, 2)
        self.assertEqual((p['budget'], p['demand'], p['fixed_gap'], p['pooled_gap']), (4, 4, 1, 0))

    def test_unequal_gaps(self):
        p = r.capacity([[0, 4, 0, 1], [1, 0, 0, 1]], 1, 2)
        self.assertEqual((p['short'], p['spare'], p['fixed_gap'], p['pooled_gap']), (1, 1, 4, 3))

    def test_distinct_pairs(self):
        rows = copy.deepcopy(self.rows)
        rows[0]['requests'] = '1.items|1.items|1.address|2.items'
        t = next(r.group(rows))
        self.assertEqual((t['requests_1'], t['order_actions_1'], t['conversation_1']), (4, 3, 1))

    def test_unchanged_total(self):
        rows = [t for t in self.tables['capacity.csv']
                if t['agent'] == r.AGENTS[0] and t['unit'] == 'requests']
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(t['budget'] == t['demand'] == 97 for t in rows))
        self.assertEqual(sum(t['fixed_gap'] for t in rows), 20)

    def test_order(self):
        self.assertEqual(self.tables, r.tables(self.rows[::-1]))

    def test_corrupt_source(self):
        with self.assertRaises(ValueError):
            r.input_rows(self.raw + b'\n')

    def test_incomplete(self):
        for rows in [self.rows[:-1], self.rows + self.rows[:1], self.rows[456:]]:
            with self.assertRaises(ValueError):
                r.tables(rows)

    def test_invalid(self):
        for key, bad in [('requests', '1.unknown'), ('trial', '5'), ('pass', '0.5')]:
            with self.assertRaises(ValueError):
                r.tables([{**self.rows[0], key: bad}] + self.rows[1:])


if __name__ == '__main__':
    unittest.main()
