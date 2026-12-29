"""Independent check. Supply DocuBench v0.2.0 results/summary.json or its results directory."""
from decimal import Decimal as D
from hashlib import sha256, sha1
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parent
DIGEST = '331841359b78541bf75c019c6b575fda7635ff2d77d87283dc668311f76668e5'


def check(ok, where):
    if not ok:
        raise ValueError('Mismatch in ' + str(where))


def read(name):
    with (ROOT/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def verify(path):
    full = path.is_dir()
    raw = (path/'summary.json' if full else path).read_bytes()
    check(sha256(raw).hexdigest() == DIGEST, 'original JSON or line endings')
    src = json.loads(raw, parse_float=D)
    data = {x['doc_id']: x for x in src['per_doc']}
    names = set(src['aggregates'])
    check(len(data) == 72 and len(names) == 10, 'dimensions')
    source = read('docubench.csv')
    check(len(source) == 73 and source.pop()['doc_id'] == 'AGGREGATE', 'summary')
    check([x['doc_id'] for x in source] == list(data), 'order and IDs')
    for row in source:
        for name in names:
            check(D(row[name]) == data[row['doc_id']][name], 'score')
    keys = ('gemini', 'claude5', 'gpt')
    switches = {k: set() for k in keys}
    statuses = read('statuses.csv')
    check(len(statuses) == 216 and {(v['primary'], v['doc_id']) for v in statuses} ==
          {(a, i) for a in keys for i in data}, 'status rows')
    for row in statuses:
        a, uid, status = row['primary'], row['doc_id'], row['status']
        check(status in ('ok', 'failed'), uid)
        if full:
            blob = (path/a/(uid+'.json')).read_bytes()
            # Match Git's file fingerprint for the exact published bytes.
            git = sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
            item = json.loads(blob)
            check(git == row['blob'] and item['meta']['doc_id'] == uid
                  and item['status'] == status, uid)
        if status == 'failed':
            switches[a].add(uid)
    check([len(v) for v in switches.values()] == [7, 0, 0], 'status counts')
    expected = {(a, b, t) for a in keys for b in names-{a} for t in (90, 95, 99, 100)}
    decisions = read('decisions.csv')
    check(len(decisions) == len(data) and {v['doc_id'] for v in decisions} == set(data), 'lead IDs')
    for row in read('comparisons.csv'):
        a, b, t = row['primary'], row['backup'], int(row['cutoff_pct'])
        check((a, b, t) in expected, 'duplicate or extra comparison')
        expected.remove((a, b, t))
        first = {i for i in data if data[i][a]*100 >= t}
        second = {i for i in data if data[i][b]*100 >= t}
        swap = switches[a]
        result = (second & swap) | (first - swap)
        groups = {'both': first & second, 'neither': set(data) - first - second,
                  'recovered': (second - first) & swap, 'missed': second - first - swap,
                  'lost': (first - second) & swap, 'kept': first - second - swap}
        metrics = dict(files=len(data), first_passes=len(first), backup_passes=len(second),
                       switches=len(swap), recovered=len(result-first), lost=len(first-result),
                       final_passes=len(result), missed=len(second-first-swap),
                       neither=len(groups['neither']), ceiling=len(first | second))
        check(row == dict(primary=a, backup=b, cutoff_pct=str(t),
                          **{k: str(v) for k, v in metrics.items()}), (a, b, t))
        if (a, b, t) == ('gemini', 'docupipe_high', 95):
            for d in decisions:
                i = d['doc_id']
                check(D(d['first']) == data[i][a] and D(d['backup']) == data[i][b] and
                      int(d['passes']) == (i in result) and int(d['switch']) == (i in swap)
                      and i in groups[d['outcome']], i)
    check(not expected, 'missing comparisons')
    print('Checked 720 scores, 108 comparisons and 72 decisions.')
    print('Checked 216 upstream status records.' if full else
          'Used supplied statuses. Pass the results directory to verify all 216 records.')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
