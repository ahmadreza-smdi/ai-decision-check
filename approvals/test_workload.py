"""Check the units, grouping, rejection paths, and archived summary offline."""
from pathlib import Path
import tempfile
import unittest

from workload import AGENTS, COLS, ROOT, encode, read, rebuild, render, summary, totals

HEADER = ','.join(COLS) + '\n'


def sample(line):
    return read((HEADER + line).encode())


def call(i=1, key='x', action='cancel_pending_order'):
    return dict(name=action, arguments={'order_id': key}, id=i, requestor='assistant')


def trace(*events):
    return [dict(role='assistant', tool_calls=list(events))]


class WorkloadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / 'runs.csv').read_bytes()
        cls.rows = read(cls.raw, strict=True)

    def test_summary(self):
        self.assertEqual(render(summary(self.rows)).encode(), (ROOT / 'summary.csv').read_bytes())

    def test_scope(self):
        self.assertEqual(len(self.rows), 1824)
        self.assertEqual(totals(self.rows)['requests'], 2757)
        self.assertEqual(len(list(summary(self.rows))), 60)

    def test_partitions(self):
        for agent, active, orders, count, omitted in zip(
                AGENTS, (413, 403, 400, 391), (619, 590, 584, 563),
                (717, 696, 721, 623), (184, 197, 264, 160), strict=True):
            group = [r for r in self.rows if r['agent'] == agent]
            data = totals(group)
            self.assertEqual((data['active'], data['orders'], data['requests']),
                             (active, orders, count))
            self.assertEqual(totals([r for r in group if r['pass'] == '0'])['requests'], omitted)
            self.assertEqual(sum(r['requests'].count('|') for r in group), count - active)

    def test_order_and_action_units(self):
        row = sample('R,1,A,1,1.items|1.items|1.address|2.items')
        info = totals(row)
        self.assertEqual([info[k] for k in ('runs', 'active', 'orders', 'order_actions',
                                             'requests', 'items', 'address')], [1, 1, 2, 3, 4, 3, 1])

    def test_reset_between_trials(self):
        row = sample('R,1,A,1,1.return\nR,2,A,0,1.return')
        self.assertEqual(totals(row)['orders'], 2)

    def test_empty_request_is_a_run(self):
        rows = sample('R,1,T1,0,')
        self.assertEqual(totals(rows)['runs'], 1)
        self.assertEqual(totals(rows)['active'], 0)
        self.assertEqual(list(summary(rows))[1]['runs'], 0)

    def test_example(self):
        records = read((ROOT / 'example.csv').read_bytes())
        got = totals(records)
        self.assertEqual([got[k] for k in ('runs', 'active', 'orders', 'requests')], [3, 2, 3, 4])

    def test_many_calls_in_a_message(self):
        self.assertEqual(encode(trace(call(), call(2, 'y'), call(3))), '1.cancel|2.cancel|1.cancel')

    def test_skip_reads_and_profile_change(self):
        self.assertEqual(encode(trace(call(action='get_order_details'),
                                      call(2, action='modify_user_address'))), '')

    def test_unknown_tool(self):
        with self.assertRaises(ValueError):
            encode(trace(call(action='new_action')))

    def test_missing_order_id(self):
        for key in ('', None, ' ', 7):
            with self.assertRaises(ValueError):
                encode(trace(call(key=key)))

    def test_duplicate_event(self):
        with self.assertRaises(ValueError):
            encode(trace(call(), call()))

    def test_duplicate_row(self):
        with self.assertRaises(ValueError):
            sample('R,1,A,0,\nR,1,A,1,1.cancel')

    def test_bad_rows(self):
        for suffix in ('', 'R,0,A,1,', 'R,1,A,0', 'R,1,A,2,', 'R,1,A,1,1.return|',
                       'R,1,A,0,1.read', 'R,1,A,1,2.return', 'R,1,A,0,01.return',
                       '=R,1,A,0,', 'R,1,A,1,1.return,1.cancel'):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                sample(suffix)

    def test_missing_archived_run(self):
        with self.assertRaises(ValueError):
            read(self.raw.rsplit(b'\n', 2)[0], strict=True)

    def test_changed_source(self):
        import json
        with tempfile.TemporaryDirectory() as td:
            info = json.loads((ROOT / 'sources.json').read_bytes())
            (Path(td) / info[0]['file']).write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'pinned'):
                rebuild(Path(td))


if __name__ == '__main__':
    unittest.main()
