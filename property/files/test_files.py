import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import json
from check_files import compare, compare_folders, scan

ROOT=Path(__file__).resolve().parent
S=ROOT/'examples'
def row(k='304',f='name.txt',b=b'test'):
    return k,f,hashlib.sha256(b).hexdigest()

class Check(unittest.TestCase):
    def demo(self,key):
        return compare_folders(S/'trusted',S/key)

    def test_swap(self):
        r=self.demo('swap')
        self.assertTrue(r['contents_equal'] and r['counts_equal'])
        self.assertFalse(r['assignments_equal'])
        self.assertEqual((r['changed_ids'],r['retained'],r['missing'],r['unexpected']),(2,2,2,2))
        self.assertEqual(sorted(x['issue']for x in r['issues']),['missing','missing','other_id','other_id'])

    def test_renamed(self):
        r=self.demo('rename')
        self.assertTrue(r['assignments_equal'])
        self.assertEqual(r['retained'],4)
        self.assertEqual(r['issues'],[])

    def test_repeated(self):
        r=self.demo('copy')
        self.assertTrue(r['counts_equal'])
        self.assertFalse(r['contents_equal'])
        self.assertEqual([x['id'] for x in r['issues']],['403']*2)
        self.assertEqual(sorted(x['issue'] for x in r['issues']),['extra','missing'])

    def test_changed(self):
        r=self.demo('edit')
        self.assertEqual(sorted(x['issue'] for x in r['issues']),['missing','unseen'])

    def test_lost_folder(self):
        r=self.demo('missing')
        self.assertEqual(r['changed_ids'],1)
        self.assertEqual((r['missing'],r['unexpected']),(2,0))

    def test_added_folder(self):
        r=compare([row()],[row(),row('403')])
        self.assertEqual(r['issues'][0]['known_ids'],['304'])

    def test_duplicate_in_reference(self):
        a=[row(),row(f='other.txt')]
        r=compare(a,a[:1])
        self.assertEqual((r['missing'],r['retained']),(1,1))
        self.assertEqual(r['issues'][0]['expected'],2)

    def test_multiple_known(self):
        r=compare([row(),row('401')],[row('7')])
        self.assertEqual([v for v in r['issues']if v['issue']=='other_id'][0]['known_ids'],['304','401'])

    def test_different_digits(self):
        for other in ['٣٠٤','۳۰۴','0304','304-','304a']:
            r=compare([row()],[row(other)])
            self.assertTrue(r['contents_equal'])
            self.assertEqual(r['changed_ids'],2)

    def test_case(self):
        self.assertFalse(compare([row('A')],[row('a')])['assignments_equal'])

    def test_order(self):
        a=[row('304'),row('403'),row('403','lobby.txt',b'x')]
        self.assertTrue(compare(a,list(reversed(a)))['assignments_equal'])

    def test_untrusted_ids(self):
        for code in ('../x','.','-a','=SUM','A A','1/2','1\\2','', 'A'*65):
            with self.assertRaises(ValueError):
                compare([row(code)],[row()])

    def test_names(self):
        for name in ('','.hidden','new/old','b\n','b\u202ed','b\x7f','a\\x'):
            with self.assertRaises(ValueError):
                compare([row(f=name)],[row()])

    def test_duplicate_path(self):
        with self.assertRaises(ValueError):
            compare([row(),row()],[row()])

    def test_bad_digest(self):
        with self.assertRaises(ValueError):
            compare([row()],[('A','s','xxx')])

    def test_same_root(self):
        with self.assertRaises(ValueError):
            compare_folders(S/'trusted',S/'trusted')

    def test_nested_root(self):
        with self.assertRaises(ValueError):
            compare_folders(S,S/'trusted')

    def test_ds_store(self):
        with TemporaryDirectory()as d:
            root=Path(d)
            (root/'304').mkdir()
            for n in ('.DS_Store','304/.DS_Store','304/a.txt'):
                (root/n).write_bytes(b'test')
            self.assertEqual(scan(root),([row(f='a.txt')],2))

    def test_bad_structure(self):
        for path in ('one.txt','304/bad/x.txt','304/.hidden'):
            with TemporaryDirectory()as d:
                f=Path(d)/path
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_bytes(b'abc')
                with self.assertRaises(ValueError):
                    scan(d)

    def test_empty(self):
        with TemporaryDirectory()as d:
            with self.assertRaises(ValueError):
                scan(d)
            (Path(d)/'304').mkdir()
            (Path(d)/'304'/'a.txt').write_bytes(b'')
            with self.assertRaises(ValueError):
                scan(d)

    def test_link(self):
        with TemporaryDirectory()as d:
            f=Path(d)/'304'
            try:
                f.symlink_to(S/'trusted'/'304',target_is_directory=True)
            except OSError:
                self.skipTest('Cannot create a temporary symlink on this system')
            with self.assertRaises(ValueError):
                scan(d)

    def test_exit_codes(self):
        for folder,code in [('rename',0),('swap',1),('trusted',2)]:
            p=subprocess.run([sys.executable,'-B',str(ROOT/'check_files.py'),str(S/'trusted'),str(S/folder)],capture_output=True)
            self.assertEqual(p.returncode,code)
            if code<2:
                self.assertEqual(json.loads(p.stdout),self.demo(folder))

if __name__=='__main__':
    unittest.main()
