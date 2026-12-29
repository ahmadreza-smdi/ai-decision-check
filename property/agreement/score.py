"""Reproduce the 900-way rankings from archived float32 vectors. Requires NumPy."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile
from pairs import LANGUAGES, IDS, ORDER, texts

ROOT = Path(__file__).resolve().parent
SCALE = 10_000_000
ORIGINAL = '9e4d384255c00059a2ab1b9759e8ac4239258a965397fa70c0349070bd30e5aa'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def archived():
    raw = (ROOT / 'source/ranks.csv').read_bytes()
    if digest(raw) != ORIGINAL:
        raise ValueError('Different source rankings')
    records = {}
    for r in csv.DictReader(io.StringIO(raw.decode())):
        if r['query'] != 'ascii' or r['catalogue'] != 'ascii':
            continue
        key = (r.pop('language'), r.pop('subject'), r.pop('source'))
        r.pop('query')
        r.pop('catalogue')
        if key in records:
            raise ValueError('Duplicate old ranking')
        records[key] = r
    if len(records) != 5400:
        raise ValueError('Missing old ranking')
    return records

def vectors(folder, language):
    import numpy as np
    spec = json.loads((folder/'runtime.json').read_text(encoding='utf-8'))['labels'][language]
    with zipfile.ZipFile(folder/'vectors.zip') as archive:
        block = archive.read(language+'.f32')
    if not spec['reverse_verified'] or digest(block)!=spec['data_sha256'] or spec['count']!=4500:
        raise ValueError('Wrong model output')
    if digest('\n'.join(texts(language)).encode())!=spec['text_sha256']:
        raise ValueError('Check generated labels')
    v = np.frombuffer(block,dtype='<f4').reshape(5,900,384).astype('float64')
    if not np.allclose(np.linalg.norm(v,axis=-1),1,atol=1e-6,rtol=0):
        raise ValueError('Expected normalized vectors')
    return v

def block(x, y):
    import numpy as np
    scores = np.rint((x @ y.T)*SCALE).astype(np.int32)
    for i, row in enumerate(scores):
        high = row.max()
        actual = row[i]
        yield dict(best_rank=str(1+int((row>actual).sum())),worst_rank=str(int((row>=actual).sum())),
                   correct_score=f'{actual/SCALE:.7f}', top_id=str(IDS[int(row.argmax())]),
                   top_score=f'{high/SCALE:.7f}',top_ties=str(int((row==high).sum())))

def compute(folder):
    old=archived()
    results=[]
    for j in range(4):
        for lang in LANGUAGES:
            v=vectors(folder,lang)
            for n,r in zip(IDS,block(v[j],v[4]),strict=True):
                if j<2 and old.pop((lang,ORDER[j],str(n)))!=r:
                    raise ValueError('Original result mismatch')
                if j>=2 and old:
                    raise ValueError('Missing reproduction')
                results.append(dict(language=lang,subject=ORDER[j],source=str(n),**r))
        if j==1:
            print('Reproduced 5400 earlier search results before scoring the two new labels.',flush=True)
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(results[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(results)
    return buf.getvalue().encode()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vectors',type=Path,default=ROOT/'source')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    blob=compute(args.vectors)
    out=ROOT/'rankings.csv'
    if args.write:
        out.write_bytes(blob)
    if out.read_bytes()!=blob:
        raise SystemExit('Ranking file differs')
    print('10800 rankings verified',digest(blob))
