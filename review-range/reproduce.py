"""Recalculate the per-action ranges and actual counts from the coded study."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys

from review_range import bounds

FOLDER = Path(__file__).resolve().parent
RUNS = FOLDER.parent / 'tool-errors' / 'runs.csv'
KINDS = ('all', 'exchange', 'items', 'return', 'cancel', 'address', 'payment')
DIGEST = '71436512d5c262cb007c9133daf1dd1e4405814172499045d4d86effdeed76e1'


def recount(source=RUNS):
    data = source.read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError('Expected the published tool-errors-v1.0.0 runs.csv')
    hist = {k: Counter() for k in KINDS}
    errors, affected, seen = Counter(), Counter(), set()
    for row in csv.DictReader(data.decode().splitlines()):
        key = row['agent'], row['trial'], row['case']
        if key in seen:
            raise ValueError('Duplicate run')
        seen.add(key)
        per_run = Counter()
        marked = set()
        for value in filter(None, row['events'].split('|')):
            item = re.fullmatch(r'\d+:\d+:\d+\.([a-z]+):\d+:([01])', value)
            if not item or item[1] not in KINDS[1:]:
                raise ValueError('Unknown event')
            for k in ('all', item[1]):
                per_run[k] += 1
                if item[2] == '1':
                    errors[k] += 1
                    marked.add(k)
        for k, count in per_run.items():
            hist[k][count] += 1
        affected.update(marked)
    if len(seen) != 1824:
        raise ValueError('Unexpected number of runs')
    for k in KINDS:
        result = bounds(hist[k], errors=errors[k])
        if not result['min_runs'] <= affected[k] <= result['max_runs']:
            raise ValueError('Observed value outside the limits')
        yield [k, result['calls'], result['runs_with_calls'], errors[k], result['min_runs'],
               affected[k], result['max_runs']]


def write(stream):
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['action', 'calls', 'runs_with_calls', 'errors', 'min_runs', 'observed_runs', 'max_runs'])
    writer.writerows(recount())


if __name__ == '__main__':
    write(sys.stdout)
