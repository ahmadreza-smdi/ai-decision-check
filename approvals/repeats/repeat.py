"""Reproduce the repeated-pass review study, version 1.0.0. Python 3.10+."""
from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import io
from itertools import permutations
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DIGEST = 'c9f006c257b8da033fd6966d8cb9582cfb3f616f144594f008c9366b95a339f5'
AGENTS = ['claude-3-7-sonnet-20250219', 'gpt-4.1-2025-04-14', 'gpt-4.1-mini-2025-04-14',
          'o4-mini-2025-04-16']
TRIALS = (1, 2, 3, 4)
UNITS = ('requests', 'order_actions', 'conversation')
DIRECTIONS = list(permutations(TRIALS, 2))


def input_rows(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Use the published runs.csv with its original line endings')
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))


def group(rows):
    groups = defaultdict(dict)
    for r in rows:
        key = (r['agent'], r['case'])
        t = int(r['trial'])
        if t in groups[key] or t not in TRIALS or r['pass'] not in ('0', '1'):
            raise ValueError('Duplicate trial, bad trial or bad score')
        events = r['requests'].split('|') if r['requests'] else []
        if not all(re.fullmatch(r'[1-9]\d*\.(items|address|payment|cancel|exchange|return)', e)
                   for e in events):
            raise ValueError('Unexpected event')
        groups[key][t] = (int(r['pass']), len(events), len(set(events)), int(bool(events)))
    if set(groups) != {(a, f'T{i:03}') for a in AGENTS for i in range(1, 115)}:
        raise ValueError('Expected 114 tasks per configuration')
    for (agent, case), group_runs in sorted(groups.items()):
        if sorted(group_runs) != list(TRIALS):
            raise ValueError('Incomplete series')
        fields = dict(agent=agent, case=case, passes=sum(v[0] for v in group_runs.values()))
        for j, unit in enumerate(UNITS, 1):
            values = [group_runs[t][j] for t in TRIALS]
            fields.update({f'{unit}_{t}': values[t-1] for t in TRIALS})
            fields[unit + '_range'] = max(values) - min(values)
        yield fields


def capacity(series, i, j):
    """Treat run i as the allowance and run j as a different observed need."""
    gaps = [v[j-1] - v[i-1] for v in series]
    return dict(budget_trial=i, replay_trial=j, tasks=len(series),
                budget=sum(v[i-1] for v in series), demand=sum(v[j-1] for v in series),
                short=sum(x > 0 for x in gaps), exact=gaps.count(0), spare=sum(x < 0 for x in gaps),
                fixed_gap=sum(max(0, x) for x in gaps), pooled_gap=max(0, sum(gaps)))


def tables(rows):
    groups = list(group(rows))
    results, comparisons, tiers = [], [], []
    for agent in AGENTS:
        passes = Counter(g['passes'] for g in groups if g['agent'] == agent)
        tiers.append(dict(agent=agent, **{f'passed_{i}': passes[i] for i in range(5)}))
        for unit in UNITS:
            series = [[g[f'{unit}_{t}'] for t in TRIALS] for g in groups
                      if g['agent'] == agent and g['passes'] == 4]
            pairs = [capacity(series, i, j) for i, j in DIRECTIONS]
            comparisons.extend(dict(agent=agent, unit=unit, **p) for p in pairs)
            n = len(series)
            active = sum(any(v) for v in series)
            variable = sum(len(set(v)) > 1 for v in series)
            totals = {k: sum(p[k] for p in pairs)
                      for k in ('short', 'exact', 'spare', 'fixed_gap', 'pooled_gap')}
            results.append(dict(agent=agent, unit=unit, all_pass=n, variable=variable,
                                always_zero=n-active, active=active, active_variable=variable,
                                comparisons=12*n, **totals))
    return {'groups.csv': groups, 'tiers.csv': tiers, 'summary.csv': results,
            'capacity.csv': comparisons}


def render(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue().encode('utf-8')


def source():
    f = HERE / 'runs.csv'
    return f if f.exists() else HERE.parent / 'runs.csv'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=Path, default=source())
    parser.add_argument('--out', type=Path, help='Create a new output directory. Default checks files.')
    args = parser.parse_args()
    outputs = tables(input_rows(args.runs.read_bytes()))
    if args.out:
        args.out.mkdir(exist_ok=False)
    for name, records in outputs.items():
        raw = render(records)
        if args.out:
            (args.out / name).write_bytes(raw)
        elif (HERE / name).read_bytes() != raw:
            raise SystemExit('Mismatch in ' + name)
        print(name, len(records), 'written' if args.out else 'verified')


if __name__ == '__main__':
    main()
