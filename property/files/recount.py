"""Recheck the recorded preview-file experiment offline using rows in Page-images.csv."""
from collections import Counter
import csv
from itertools import combinations
from math import comb
from pathlib import Path
from check_files import compare

def summary(rows):
    assert len({r['id'] for r in rows})==len(rows)
    def count_pairs(*fields):
        groups=Counter(tuple(r[k] for k in fields) for r in rows)
        return sum(comb(n,2) for n in groups.values())
    n=comb(len(rows),2)
    same_family=count_pairs('family')
    same_bytes=count_pairs('sha256')
    both=count_pairs('family','sha256')
    return [(True,True,both),(True,False,same_family-both),(False,True,same_bytes-both),
            (False,False,n-same_family-same_bytes+both)]

def trials(rows):
    """The two exchanged pages are enough. Every other folder is identical in both batches."""
    for a,b in combinations(rows,2):
        i,j=a['id'],b['id']
        x,y=a['sha256'],b['sha256']
        result=compare([(i,'cover',x),(j,'cover',y)], [(i,'cover',y),(j,'cover',x)])
        assert result['counts_equal'] and result['contents_equal']
        assert result['assignments_equal']==(x==y)
        assert result['missing']==result['unexpected']==result['changed_ids']==(0 if x==y else 2)
        yield a['family']==b['family'],result['assignments_equal']

def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    with (Path(__file__).parent/'Page-images.csv').open(encoding='utf-8',newline='')as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==360 and len(set(r['sha256']for r in rows))==124
    results=Counter(trials(rows))
    answer=summary(rows)
    assert sum(results.values())==64620
    assert results=={(f,d):n for f,d,n in answer}
    for fam,identical,n in answer:
        print('same path family',fam,'identical file bytes',identical,'pairs',n)
    print('Changed assignments',sum(n for _,same,n in answer if not same))
if __name__=='__main__':
    main()
