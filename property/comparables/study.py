"""Replay the three selection rules with Python 3.10+ and the UCI ZIP. No network access."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import csv
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from statistics import median
import xml.etree.ElementTree as ET
import zipfile

ARCHIVE = 'aa437bdac3ca23200258a0a58d251c0af90651aeaf7c7a07aaa714f0f9f25e2c'
WORKBOOK = '597d72fcc6c0539e6035a033ddb387db48fff3fb1f3c98fee31fe081c64a9059'
RULES = ('sales', 'locations', 'medians')
SETTINGS = [('five', 5, False, False), ('three', 3, False, False), ('seven', 7, False, False),
            ('reverse_id', 5, True, False), ('exclude_same_pair', 5, False, True)]


@dataclass(frozen=True)
class Sale:
    number: int
    date: float
    pair: tuple
    price: Fraction


def load(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != ARCHIVE:
        raise ValueError('Use the unmodified UCI release listed in SOURCES.md.')
    with zipfile.ZipFile(BytesIO(raw)) as z:
        book = z.read('Real estate valuation data set.xlsx')
    if sha256(book).hexdigest() != WORKBOOK:
        raise ValueError('Unexpected workbook')
    with zipfile.ZipFile(BytesIO(book)) as z:
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    records = []
    for i, row in enumerate(sheet.findall('.//{*}row')[1:], 1):
        values = {c.get('r')[0]: c.findtext('{*}v') for c in row.findall('{*}c')}
        if int(values['A']) != i:
            raise ValueError('Unexpected source ID')
        pair = tuple(float(values[k]) for k in ('F', 'G'))
        price = float(values['H'])
        if round(price, 1) != price or any(round(v, 5) != v for v in pair):
            raise ValueError('Review the precision of the new input')
        records.append(Sale(i, float(values['B']), pair, Fraction(round(10 * price), 10)))
    if len(records) != 414 or len({r.date for r in records}) != 12:
        raise ValueError('Check row and period counts')
    return records


def distance_mm(left, right):
    lat1, lon1 = map(radians, left)
    lat2, lon2 = map(radians, right)
    h = sin((lat2 - lat1) / 2)**2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2)**2
    return round(12_742_000_000 * asin(sqrt(min(1, h))))


def choose(records, target, k=5, reverse=False, exclude=False):
    """Select evidence without using the target price. Group labels are local to the target."""
    if k <= 0 or k % 2 == 0:
        raise ValueError('Use a positive odd neighborhood size')
    earlier = [r for r in records if r.date < target.date]
    distances = {r.pair: distance_mm(target.pair, r.pair) for r in earlier}
    if exclude:
        earlier = [r for r in earlier if r.pair != target.pair]
    earlier.sort(key=lambda r: (distances[r.pair], -r.date, -r.number if reverse else r.number))
    grouped = defaultdict(list)
    for r in earlier:
        grouped[r.pair].append(r)
    if len(grouped) < k:
        raise ValueError('Too few eligible locations for this comparison')
    groups = list(grouped.values())[:k]
    picked = earlier[:k]
    readings = {
        'sales': median(s.price for s in picked),
        'locations': median(g[0].price for g in groups),
        'medians': median(median(r.price for r in g) for g in groups),
    }
    return dict(number=target.number, date=target.date, seen=target.pair in distances,
                count=len(earlier), locations=len(grouped), distinct=len({r.pair for r in picked}),
                picked=picked, groups=groups, distance=distances, predicted=readings)


def score(records, target, k=5, reverse=False, exclude=False):
    case = choose(records, target, k, reverse, exclude)
    errors = {r: abs(p - target.price) for r, p in case['predicted'].items()}
    case.update(actual=target.price, error=errors, pair=target.pair)
    return case


def price(value):
    return f'{float(value):.2f}'


def number(value):
    return f'{float(value):.6f}'


def case_row(c):
    fields = dict(id=c['number'], period=c['date'], eligible_sales=c['count'],
                  eligible_pairs=c['locations'], prior_same_pair=int(c['seen']),
                  pairs_in_first_five=c['distinct'], actual=price(c['actual']))
    for rule in RULES:
        fields[rule] = price(c['predicted'][rule])
        fields['error_' + rule] = price(c['error'][rule])
    fields['sales_ids'] = ' '.join(str(x.number) for x in c['picked'])
    fields['location_ids'] = ' '.join(str(g[0].number) for g in c['groups'])
    return fields


def evidence(c):
    ids = {x.number for x in c['picked']}
    for rank, group in enumerate(c['groups'], 1):
        for j, r in enumerate(group):
            yield dict(test_id=c['number'], pair_rank=rank, earlier_id=r.number, period=r.date,
                       distance_mm=c['distance'][r.pair], unit_price=price(r.price),
                       first_five=int(r.number in ids), first_at_pair=int(not j))


def mean_error(cases, rule, balanced=False):
    if not cases:
        raise ValueError('An empty group has no error rate')
    if balanced:
        by_pair = defaultdict(list)
        for c in cases:
            by_pair[c['pair']].append(c['error'][rule])
        values = [sum(v) / len(v) for v in by_pair.values()]
    else:
        values = [c['error'][rule] for c in cases]
    return sum(values) / len(values)


def summarize(setting, k, group, cases):
    result = dict(setting=setting, neighbors=k, group=group, cases=len(cases),
                  target_pairs=len({c['pair'] for c in cases}),
                  repeated=sum(c['distinct'] < k for c in cases))
    losses = {rule: mean_error(cases, rule) for rule in RULES}
    for r in RULES:
        result[r + '_mae'] = number(losses[r])
        result[r + '_pair_mae'] = number(mean_error(cases, r, True))
        if r == 'sales':
            continue
        result[r + '_delta'] = number(losses[r] - losses['sales'])
        result[r + '_changed'] = sum(c['predicted'][r] != c['predicted']['sales'] for c in cases)
        diffs = [c['error'][r] - c['error']['sales'] for c in cases]
        result[r + '_lower'] = sum(d < 0 for d in diffs)
        result[r + '_equal'] = diffs.count(0)
        result[r + '_higher'] = sum(d > 0 for d in diffs)
    return result


def analysis(records):
    dates = sorted({x.date for x in records})[-4:]
    test = sorted((x for x in records if x.date in dates), key=lambda x: (x.date, x.number))
    summaries = []
    for setting, k, reverse, exclude in SETTINGS:
        cases = [score(records, x, k, reverse, exclude) for x in test]
        summaries.append(summarize(setting, k, 'all', cases))
        if setting != 'five':
            continue
        main = cases
        for date in dates:
            summaries.append(summarize(setting, k, str(date), [x for x in cases if x['date'] == date]))
        for seen in [True, False]:
            summaries.append(summarize(setting, k, 'seen' if seen else 'unseen',
                                       [x for x in cases if x['seen'] == seen]))
    return {'summary.csv': summaries, 'cases.csv': [case_row(c) for c in main],
            'evidence.csv': [row for c in main for row in evidence(c)]}


def encode(rows):
    out = StringIO()
    w = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode('utf-8')


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', help='Unmodified ZIP from the UCI data page')
    parser.add_argument('--out', type=Path, help='Write into a new directory instead of verifying')
    args = parser.parse_args()
    outputs = analysis(load(args.archive))
    if args.out:
        args.out.mkdir()
    for name, result in outputs.items():
        data = encode(result)
        if args.out:
            (args.out / name).write_bytes(data)
        elif (Path(__file__).resolve().parent / name).read_bytes() != data:
            raise SystemExit('Results differ in ' + name)
        print(f'{name} · {len(result)} rows')


if __name__ == '__main__':
    run()
