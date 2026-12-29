import csv
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import subprocess
import sys
import unittest

import fallback as f

HEADER = 'doc_id,first,backup,switch\n'
HERE = Path(__file__).parent


class TestReplay(unittest.TestCase):
    def test_six_outcomes(self):
        rows = f.custom((HERE/'example.csv').read_text())
        r, detail = f.measure(rows, 95)
        self.assertEqual([x['outcome'] for x in detail],
                         ['recovered','lost','missed','both','neither','kept'])
        self.assertEqual((r['switches'], r['first_passes'], r['final_passes'],
                          r['recovered'], r['lost'], r['ceiling']), (3, 3, 3, 1, 1, 5))

    def test_truth_table(self):
        for a,b,flag in product((False,True),repeat=3):
            passes, reason = f.classify(D(a), D(b), flag, D('.95'))
            self.assertEqual(passes, b if flag else a)
            self.assertEqual(reason == 'lost', a and not b and flag)
            self.assertEqual(reason == 'missed', b and not a and not flag)
            self.assertEqual(reason == 'recovered', b and not a and flag)

    def test_exact_value(self):
        rows = f.custom(HEADER+'A,0.94999999999999999999,0.95,1')
        r,_ = f.measure(rows, 95)
        self.assertEqual(r['recovered'], 1)
        self.assertEqual(f.measure(rows, 100)[0]['neither'], 1)

    def test_limits(self):
        x = HEADER + ''.join(f'A{i},1,0,1\n' for i in range(5000))
        data = f.custom(x)
        self.assertEqual(f.measure(data,100)[0]['lost'], 5000)
        self.assertRaises(ValueError,f.custom,x+'B,1,1,0')

    def test_reject_score(self):
        for value in ('NaN','inf','1e-1','1.01','-1','95%','.9','1,0','0.'+'1'*21,'',' 0'):
            self.assertRaises(ValueError,f.custom,HEADER+f'A,{value},0,0')

    def test_reject_switch(self):
        for v in ('true','yes','0.0','-1','2','OK',''):
            self.assertRaises(ValueError,f.custom,HEADER+'A,1,1,'+v)

    def test_reject_id(self):
        for v in ('','a b','a/b','a'*64,'=1+1','-12','+3','@tmp','aggregate'):
            self.assertRaises(ValueError,f.custom,HEADER+v+',1,1,0')

    def test_reject_layout(self):
        for x in ('','id,backup,first,switch\nX,1,1,0',HEADER,
                  HEADER+'A,1,1',HEADER+'A,1,1,0\nA,0,0,1',HEADER+'A,0,1,0\n\nB,1,1,0'):
            self.assertRaises(ValueError,f.custom,x)

    def test_unsupported(self):
        self.assertRaises(ValueError,f.measure,{},95)
        self.assertRaises(ValueError,f.measure,{'A':(1,1,0)},98)
        self.assertRaises(ValueError,f.pinned,'statuses.csv','bad')

    def test_flags(self):
        scores,flags=f.benchmark()
        self.assertEqual([sum(flags[k].values()) for k in f.DIRECT],[7,0,0])
        self.assertEqual(sum(r['gpt']==0 for r in scores.values()),9)
        self.assertFalse(any(flags['gpt'].values()))

    def test_all_comparisons(self):
        results=list(f.trials())
        self.assertEqual(len(results),108)
        self.assertEqual(len({(v['primary'],v['backup'],v['cutoff_pct']) for v,_ in results}),108)
        for v,detail in results:
            self.assertEqual(len(detail),72)
            self.assertEqual(v['final_passes'],v['first_passes']+v['recovered']-v['lost'])
            self.assertEqual(v['ceiling'],v['final_passes']+v['missed']+v['lost'])
            self.assertEqual(v['files'],v['ceiling']+v['neither'])
            self.assertLessEqual(v['recovered']+v['lost'],v['switches'])

    def test_lead_pair(self):
        rows=[(v['final_passes'],v['missed'],v['neither']) for v,_ in f.trials()
              if (v['primary'],v['backup'])==('gemini','docupipe_high')]
        self.assertEqual(rows,[(53,14,5),(47,17,8),(38,10,24),(32,6,34)])

    def test_regeneration(self):
        for switch,name in [('--all','comparisons.csv'),('--detail','decisions.csv')]:
            output=subprocess.check_output([sys.executable,'-B',str(HERE/'fallback.py'),switch],
                                           text=True)
            self.assertEqual(output,(HERE/name).read_text())

    def test_same_backup(self):
        r=subprocess.run([sys.executable,'-B',str(HERE/'fallback.py'),'--backup','gemini'],
                         capture_output=True)
        self.assertEqual(r.returncode,2)


if __name__ == '__main__':
    unittest.main()
