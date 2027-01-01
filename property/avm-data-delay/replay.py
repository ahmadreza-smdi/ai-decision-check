"""AVM data delay study. Python 3.10+ standard library, local files only."""
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import median
import csv
import io
import math
import sys
import xml.etree.ElementTree as ET
import zipfile

ARCHIVE = 'aa437bdac3ca23200258a0a58d251c0af90651aeaf7c7a07aaa714f0f9f25e2c'
BOOK = '597d72fcc6c0539e6035a033ddb387db48fff3fb1f3c98fee31fe081c64a9059'


@dataclass(frozen=True)
class Sale:
    id: int
    group: int
    lat: float
    lon: float
    tenths: int


def extract(data, expected, member):
    if sha256(data).hexdigest() != expected:
        raise ValueError('Input differs from the original UCI release in the design notes.')
    with zipfile.ZipFile(io.BytesIO(data)) as container:
        return container.read(member)


def load(path):
    book = extract(Path(path).read_bytes(), ARCHIVE, 'Real estate valuation data set.xlsx')
    xml = extract(book, BOOK, 'xl/worksheets/sheet1.xml')
    raw = [{cell.get('r')[0]: cell.findtext('{*}v') for cell in row.findall('{*}c')}
           for row in ET.fromstring(xml).findall('.//{*}row')[1:]]
    dates = sorted({Decimal(row['B']) for row in raw})
    records = []
    for row in raw:
        value = Decimal(row['H']) * 10
        # Some XLSX decimals carry binary floating-point residue far below one tenth.
        if not (value > 0 and abs(value - round(value)) < Decimal('1e-10')):
            raise ValueError('Unexpected unit or precision')
        records.append(Sale(int(row['A']), 1 + dates.index(Decimal(row['B'])),
                            float(row['F']), float(row['G']), round(value)))
    if [r.id for r in records] != list(range(1, 415)) or len(dates) != 12:
        raise ValueError('Unexpected data structure')
    return records, dates


def separation(a, b):
    """Haversine distance in rounded mm for reproducible tie ordering only."""
    a1, a2 = map(math.radians, (a.lat, b.lat))
    dlon = math.radians(a.lon) - math.radians(b.lon)
    h = (math.sin((a2 - a1) / 2)**2 +
         math.cos(a1) * math.cos(a2) * math.sin(dlon / 2)**2)
    return round(12_742_000_000 * math.asin(min(1, math.sqrt(h))))


def eligible(target, rows, withheld, reverse_ids=False):
    if type(withheld) is not int or withheld < 0:
        raise ValueError('Use a nonnegative integer for the number of groups withheld')
    pool = [r for r in rows if r.group < target.group - withheld and r.id != target.id]
    pool.sort(key=lambda r: (separation(target, r), -r.group, -r.id if reverse_ids else r.id))
    if len(pool) < 5:
        raise ValueError('Fewer than five eligible earlier sales')
    return pool[:5]


def prediction(pool):
    if len(pool) != 5 or len({r.id for r in pool}) != 5:
        raise ValueError('Need five distinct observations')
    return median(r.tenths for r in pool)


def flag(actual, estimate, percent=20):
    if actual <= 0 or estimate <= 0 or not 0 < percent <= 100:
        raise ValueError('Check prices and cutoff')
    return int(100 * abs(estimate - actual) >= percent * actual)


def pairs(rows, withheld=1, reverse_ids=False):
    if len({s.id for s in rows}) != len(rows):
        raise ValueError('Repeated row ID')
    output = []
    for target in sorted(rows, key=lambda x: (x.group, x.id)):
        if target.group < 9:
            continue
        pools = [eligible(target, rows, n, reverse_ids) for n in (0, withheld)]
        output.append((target, *pools))
    return output


def compare(sample, withheld, reverse_ids, percent, group='all'):
    targets = [(r, x, y) for r, x, y in sample if group == 'all' or group == r.group]
    if not targets:
        raise ValueError('No targets in group')
    changes = [int({s.id for s in x} != {s.id for s in y}) for _, x, y in targets]
    estimates = [(a.tenths, prediction(x), prediction(y)) for a, x, y in targets]
    scores = [(flag(t, x, percent), flag(t, y, percent)) for t, x, y in estimates]
    errors = [(abs(t - x), abs(t - y)) for t, x, y in estimates]
    def mae(i):
        return f'{Decimal(sum(e[i] for e in errors)) / (10 * len(errors)):.6f}'
    return dict(withheld_groups=withheld, id_order='desc' if reverse_ids else 'asc',
                cutoff_pct=percent, group=group, targets=len(scores), sets_changed=sum(changes),
                estimates_changed=sum(x != y for _, x, y in estimates),
                error_smaller=sum(a > b for a, b in errors), error_equal=sum(a == b for a, b in errors),
                error_larger=sum(a < b for a, b in errors), baseline_mae=mae(0), delayed_mae=mae(1),
                baseline_large=sum(a for a, _ in scores), delayed_large=sum(b for _, b in scores),
                both_large=scores.count((1, 1)), newly_large=scores.count((0, 1)),
                no_longer_large=scores.count((1, 0)), neither_large=scores.count((0, 0)))


def sensitivity(rows):
    for delay in (1, 2):
        for reverse in (False, True):
            matched = pairs(rows, delay, reverse)
            for cutoff in (20, 10, 30):
                for group in ('all', 9, 10, 11, 12):
                    yield compare(matched, delay, reverse, cutoff, group)


def csv_text(lines):
    data = list(lines)
    dest = io.StringIO(newline='')
    writer = csv.DictWriter(dest, fieldnames=data[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    return dest.getvalue()


def trace(rows, delay=1, reverse=False, cutoff=20):
    for target, a, b in pairs(rows, delay, reverse):
        x, y = prediction(a), prediction(b)
        yield dict(id=target.id, group=target.group, recorded=f'{target.tenths / 10:.1f}',
                   baseline=f'{x / 10:.1f}', delayed=f'{y / 10:.1f}',
                   baseline_large=flag(target.tenths, x, cutoff), delayed_large=flag(target.tenths, y, cutoff),
                   earlier_ids=' '.join(str(r.id) for r in a), delayed_ids=' '.join(str(r.id) for r in b))


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != '--cases'):
        raise SystemExit('Usage: python3 replay.py path/to/uci.zip [--cases]')
    sales, _ = load(sys.argv[1])
    sys.stdout.write(csv_text(trace(sales) if len(sys.argv) == 3 else sensitivity(sales)))
