from dataclasses import replace
from io import StringIO
from pathlib import Path
import sys
import unittest
import check_times as c
import replay as r

DIR=Path(__file__).resolve().parent
HEAD=','.join(c.HEADER)+'\n'
T='2026-03-10T12:15:00Z'
H='2026-03-10T12:14:00Z'
J='2026-03-10T12:16:00Z'
def line(k='a',i='v1',e=H,a=H,p=T,n=1):
    return f'{k},{i},{e},{a},{p},{n}\n'
def audit(*data):
    return c.audit(StringIO(HEAD+''.join(data)))

class ClockTest(unittest.TestCase):
    def test_examples(self):
        with (DIR/'example.csv').open() as f:
            q=c.audit(f)
        self.assertEqual(q['counts'],{'before':1,'unresolved':3,'late':1})
        self.assertEqual([x['status'] for x in q['results']],['late','before','unresolved','unresolved','unresolved'])
        self.assertEqual(q['results'][4]['missing_rows'],1)
        self.assertEqual(q['results'][0]['review'][0]['record'],2)
    def test_missing(self):
        self.assertEqual(audit(line(a=''))['counts']['unresolved'],1)
    def test_instant(self):
        self.assertEqual(c.instant(T),c.instant('2026-03-10T15:45:00+03:30'))
    def test_tie(self):
        self.assertEqual(audit(line(a=T))['counts']['unresolved'],1)
    def test_after(self):
        self.assertEqual(audit(line(a='2026-03-10T12:15:00.000001Z'))['counts']['late'],1)
    def test_future_event(self):
        self.assertEqual(audit(line(e=J,a=''))['counts']['late'],1)
    def test_mix(self):
        out=audit(line(n=3,a=''),line(i='v2',n=3,a=J))['results'][0]
        self.assertEqual([out['status'],len(out['review']),out['missing_rows']],['late',2,1])
    def test_bad_rows(self):
        for args in [(),(line(),line()),(line(n=2),line(n=2)),('1,2\n',),
                     (line(e=T,a=H),),(line(n=0),),(line(k=''),),(line(k=' A'),),
                     (line(k='A',a=T),line(k='B',a=J)), (line(n=2),line(i='b',n=2,p=J)),
                     (line(n=2),line(i='b')), (line(),line(i='b'))]:
            with self.subTest(args=args),self.assertRaises(ValueError):
                audit(*args)
        with self.assertRaises(ValueError):c.audit(StringIO('x,y\n'))
    def test_bad_dates(self):
        for x in [T[:-1],T[:10],T.replace('03-10','02-31'),T.replace('Z','-00:00'),
                  T.replace('Z','+25:00'),T.replace('Z','+04:65'),T.replace('Z','.0000001Z'),'']:
            with self.subTest(x=x),self.assertRaises(ValueError): c.instant(x)
    def test_report_privacy(self):
        self.assertNotIn('secret-ID',str(audit(line(k='secret-ID',i='secret-ID-1',a=J))))
    def test_reorder(self):
        rows=[line('a',a=J),line('b',a=J,p='2026-03-10T12:20:00Z')]
        self.assertEqual(audit(*rows)['counts'],audit(*rows[::-1])['counts'])

class ModelTest(unittest.TestCase):
    def setUp(self):
        self.t=r.Sale(1,9,24.5,121.2,100)
        self.pool=[replace(self.t,id=i,group=i,tenths=i*10)for i in range(2,9)]
    def test_cutoff(self):
        self.assertEqual([r.flag(100,p)for p in (79,80,81,119,120,121)],[1,1,0,0,1,1])
        self.assertEqual(r.flag(101,121),0)
    def test_hide(self):
        for lag in (0,1,2):
            picked=r.eligible(self.t,self.pool+[self.t,replace(self.t,id=40),replace(self.t,id=50,group=10)],lag)
            self.assertEqual([x.id for x in picked],list(range(8-lag,3-lag,-1)))
    def test_ties(self):
        same=[replace(q,group=2)for q in self.pool]
        self.assertEqual(r.eligible(self.t,same,0)[0].id,2)
        self.assertEqual(r.eligible(self.t,same,0,True)[0].id,8)
    def test_target_price(self):
        self.assertEqual(r.eligible(self.t,self.pool,0),r.eligible(replace(self.t,tenths=5000),self.pool,0))
    def test_median(self):
        self.assertEqual(r.prediction(self.pool[:5]),40)
    def test_missing(self):
        with self.assertRaises(ValueError):r.eligible(self.t,self.pool[:4],0)
        with self.assertRaises(ValueError):r.prediction([self.t]*5)
        with self.assertRaises(ValueError):r.pairs(self.pool+self.pool)
        with self.assertRaises(ValueError):r.eligible(self.t,self.pool,-1)
        with self.assertRaises(ValueError):r.flag(0,20)
        with self.assertRaises(ValueError):r.load(DIR/'example.csv')
    def test_replay_tables(self):
        if len(sys.argv)!=2:self.skipTest('Pass the UCI ZIP to rebuild both tables')
        sales,_=r.load(sys.argv[1])
        for filename,records in [('cases.csv',r.trace(sales)),('sensitivity.csv',r.sensitivity(sales))]:
            self.assertEqual((DIR/filename).read_text(),r.csv_text(records))

if __name__=='__main__':unittest.main(argv=[sys.argv[0]])
