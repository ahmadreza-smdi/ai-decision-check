"""Replay a recorded backup trigger on matched document scores. Ahmadreza Samadi."""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
REV = '62566c81e84089f23bf93b6ba4cccc2ec32d2259'
SCORES = '08f066273f0f532264694eddfb3033fe1dec39aa882bffad91b1eb4ec29f0e77'
FLAGS = '3f45a8fa937738e585324a76ad8213aa38123298ef0deb8586393b9c1bcd7f60'
DIRECT = ('gemini', 'claude5', 'gpt')
CUTS = (90, 95, 99, 100)
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,62}')
SCORE = re.compile(r'0(?:\.[0-9]{1,20})?|1(?:\.0{1,20})?')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def score(text):
    require(SCORE.fullmatch(text), "Use scores from 0 to 1 with up to 20 decimal places.")
    return Decimal(text)


def custom(text):
    """Fixed columns. A switch of 1 replaces the entire first result."""
    lines = text.strip('\r\n').splitlines()
    require(2 <= len(lines) <= 5001, "Supply the header and 1 to 5,000 complete pairs.")
    require(lines[0] == 'doc_id,first,backup,switch', "Check header and column order.")
    data = {}
    for i, line in enumerate(lines[1:], 2):
        fields = line.split(',')
        require(len(fields) == 4, f"Use four plain columns on line {i}.")
        uid, a, b, flag = fields
        require(ID.fullmatch(uid) and uid not in data and uid.upper() != 'AGGREGATE',
                f"Check anonymous ID on line {i}.")
        require(flag in ('0', '1'), f"Expected switch 0 or 1 on line {i}.")
        data[uid] = (score(a), score(b), flag == '1')
    return data


def pinned(name, digest):
    blob = (ROOT/name).read_bytes()
    require(sha256(blob).hexdigest() == digest, "Check upstream bytes and LF endings for " + name)
    return list(csv.DictReader(blob.decode('utf-8').splitlines()))


def benchmark():
    raw = pinned('docubench.csv', SCORES)
    require(raw.pop()['doc_id'] == 'AGGREGATE' and len(raw) == 72, 'Check denominator.')
    table = {}
    for row in raw:
        uid = row.pop('doc_id')
        require(uid not in table and len(row) == 10, 'Check score columns and IDs.')
        table[uid] = {k: score(v) for k, v in row.items()}
    flags = {key: {} for key in DIRECT}
    for r in pinned('statuses.csv', FLAGS):
        key, uid = r['primary'], r['doc_id']
        require(key in DIRECT and uid not in flags[key] and r['status'] in ('ok', 'failed'),
                'Unexpected status row.')
        flags[key][uid] = r['status'] == 'failed'
    require(all(set(v) == set(table) for v in flags.values()), 'Status coverage differs.')
    return table, flags


def classify(a, b, flag, threshold):
    """Keep the trigger independent of the two evaluation scores."""
    first, backup = a >= threshold, b >= threshold
    passed = backup if flag else first
    if not first and backup:
        reason = 'recovered' if flag else 'missed'
    elif first and not backup:
        reason = 'lost' if flag else 'kept'
    else:
        reason = 'both' if first else 'neither'
    return passed, reason


def measure(data, cutoff, first='first', backup='backup'):
    require(cutoff in CUTS and data, 'Unsupported cutoff or empty trial.')
    t = Decimal(cutoff) / 100
    detail = []
    for uid, (a, b, flag) in data.items():
        passed, reason = classify(a, b, flag, t)
        detail.append(dict(doc_id=uid, first=a, backup=b, switch=int(flag),
                           passes=int(passed), outcome=reason))
    def count(label):
        return sum(r['outcome'] == label for r in detail)
    n = len(data)
    outcome = dict(primary=first, backup=backup, cutoff_pct=cutoff, files=n,
                   first_passes=sum(a >= t for a, _, _ in data.values()),
                   backup_passes=sum(b >= t for _, b, _ in data.values()),
                   switches=sum(d['switch'] for d in detail),
                   recovered=count('recovered'), lost=count('lost'),
                   final_passes=sum(d['passes'] for d in detail),
                   missed=count('missed'), neither=count('neither'),
                   ceiling=n-count('neither'))
    return outcome, detail


def trials():
    table, flags = benchmark()
    for primary in DIRECT:
        for alt in sorted(next(iter(table.values()))):
            if primary == alt:
                continue
            data = {i: (r[primary], r[alt], flags[primary][i]) for i, r in table.items()}
            for cut in CUTS:
                yield measure(data, cut, primary, alt)


def export(rows, stream):
    w = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='Private CSV like example.csv')
    parser.add_argument('--primary', choices=DIRECT, default='gemini')
    parser.add_argument('--backup', default='docupipe_high')
    parser.add_argument('--cutoff', choices=CUTS, type=int, default=95)
    parser.add_argument('--detail', action='store_true', help='Print outcomes by document')
    parser.add_argument('--all', action='store_true', help='Repeat all 108 benchmark comparisons')
    opt = parser.parse_args()
    try:
        if opt.all:
            require(not (opt.input or opt.detail), 'Use --all alone.')
            export([r for r, _ in trials()], sys.stdout)
            return
        if opt.input:
            result, detail = measure(custom(opt.input.read_text(encoding='utf-8-sig')), opt.cutoff)
        else:
            table, flags = benchmark()
            a, b = opt.primary, opt.backup
            require(b in next(iter(table.values())) and b != a, 'Choose a different backup column.')
            data = {i: (r[a], r[b], flags[a][i]) for i, r in table.items()}
            result, detail = measure(data, opt.cutoff, a, b)
        export(detail if opt.detail else [result], sys.stdout)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
