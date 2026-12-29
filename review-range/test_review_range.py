from collections import Counter
from contextlib import closing
import csv
from decimal import Decimal, ROUND_HALF_UP
import io
from itertools import product
from pathlib import Path
import sqlite3
import tempfile
import unittest

from review_range import bounds, error_interval, read_counts, RETAIL
from reproduce import FOLDER, write


def partitions(size, start=1):
    if not size:
        yield ()
    for part in range(start, size+1):
        for rest in partitions(size-part, part):
            yield (part, *rest)


def sql(histogram, errors):
    # Only numerical fixtures defined in this test file enter these VALUES lists.
    q = (FOLDER/'review_range.sql').read_text(encoding='utf-8')
    data = ', '.join(f'({k},{v})' for k,v in histogram)
    q = q.replace('(1,885), (2,401), (3,230), (4,76), (5,14), (6,1)', data)
    q = q.replace('VALUES (280)', f'VALUES ({errors})')
    with closing(sqlite3.connect(':memory:')) as db:
        return db.execute(q).fetchone()


class ReviewRange(unittest.TestCase):
    def test_published_example(self):
        self.assertEqual(read_counts(FOLDER/'calls.csv'), RETAIL)
        self.assertEqual(list(bounds(RETAIL, errors=280).values()), [2757,1607,280,280,66,280])
        self.assertEqual(list(bounds(RETAIL, rate='10.2').values()), [2757,1607,280,282,66,282])
        self.assertEqual(sql(RETAIL.items(),280), ('ok',2757,1607,280,66,280))

    def test_every_distribution_up_to_nine_calls(self):
        # Directly enumerate every assignment of error flags to individual calls.
        for n in range(1,10):
            for lengths in partitions(n):
                observed = {k:set() for k in range(n+1)}
                for flags in product([0,1],repeat=n):
                    pos = total = 0
                    for length in lengths:
                        total += any(flags[pos:pos+length])
                        pos += length
                    observed[sum(flags)].add(total)
                histogram = Counter(lengths)
                for errors, distinct in observed.items():
                    result = bounds(histogram, errors=errors)
                    lo,hi = result['min_runs'],result['max_runs']
                    self.assertEqual(set(range(lo,hi+1)),distinct)
                    self.assertEqual(sql(histogram.items(),errors),('ok',n,len(lengths),errors,lo,hi))

    def test_rounding_against_decimal(self):
        for n in [1,3,16,50,80,1999,2000,2757,4000]:
            possible = {}
            for e in range(n+1):
                rate = str((Decimal(e*100)/Decimal(n)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP))
                possible.setdefault(rate,[]).append(e)
            for rate, values in possible.items():
                self.assertEqual(error_interval(n,rate),(min(values),max(values)))

    def test_exact_half_steps(self):
        self.assertEqual(error_interval(2000,'0.0'),(0,0))
        self.assertEqual(error_interval(2000,'0.1'),(1,2))
        self.assertEqual(error_interval(4000,'0.0'),(0,1))
        self.assertEqual(error_interval(4000,'100.0'),(3998,4000))

    def test_invalid_rates(self):
        for rate in ('0','0.11','-1.0','2e3','1.1%','100.1',' 0.1','50.0',12):
            with self.assertRaises(ValueError):
                bounds({3:1},rate=rate)

    def test_invalid_histograms(self):
        for counts in ([],{}, {1:False},{1:1.0},{0:1},{3:-1},{1.0:1}):
            with self.assertRaises(ValueError):
                bounds(counts,errors=0)

    def test_exact_or_rounded(self):
        for args in ({},{'errors':1,'rate':'50.0'},{'errors':True},{'errors':4},{'errors':-1}):
            with self.assertRaises(ValueError):
                bounds({2:1},**args)

    def test_bad_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'cases.csv'
            for sample in ('','0,3','3,0','1,1,1','1,1\n1,4','2,6.0','3,','2,-1','1,1000000000'):
                f.write_text('calls_per_run,runs\n'+sample,encoding='utf-8')
                with self.assertRaises(ValueError):
                    read_counts(f)

    def test_sql_rejects_bad_counts(self):
        for b,e in [([(3,1)],4), ([(3,1)],-1), ([(1,3),(1,4)],1), ([(1,3)],1.2),
                    ([(2,0)],0), ([(0,1)],0), ([(1.1,2)],1), ([(1,2)],'NULL')]:
            row = sql(b,e)
            self.assertNotEqual(row[0],'ok')
            self.assertEqual(row[1:],(None,)*5)

    def test_rebuild_from_tagged_runs(self):
        out = io.StringIO()
        write(out)
        self.assertEqual(out.getvalue(),(FOLDER/'ranges.csv').read_text(encoding='utf-8'))
        rows = list(csv.DictReader(io.StringIO(out.getvalue())))
        self.assertEqual(len(rows),7)
        self.assertEqual(sum(int(r['observed_runs']) for r in rows[1:]),243)


if __name__ == '__main__':
    unittest.main()
