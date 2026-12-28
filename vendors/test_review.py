"""Independent checks for the joint review example."""
import csv
from collections import Counter
import itertools
from pathlib import Path
import tempfile
import unittest
from check import IDS, KEY
from review import DEMOS, answers, compare, load, matrix, profiles

HERE = Path(__file__).parent


class TestReview(unittest.TestCase):
    def test_select_trials_independently(self):
        # Inspect the key, then select eligible 12-answer patterns by their errors.
        domains = [{'C28', 'R94'}, {'K37', 'G53'}, {'D75', 'N27'}]
        self.assertEqual([[KEY[i] for i in sorted(g)] for g in domains],
                         [['N', 'N'], ['N', 'N'], ['Y', 'Y']])
        selected = set()
        for row in itertools.product('YN', repeat=12):
            wrong = {i for i, value in zip(IDS, row) if value != KEY[i]}
            if len(wrong) == 3 and all(len(wrong & g) == 1 for g in domains):
                selected.add(tuple(next(iter(wrong & g)) for g in domains))
        self.assertEqual(set(profiles()), selected)
        self.assertEqual(len(selected), 8)

    def test_matrix(self):
        table = list(matrix())
        self.assertEqual(len(table), 64)
        self.assertEqual(len({(r['errors_A'], r['errors_B']) for r in table}), 64)
        for r in table:
            a, b = [set(r[k].split()) for k in ['errors_A', 'errors_B']]
            self.assertEqual(set(r['review_ids'].split()), a ^ b)
            self.assertEqual(set(r['false_approval_ids'].split()), {i for i in a & b if KEY[i] == 'N'})
            self.assertEqual(set(r['false_rejection_ids'].split()), {i for i in a & b if KEY[i] == 'Y'})
            self.assertEqual(r['correct'], 12 - len(a | b))
            self.assertEqual(r['review'], 2 * (3 - len(a & b)))
        self.assertEqual(Counter(r['review'] for r in table), {0: 8, 2: 24, 4: 24, 6: 8})
        self.assertEqual(Counter((r['false_approval'], r['false_rejection'])
                                 for r in table if r['review'] == 4), {(1, 0): 16, (0, 1): 8})

    def test_rebuild(self):
        with (HERE / 'review-pairs.csv').open(encoding='utf-8') as f:
            self.assertEqual(list(csv.DictReader(f)),
                             [{k: str(v) for k, v in row.items()} for row in matrix()])
        for name, wrong in DEMOS.items():
            self.assertEqual(load(HERE / ('trial-' + name + '.csv')), answers(wrong))

    def test_new_examples(self):
        for name, category, file_id in [('loading', 'false_approval', 'C28'),
                                        ('listing', 'false_rejection', 'D75')]:
            result = compare(answers(DEMOS['first']), answers(DEMOS[name]))
            self.assertEqual(result['counts']['review'], 4)
            self.assertEqual(result['ids'][category], [file_id])
            self.assertEqual(result['scores'], [
                dict(right=9, unsupported=2, missed=1, unresolved=0, all_four=0)] * 2)

    def test_original_examples(self):
        result = compare(load(HERE / 'example-A.csv'), load(HERE / 'example-B.csv'))
        self.assertEqual(result['counts'], dict(review=6, correct=6, false_approval=0, false_rejection=0))

    def test_all_answer_combinations_per_case(self):
        for i in IDS:
            for a, b in itertools.product('YNU', repeat=2):
                result = compare({**KEY, i: a}, {**KEY, i: b})
                expected = ('review' if 'U' in (a, b) or a != b else 'correct' if a == KEY[i]
                            else 'false_approval' if a == 'Y' else 'false_rejection')
                self.assertIn(i, result['ids'][expected])
                self.assertEqual(sum(result['counts'].values()), 12)

    def test_unclear(self):
        self.assertEqual(compare(dict.fromkeys(IDS, 'U'), dict.fromkeys(IDS, 'U'))['ids']['review'], list(IDS))

    def test_unfinished(self):
        for trial in [{}, dict.fromkeys(IDS, ''), {**KEY, IDS[0]: 'Y/N'}]:
            with self.assertRaises(ValueError):
                compare(KEY, trial)

    def test_input(self):
        good = (HERE / 'trial-first.csv').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'trial.csv'
            p.write_text('\ufeff' + good.replace('\n','\r\n'), encoding='utf-8')
            self.assertEqual(load(p), answers(DEMOS['first']))
            for invalid in [good.replace('K37', 'C28'), good.replace('id,decision', 'decision,id'),
                            good.replace('A82', 'A83'), good.replace(',Y', ',Y,extra'),
                            good.replace(',Y', ',yes'), good + '\n', 'x' * 8193]:
                p.write_text(invalid, encoding='utf-8')
                with self.assertRaises(ValueError):
                    load(p)


if __name__ == '__main__':
    unittest.main()
