from collections import Counter
import csv
import json
from itertools import product
from math import comb
from pathlib import Path
import tempfile
import unittest
from check import CASES_WITH_KEYS,IDS,KEY,TASKS,LANGS,prompts,grade,read_answers,combinations

HERE=Path(__file__).parent
YES={'B54','D75','T61','N27','V46','A82'}
NO={'K37','S83','C28','R94','G53','L69'}

class TestRecords(unittest.TestCase):
    def test_key(self):
        self.assertEqual(len(KEY),12)
        self.assertEqual(set(KEY),YES|NO)
        self.assertEqual({k for k in IDS if KEY[k]=='Y'},YES)
        self.assertEqual({k for k in IDS if KEY[k]=='N'},NO)

    def test_pairs(self):
        for task,decoys in [('M',{403,304}),('F',{6,12}),('H',{23,24})]:
            seen=set()
            for item in CASES_WITH_KEYS:
                if item['task'] != task:continue
                a,b=item['records'].values()
                if task=='H':
                    self.assertEqual(len(a),24)
                    self.assertEqual(a[:23],list(range(1,24)))
                    result=len(set(a))==24
                elif task=='M':result=a==304
                else:result=a=='signed'
                self.assertEqual(result,item['id'] in YES)
                seen.add((result,b))
            self.assertEqual(seen,set(product((True,False),decoys)))

    def test_files(self):
        actual=set()
        for lang in LANGS:
            cases=prompts(lang)
            self.assertEqual(list(cases),list(IDS))
            for k,t in cases.items():
                self.assertNotIn('{',t)
                self.assertEqual(t.count(k),1)
                self.assertNotIn('Y/N',t)
                self.assertNotIn('http',t)
                self.assertNotIn('key',t.lower())
                actual.add(t)
                if k in ('A82','B54','R94','C28'):
                    scans=[int(x) for x in t.splitlines()[5].split()]
                    self.assertEqual(len(scans),24)
                    self.assertEqual(len(set(scans)),24 if k in YES else 23)
                if k in ('K37','T61','V46','G53'):
                    self.assertIn('86',t.splitlines()[4])
                    self.assertIn('R2',t)
                if k in ('S83','D75','N27','L69'):
                    self.assertIn('P7',t)
                    self.assertIn('304' if k in YES else '403', t.splitlines()[4])
        self.assertEqual(len(actual),36)

    def test_one_missing(self):
        for k in IDS:
            a=dict(KEY)
            del a[k]
            with self.assertRaises(ValueError):grade(a)

    def test_bad_values(self):
        for v in ['','y','Y ','YES',None,1,'U\n','Y/N','=1',True]:
            with self.assertRaises(ValueError):grade({**KEY,'D75':v})

    def test_files_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scores.csv'
            good='id,decision\n'+''.join(k+','+v+'\n' for k,v in KEY.items())
            for s in ('',good+'K37,N\n',good.replace('K37','G53'),good.replace('K37','M23'),good.replace('K37,N','K37,'),good.replace('K37,N','K37,N,Q'),good.replace('decision','answer'),good.replace('K37,N','K37,"N')):
                p.write_text(s,encoding='utf-8')
                with self.assertRaises((csv.Error,ValueError)):read_answers(p)
            p.write_text(good,encoding='utf-8-sig')
            self.assertEqual(read_answers(p)['counts']['right'],12)

    def test_unclear(self):
        for k in KEY:
            s=grade({**KEY,k:'U'})['counts']
            self.assertEqual(s,dict(right=11,unsupported=0,missed=0,unresolved=1,all_four=2))
        self.assertEqual(grade(dict.fromkeys(KEY,'U'))['counts']['right'],0)

    def test_yes_no(self):
        for x,e in [('Y','unsupported'),('N','missed')]:
            c=grade(dict.fromkeys(KEY,x))['counts']
            self.assertEqual((c[e],c['right'],c['all_four']),(6,6,0))

    def test_examples(self):
        for sample,errors in [('A',[3,0]),('B',[0,3])]:
            c=read_answers(HERE/('example-'+sample+'.csv'))['counts']
            self.assertEqual([c['unsupported'],c['missed']],errors)
            self.assertEqual((c['right'],c['all_four'],c['unresolved']),(9,0,0))

    def test_count(self):
        c=Counter()
        for row in combinations():
            c[row['right']]+=row['patterns']
        self.assertEqual(sum(c.values()),2**12)
        for k in range(13):
            self.assertEqual(c[k],comb(12,k))

    def test_margins(self):
        # Choose an error count in each of six negative and six positive cases.
        total=Counter()
        for r in combinations():
            total[r['unsupported'],r['missed']]+=r['patterns']
        for a,b in product(range(7),repeat=2):
            self.assertEqual(total[a,b],comb(6,a)*comb(6,b))

    def test_complete_groups(self):
        nine=Counter()
        for r in combinations():
            if r['right']==9:nine[r['all_four']]+=r['patterns']
        self.assertEqual(nine,{0:4**3,1:3*2*comb(4,2)*4,2:3*comb(4,3)})

    def test_rebuild(self):
        with (HERE/'patterns.csv').open(encoding='utf-8') as f:
            self.assertEqual([{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)],combinations())
        with (HERE/'answer-key.csv').open(encoding='utf-8') as f:
            self.assertEqual(list(csv.DictReader(f)),[dict(id=r['id'],task=r['task'],decision=r['key']) for r in CASES_WITH_KEYS])
        for lang in LANGS:
            for k,v in prompts(lang).items():
                self.assertEqual((HERE/lang/(k+'.txt')).read_text(encoding='utf-8'),v)

if __name__=='__main__':unittest.main()
