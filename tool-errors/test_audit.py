"""Run with python -m unittest -v in this folder."""
import unittest
from pathlib import Path
import tempfile
import audit as a


def call(key='A', kind='return_delivered_order_items', order='sample', **extra):
    return {'requestor': 'assistant', 'id': key, 'name': kind,
            'arguments': {'order_id': order, **extra}}


def send(*calls):
    return {'role': 'assistant', 'tool_calls': list(calls)}


def reply(key='A', error=True):
    return {'role': 'tool', 'id': key, 'requestor': 'assistant', 'error': error}


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.rows = a.read((a.HERE / 'runs.csv').read_bytes(), full=True)

    def test_summary(self):
        self.assertEqual(a.dump(a.summary(self.rows)), (a.HERE / 'results.csv').read_bytes())

    def test_coverage(self):
        t = a.summary(self.rows)
        self.assertEqual(len(t), 75)
        for k, expected in [('all', [1824, 1607, 236, 2757, 280, 84, 0]),
                            ('pass', [1324, 1177, 131, 1952, 148, 51, 0]),
                            ('fail', [500, 430, 105, 805, 132, 33, 0])]:
            row, = [r for r in t if r['agent'] == r['trial'] == 'all' and r['result'] == k]
            self.assertEqual([row[x] for x in a.METRICS], expected)

    def test_missing_run(self):
        self.assertRaises(ValueError, a.validate, self.rows[:-1], True)

    def test_duplicate_run(self):
        self.assertRaises(ValueError, a.validate, self.rows[:1] * 2)

    def test_malformed(self):
        for k, v in [('agent', 'all'), ('agent', '=9'), ('pass', '0.5'), ('case', ''),
                     ('trial', '01'), ('case', '+3'), ('events', ' ') ]:
            with self.subTest(field=k, value=v):
                self.assertRaises(ValueError, a.validate, [{**self.rows[0], k: v}])
        for raw in [b'', b'agent,trial,case,pass,events\n', b'agent,trial,case,pass,events\nA,1,C,1']:
            self.assertRaises(ValueError, a.read, raw)

    def test_pinned_input(self):
        with tempfile.TemporaryDirectory() as d:
            first = a.json.loads((a.HERE / 'sources.json').read_text())[0]
            (Path(d) / first['file']).write_bytes(b'{}')
            self.assertRaises(ValueError, a.rebuild, Path(d))

    def test_example(self):
        t = a.summary(a.read((a.HERE / 'example.csv').read_bytes()))
        self.assertEqual([t[0][x] for x in a.METRICS], [4, 3, 2, 5, 2, 1, 0])


class AlignmentTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(a.measure(a.parse('')), (1, 0, 0, 0, 0, 0, 0))

    def test_ignore_lookup_and_profile(self):
        for k in a.IGNORED:
            self.assertEqual(a.encode([send(call(kind=k)), reply()]), '')

    def test_group_order(self):
        s = a.encode([send(call(), call('B', order='another')), reply('B', False), reply()])
        self.assertEqual(s, '1:3:1.return:1:1|1:2:2.return:2:0')
        self.assertNotIn('sample', s)

    def test_changed_input(self):
        s = a.encode([send(call()), reply(), send(call('B', item=7)), reply('B', False)])
        self.assertEqual(a.measure(a.parse(s)), (1, 1, 1, 2, 1, 1, 0))

    def test_unchanged_input(self):
        s = a.encode([send(call(x=1, y=2)), reply(), send(call('B', y=2, x=1)), reply('B', False)])
        self.assertEqual(a.measure(a.parse(s))[-2:], (1, 1))

    def test_simultaneous(self):
        self.assertEqual(a.measure(a.parse('1:2:1.items:1:1|1:3:1.items:1:0'))[-2:], (0, 0))

    def test_before_reply(self):
        self.assertEqual(a.measure(a.parse('1:3:1.items:1:1|2:4:1.items:1:0'))[-2:], (0, 0))

    def test_different_action_or_order(self):
        for code in ('2.items', '1.address'):
            self.assertEqual(a.measure(a.parse('1:2:1.items:1:1|3:4:' + code + ':2:0'))[-2:], (0, 0))

    def test_many_to_one(self):
        s = '1:2:1.items:1:1|3:4:1.items:2:1|5:6:1.items:1:0'
        self.assertEqual(a.measure(a.parse(s)), (1, 1, 1, 3, 2, 2, 1))

    def test_one_to_many(self):
        s = '1:2:1.items:1:1|3:4:1.items:2:0|5:6:1.items:1:0'
        self.assertEqual(a.measure(a.parse(s)), (1, 1, 1, 3, 1, 1, 1))

    def test_bad_positions_or_codes(self):
        for s in ('1:1:1.items:1:1', '1:2:1.new:1:0', '1:2:1.items:1:2', '1:2:2.items:1:0',
                  '1:2:1.items:2:0', '1:2:1.items:1:1|2:3:1.items:1:0',
                  '1:2:1.items:1:1|1:2:1.items:1:0', '1:2:1.items:1:1|3:4:1.cancel:1:0',
                  '3:4:1.items:1:1|1:2:1.items:1:0'):
            self.assertRaises(ValueError, a.parse, s)

    def test_bad_alignment(self):
        for seq in ([send(call())], [reply()], [send(call()), reply(), reply()],
                    [send(call(), call()), reply()], [send(call()), reply(error=1)],
                    [send(call(order='')), reply()], [send(call(kind='other')), reply()],
                    [send(call()), {**reply(), 'requestor': 'user'}]):
            self.assertRaises(ValueError, a.encode, seq)


if __name__ == '__main__':
    unittest.main()
