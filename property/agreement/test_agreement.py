"""Regression checks, including negative cases. No third-party imports."""
import unittest
from decisions import *
from build_reader import build
from pairs import LABELS, texts

class Agreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=(ROOT/'rankings.csv').read_bytes()
        cls.items=choices(cls.raw)
        cls.details,cls.summary=apply(cls.items)
    def test_examples(self):
        for lang,n,p in [('en',508,507),('fa',101,114),('ar',135,130)]:
            self.assertEqual(self.items[lang,n],(p,)*4)
    def test_primary(self):
        rows=[tuple(r[k] for k in ('accepted','right','wrong','disagree')) for r in self.summary if r['rule']=='balcony+bathroom']
        self.assertEqual(rows,[(24,17,7,876),(130,61,69,770),(131,102,29,769)])
    def test_all_four(self):
        rows=[tuple(r[k] for k in ('accepted','right','wrong','disagree')) for r in self.summary if r['rule']=='all_four']
        self.assertEqual(rows,[(12,10,2,888),(60,34,26,840),(93,82,11,807)])
    def test_partition(self):
        for r in self.summary:
            self.assertEqual(r['right']+r['wrong'],r['accepted'])
            self.assertEqual(r['accepted']+r['disagree']+r['tie'],900)
            self.assertEqual(r['tie'],0)
            self.assertEqual(r['first_right_held']+r['first_wrong_held'],r['disagree'])
    def test_artifacts(self):
        for name,rows,expected in [('decisions.csv',self.details,18900),('agreement.csv',self.summary,21)]:
            self.assertEqual(len(rows),expected)
            self.assertEqual(dump(rows),(ROOT/name).read_bytes())
    def test_labels(self):
        for lang in LANGUAGES:
            self.assertEqual(len(set(texts(lang))),4500)
    def test_mismatch(self):
        with self.assertRaises(ValueError):
            choices(self.raw[:-1])
    def test_tie(self):
        self.assertEqual(decide((1,None,2)),('tie',None))
        self.assertEqual(decide((None,None)),('tie',None))
    def test_empty(self):
        self.assertRaises(ValueError,decide,())
        self.assertEqual(rate(0,0),'')
    def test_agreement(self):
        self.assertEqual(decide((114,)*4),('accept',114))
        self.assertEqual(decide((114,114,114,100)),('disagree',None))
    def test_reader(self):
        self.assertEqual((ROOT/'Samadi-Agreement.html').read_bytes(),build())

if __name__=='__main__':
    unittest.main()
