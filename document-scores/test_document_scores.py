"""Run with python3 -m unittest -v in this folder."""
import csv
import io
from pathlib import Path
import unittest

from document_scores import compare, load_source, pairs, parse, report, summarize, SOURCE

HERE = Path(__file__).parent
EXAMPLE = "doc_id,A,B\nx1,0.99,1\nx2,0.99,1\nx3,0.99,1\nx4,0.99,0.5"


class InputTests(unittest.TestCase):
    def bad(self, s):
        with self.assertRaises(ValueError):
            parse(s)

    def test_strict_decimal(self):
        for s in ["1.001", "-0.5", "1e-2", "+0.90", ".7", "99", "", "?", "NaN",
                  "0.999999999999999999999", "None", "0.", "50%", "1.00x", "Infinity"]:
            self.bad(EXAMPLE.replace("0.99", s, 1))

    def test_bad_ids(self):
        for s in ["", "x3", "=row()", "-1", "@id", "id a", "AGGREGATE", "aggregate", "x"*64]:
            self.bad(EXAMPLE.replace("x1", s))

    def test_header(self):
        for s in ["doc_id,A,A", "doc_id,doc_id,A", "doc_id,A,a", "case,A,B", "doc_id,+a,b"]:
            self.bad(EXAMPLE.replace("doc_id,A,B", s))

    def test_shape(self):
        for s in ["", "id", "doc_id,A,B\nx,0,1", EXAMPLE + "\nz,0", EXAMPLE + "\nz,0,0,0",
                  EXAMPLE.replace("\nx2", "\n\nx2"), "doc_id,A\nx,1\ny,1"]:
            self.bad(s)

    def test_size(self):
        text = "doc_id,A,B\n" + "".join(f"a{i},1,1\n" for i in range(5000))
        self.assertEqual(len(parse(text)), 5000)
        self.bad(text + "extra,1,0\n")

    def test_spaces(self):
        self.assertEqual(parse(EXAMPLE), parse(EXAMPLE.replace(",", " , ").replace("\n", "\r\n")))

    def test_aggregate(self):
        src = SOURCE.read_text()
        self.bad(src)
        for s in [src.replace("0.9173235017415949", "0.8"), src.replace("AGGREGATE", "SUM")]:
            with self.assertRaises(ValueError):
                parse(s, benchmark=True)


class PairTests(unittest.TestCase):
    def setUp(self):
        self.example = parse(EXAMPLE)

    def test_different_winners(self):
        out = compare(self.example, "A", "B", 100)
        self.assertEqual((out['mean_direction'], out['count_direction'], out['relationship']), (1,-1,'opposite'))
        self.assertEqual((out['both'],out['b_only'],out['neither']), (0,3,1))

    def test_boundary_inclusive(self):
        out = compare(self.example, "A", "B", 99)
        self.assertEqual((out['a_only'],out['both'],out['relationship']), (1,3,'same'))

    def test_not_rounded(self):
        v = parse(EXAMPLE.replace("0.99","0.99999999999999999999"))
        self.assertEqual(summarize(v)[0]['at_100'], 0)
        self.assertEqual(summarize(v)[0]['at_99'], 4)

    def test_same_mean(self):
        v = parse("doc_id,A,B\nx,0.5,1\ny,0.5,0")
        out = compare(v, 'A','B',100)
        self.assertEqual((out['mean_direction'],out['relationship']),(0,'tie'))

    def test_same_count(self):
        v = parse("doc_id,A,B\nx,0.6,0.7\ny,0.5,0")
        self.assertEqual(compare(v,'A','B',100)['relationship'],'tie')

    def test_bad_choice(self):
        for a,b,t in [('A','A',99),('B','C',99),('A','B',10)]:
            with self.assertRaises(ValueError):
                compare(self.example,a,b,t)

    def test_reversed(self):
        u=compare(self.example,"B","A",100)
        self.assertEqual((u['a_only'],u['b_only'],u['mean_direction'],u['count_direction']), (3,0,-1,1))

    def test_omissions(self):
        out = compare(self.example,"A","B",100)
        self.assertEqual((out['omit_one_same'],out['omit_one_opposite'],out['omit_one_tie']), (1,3,0))


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_source()
        cls.results = list(pairs(cls.rows))

    def test_size(self):
        self.assertEqual((len(self.rows),len(summarize(self.rows)),len(self.results)), (72,10,180))

    def test_partitions(self):
        for r in self.results:
            self.assertEqual(sum(r[k] for k in ('a_only','b_only','neither','both')),72)
            self.assertEqual(sum(r[k] for k in r if k.startswith('omit_one_')),72)

    def test_reversals(self):
        self.assertEqual([sum(r['relationship']=='opposite' and r['cutoff_pct']==t
                              for r in self.results) for t in (90,95,99,100)], [3,5,7,10])

    def test_fixed_pair(self):
        out = compare(self.rows,"docupipe_high","gemini",100)
        self.assertEqual([out[k] for k in ('both','a_only','b_only','neither')],[25,6,7,34])
        self.assertEqual((out['omit_one_opposite'],out['omit_one_tie']),(65,7))

    def test_largest_gap(self):
        strict = [r for r in self.results if r['cutoff_pct']==100]
        self.assertEqual(max(r['b_only']-r['a_only'] for r in strict),13)

    def test_zero_records(self):
        with (HERE/'zero-status.csv').open() as f:
            data = list(csv.DictReader(f))
        self.assertEqual(len(data),29)
        self.assertEqual({(r['document'],r['configuration']) for r in data},
                         {(doc,k) for doc,row in self.rows.items() for k,v in row.items() if not v})
        self.assertEqual(sum(r['status']=='failed' for r in data),7)

    def test_saved_files(self):
        for name, items in [('systems',summarize(self.rows)), ('pairs',self.results)]:
            out=io.StringIO()
            report(items,out)
            self.assertEqual(out.getvalue(),(HERE/(name+'.csv')).read_text())


if __name__ == "__main__":
    unittest.main()
