"""Count exact file copies by folder. Python 3.9+ standard library, no networking."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

KEY = re.compile(r'[A-Za-z0-9\u0660-\u0669\u06f0-\u06f9][A-Za-z0-9_\u0660-\u0669\u06f0-\u06f9-]{0,63}')
DIGEST = re.compile('[0-9a-f]{64}')

def location(key, filename):
    if not isinstance(key, str) or not KEY.fullmatch(key):
        raise ValueError('Use a folder ID of 1–64 letters A–Z or a–z, digits, underscores or hyphens. Start with a letter or digit.')
    if not isinstance(filename,str) or not filename or filename.startswith('.') or '/' in filename or '\\' in filename:
        raise ValueError('Use visible files directly under each ID.')
    if any(ord(c)<32 or ord(c)==127 or 0x202a<=ord(c)<=0x202e or 0x2066<=ord(c)<=0x2069 for c in filename):
        raise ValueError('Filename contains control characters.')

def scan(path):
    root=Path(path)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Select a folder without symbolic links.')
    rows=[]
    ignored=0
    for folder in sorted(root.iterdir()):
        if folder.is_symlink():
            raise ValueError('Symbolic link in selected folder.')
        if folder.name=='.DS_Store' and folder.is_file():
            ignored+=1
            continue
        if not folder.is_dir():
            raise ValueError('The top level must contain only ID folders.')
        location(folder.name, 'entry')
        for f in sorted(folder.iterdir()):
            if f.is_symlink() or not f.is_file():
                raise ValueError('Expected regular files, no links or deeper folders.')
            if f.name=='.DS_Store':
                ignored+=1
                continue
            location(folder.name,f.name)
            st=f.stat()
            if st.st_size==0:
                raise ValueError('Empty file. Check the source folder.')
            h=sha256()
            with f.open('rb') as file:
                for block in iter(lambda:file.read(1024*1024),b''):
                    h.update(block)
            end=f.stat()
            if (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)!=(end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns):
                raise ValueError('A file changed during the scan. Use a fixed copy.')
            rows.append((folder.name,f.name,h.hexdigest()))
    if not rows:
        raise ValueError('No files to compare. Empty folders have no assignments.')
    return rows,ignored

def compare(trusted,delivered):
    """Inputs contain (ID, filename, content digest). Each occurrence counts."""
    def index(rows):
        table=defaultdict(list)
        names=set()
        for key,name,h in rows:
            location(key,name)
            if not isinstance(h,str) or not DIGEST.fullmatch(h):
                raise ValueError('Invalid content digest')
            if (key,name) in names:
                raise ValueError('Duplicate file path')
            names.add((key,name))
            table[key,h].append(name)
        if not names:
            raise ValueError('No files to compare')
        return table
    a,b=index(trusted),index(delivered)
    expected=Counter({k:len(v) for k,v in a.items()})
    actual=Counter({k:len(v) for k,v in b.items()})
    def reduce_axis(counter,axis):
        out=Counter()
        for pair,n in counter.items():
            out[pair[axis]]+=n
        return out
    approved=defaultdict(set)
    for key,h in a:
        approved[h].add(key)
    details=[]
    for key,h in sorted(set(a)|set(b)):
        want,got=expected[key,h],actual[key,h]
        if want==got:
            continue
        issue=('missing' if want>got else 'extra' if want else 'other_id' if approved[h] else 'unseen')
        details.append(dict(id=key,issue=issue,digest=h,expected=want,actual=got,
                            known_ids=sorted(approved[h]),source=sorted(a.get((key,h),[])),
                            delivery=sorted(b.get((key,h),[]))))
    return dict(trusted=len(trusted),delivered=len(delivered),
                counts_equal=reduce_axis(expected,0)==reduce_axis(actual,0),
                contents_equal=reduce_axis(expected,1)==reduce_axis(actual,1),
                assignments_equal=expected==actual,
                retained=sum((expected&actual).values()),missing=sum((expected-actual).values()),
                unexpected=sum((actual-expected).values()),changed_ids=len({r['id'] for r in details}),
                issues=details)

def compare_folders(trusted,delivered):
    left,right=Path(trusted),Path(delivered)
    if left.resolve()==right.resolve() or left.resolve() in right.resolve().parents or right.resolve() in left.resolve().parents:
        raise ValueError('Select two separate folders.')
    a,i=scan(left)
    b,j=scan(right)
    report=compare(a,b)
    report['ignored_ds_store']=i+j
    return report

def main():
    parser=argparse.ArgumentParser(description='Compare trusted and delivered file assignments offline. The JSON contains local file names and IDs.')
    parser.add_argument('trusted')
    parser.add_argument('delivered')
    args=parser.parse_args()
    try:
        report=compare_folders(args.trusted,args.delivered)
    except (OSError,ValueError) as err:
        print('Cannot compare folders. '+(str(err) if isinstance(err,ValueError) else 'Check file access.'),file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2,ensure_ascii=True))
    return 0 if report['assignments_equal'] else 1

if __name__=='__main__':
    sys.exit(main())
