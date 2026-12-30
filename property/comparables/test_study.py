"""Unit tests use made-up sales. Test reproducibility with study.py and the UCI ZIP."""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import study as s


def sale(i, date, place, price):
    return s.Sale(i, date, (0, place), Fraction(price))


class Rules(unittest.TestCase):
    def setUp(self):
        self.target = sale(99, 4, 0, 29)
        self.sales = [sale(1, 1, 0, 14), sale(2, 2, 0, 19), sale(3, 2, 0, 35),
                      sale(4, 1, 1, 47), sale(5, 1, 2, 30), sale(6, 1, 3, 66)]

    def select(self, **kw):
        return s.score(self.sales, self.target, 3, **kw)

    def test_strictly_earlier(self):
        before = self.select()
        self.sales.extend([sale(7, 4, 0, 1000), sale(8, 5, 0, 1000)])
        self.assertEqual(self.select(), before)

    def test_held_out_price(self):
        a = self.select()
        self.target = replace(self.target, price=Fraction(100))
        self.assertEqual(a['predicted'], self.select()['predicted'])
        self.assertNotEqual(a['error'], self.select()['error'])

    def test_primary(self):
        a = self.select()
        self.assertEqual([x.number for x in a['picked']], [2, 3, 1])
        self.assertEqual(a['predicted'], dict(sales=19, locations=30, medians=30))
        self.assertEqual(a['distinct'], 1)
        self.assertEqual(a['error']['sales'], 10)

    def test_tie(self):
        a = self.select(reverse=True)
        self.assertEqual(a['predicted']['locations'], 35)
        self.assertEqual(a['predicted']['medians'], 30)

    def test_exclude(self):
        a = self.select(exclude=True)
        self.assertEqual(a['count'], 3)
        self.assertTrue(a['seen'])
        self.assertEqual(a['predicted']['sales'], 47)

    def test_unseen(self):
        self.target = replace(self.target, pair=(0, 0.00001))
        self.assertFalse(self.select()['seen'])

    def test_even_group(self):
        self.sales.pop(2)
        a = s.score(self.sales, self.target, 1)
        self.assertEqual(a['predicted']['medians'], Fraction(33, 2))

    def test_distance(self):
        self.assertEqual(s.distance_mm((2, 3), (2, 3)), 0)
        self.assertEqual(s.distance_mm((0, 1), (0, 0)), 111194927)
        self.assertEqual(s.distance_mm((0, 179), (0, -179)), 222389853)

    def test_too_few(self):
        with self.assertRaises(ValueError):
            s.choose(self.sales, self.target)

    def test_invalid_k(self):
        for k in (0, -1, 2):
            with self.assertRaises(ValueError):
                s.choose(self.sales, self.target, k)

    def test_price_tie_with_different_estimates(self):
        self.target = replace(self.target, price=Fraction(49, 2))
        a = s.summarize('three', 3, 'all', [self.select()])
        self.assertEqual((a['locations_changed'], a['locations_equal']), (1, 1))

    def test_group_weights(self):
        a = self.select()
        b = dict(pair=(4, 4), error=dict(sales=Fraction(4)))
        self.assertEqual(s.mean_error([a, a, b], 'sales'), 8)
        self.assertEqual(s.mean_error([a, a, b], 'sales', True), 7)

    def test_evidence(self):
        a = list(s.evidence(self.select()))
        self.assertEqual([r['earlier_id'] for r in a if r['first_five']], [2, 3, 1])
        self.assertEqual([r['earlier_id'] for r in a if r['first_at_pair']], [2, 4, 5])

    def test_reject_other_archive(self):
        with TemporaryDirectory() as d:
            p = Path(d, 'test.zip')
            p.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                s.load(p)


if __name__ == '__main__':
    unittest.main()
