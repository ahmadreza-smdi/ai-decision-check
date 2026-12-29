"""Check the batch table directly from the individual rankings."""
import csv
from collections import Counter
import itertools
from pathlib import Path
import unittest

from batch import audit, compare, repeated_destinations


def read(name):
    with (Path(__file__).parent / name).open(encoding='ascii', newline='') as stream:
        return list(csv.DictReader(stream))


class Grouping(unittest.TestCase):
    def test_return_every_claimant(self):
        claims = [('a', '9'), ('e', None), ('b', '9'), ('d', '6'), ('c', '9')]
        for ordered in itertools.permutations(claims):
            actual = repeated_destinations(ordered)
            self.assertEqual({'9': {'a', 'b', 'c'}},
                             {key: set(group) for key, group in actual.items()})

    def test_wrong_input(self):
        for records in [[('a', '1'), ('a', '2')], [('a', None), ('a', None)],
                        [('a', 2)], [('', '1')], [('x', ' ')], [(3, '1')]]:
            with self.assertRaises(ValueError):
                repeated_destinations(records)
        for size in (True, 2, 0, 900.0):
            with self.assertRaises(ValueError):
                audit([None] * 900, size)
        with self.assertRaises(ValueError):
            audit([None] * 899, 900)

    def test_unresolved_and_unique(self):
        self.assertEqual(repeated_destinations([('a', '01'), ('b', '1'), ('c', None)]), {})
        totals, changes = audit([None] * 900, 900)
        self.assertEqual((totals['held_after'], totals['wrong_after'], changes), (900, 0, []))

    def test_crossing_boundary(self):
        cases = [None] * 900
        cases[99:101] = [199, 199]
        self.assertEqual(audit(cases, 100)[0]['wrong_after'], 1)
        full, flags = audit(cases, 900)
        self.assertEqual([x['source'] for x in flags], [199, 200])
        self.assertEqual((full['wrong_held'], full['correct_held']), (1, 1))

    def test_unique_and_wrong(self):
        swapped = [101, 100] + [None] * 898
        row, flags = audit(swapped, 900)
        self.assertEqual(flags, [])
        self.assertEqual((row['accepted_after'], row['wrong_after']), (2, 2))

    def test_rebuild_files(self):
        for name, result in compare().items():
            self.assertEqual(result, (Path(__file__).parent / name).read_bytes())

    def test_recompute_every_row_and_case(self):
        ranks = read('rankings.csv')
        categories = {'balcony+bathroom': ('balcony', 'bathroom'),
                      'roof+kitchen': ('roof', 'kitchen'),
                      'all_four': ('roof', 'kitchen', 'balcony', 'bathroom')}
        langs = ('en', 'fa', 'ar')
        ids = range(100, 1000)
        table = {(r['language'], int(r['source']), r['subject']): int(r['top_id']) for r in ranks}
        self.assertTrue(all(int(r['top_ties']) == 1 for r in ranks))
        self.assertEqual(len(table), len(ranks))
        self.assertEqual(set(table), set(itertools.product(langs, ids, categories['all_four'])))
        rows = read('batches.csv')
        self.assertEqual(len(rows), 27)
        summaries = {(r['language'], r['rule'], int(r['batch_size'])): r for r in rows}
        expected_flags = []
        for lang, rule, size in itertools.product(langs, categories, (900, 100, 1)):
            picks = {n: {table[lang, n, label] for label in categories[rule]} for n in ids}
            agreed = {n: next(iter(group)) for n, group in picks.items() if len(group) == 1}
            votes = Counter((n // size, winner) if size != 900 else (0, winner)
                            for n, winner in agreed.items())
            accepted = {}
            held = []
            for n, winner in agreed.items():
                group = votes[n // size if size != 900 else 0, winner]
                if group == 1:
                    accepted[n] = winner
                else:
                    held.append(n)
                    expected_flags.append([lang, rule, str(size), str(n), str(winner),
                                           str(group), str(int(n == winner))])
            errors = sorted(n for n, winner in accepted.items() if n != winner)
            first = errors[0] if errors else ''
            expected = [lang, rule, size, 900, len(agreed),
                        sum(n != v for n, v in agreed.items()), 900 - len(agreed),
                        sum(v > 1 for v in votes.values()), len(held),
                        sum(n == agreed[n] for n in held), sum(n != agreed[n] for n in held),
                        len(accepted), len(accepted) - len(errors), len(errors),
                        900 - len(accepted), first, accepted.get(first, '')]
            self.assertEqual(list(summaries[lang, rule, size].values()), list(map(str, expected)))
        flags = [list(r.values()) for r in read('flagged.csv')]
        self.assertEqual(len(flags), 868)
        self.assertCountEqual(expected_flags, flags)


if __name__ == '__main__':
    unittest.main()
