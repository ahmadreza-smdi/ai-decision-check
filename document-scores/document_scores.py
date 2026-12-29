"""Document AI score comparison by Ahmadreza Samadi. Python 3.10+, standard library."""
from argparse import ArgumentParser
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "docubench.csv"
HASH = "08f066273f0f532264694eddfb3033fe1dec39aa882bffad91b1eb4ec29f0e77"
CUTS = (90, 95, 99, 100)
LABEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,62}")
VALUE = re.compile(r"(?:0(?:\.[0-9]{1,20})?|1(?:\.0{1,20})?)")


def parse(text, benchmark=False):
    """Plain CSV: doc_id and two or more score columns. No quoting or blanks."""
    lines = text.strip('\r\n').splitlines()
    if not 3 <= len(lines) <= 5002:
        raise ValueError("Supply the header and 2 to 5000 documents.")
    header = [s.strip() for s in lines[0].split(',')]
    names = header[1:]
    if header[0] != "doc_id" or not 2 <= len(names) <= 20:
        raise ValueError("Start with doc_id and 2 to 20 configuration names.")
    if any(not LABEL.fullmatch(x) for x in names) or len(set(k.lower() for k in header)) != len(header):
        raise ValueError("Use simple, distinct column names.")
    rows = {}
    totals = None
    for line, raw in enumerate(lines[1:], 2):
        fields = [s.strip() for s in raw.split(',')]
        key = fields[0]
        if len(fields) != len(header) or not LABEL.fullmatch(key) or key in rows:
            raise ValueError(f"Check the ID and column count on line {line}.")
        if not all(VALUE.fullmatch(v) for v in fields[1:]):
            raise ValueError(f"Expected a score from 0 to 1 on line {line}.")
        values = {k: Fraction(v) for k, v in zip(names, fields[1:])}
        if key.upper() == 'AGGREGATE':
            if not benchmark or line != len(lines) or key != "AGGREGATE":
                raise ValueError("Leave summary rows out of your file.")
            totals = values
        else:
            rows[key] = values
    if len(rows) > 5000:
        raise ValueError("Limit exceeded.")
    if benchmark:
        if len(rows) != 72 or len(names) != 10 or totals is None:
            raise ValueError("Wrong benchmark dimensions or missing aggregate.")
        for k in names:
            if abs(sum(r[k] for r in rows.values()) / len(rows) - totals[k]) > Fraction(1, 10**14):
                raise ValueError(f"Published mean mismatch for {k}.")
    return rows


def load_source():
    data = SOURCE.read_bytes()
    if sha256(data).hexdigest() != HASH:
        raise ValueError("Source file changed. Check the original bytes and LF line endings.")
    return parse(data.decode("utf-8"), benchmark=True)


def pct(value):
    return format(Decimal(100 * value.numerator) / Decimal(value.denominator), '.6f')


def summarize(rows):
    n = len(rows)
    out = []
    for k in next(iter(rows.values())):
        values = [r[k] for r in rows.values()]
        total = sum(values)
        rec = dict(system=k, documents=n, mean_pct=pct(total/n), zero=values.count(0))
        rec.update({f"at_{t}": sum(v >= Fraction(t, 100) for v in values) for t in CUTS})
        out.append((total, rec))
    return [rec for _, rec in sorted(out, key=lambda x: -x[0])]


def sign(v):
    return (v > 0) - (v < 0)


def compare(rows, a, b, cutoff):
    """Compare using exact fractions. A and B keep their identities in each omission."""
    if a == b or a not in next(iter(rows.values())) or b not in next(iter(rows.values())):
        raise ValueError("Choose different score columns.")
    if cutoff not in CUTS:
        raise ValueError("Unsupported cutoff.")
    t = Fraction(cutoff, 100)
    changes = []
    both = left = right = 0
    for row in rows.values():
        u, v = row[a], row[b]
        x, y = u >= t, v >= t
        left += x and not y
        right += y and not x
        both += x and y
        changes.append((u - v, int(x) - int(y)))
    gap = sum(x for x, y in changes)
    lead = left - right
    same = tied = opposite = 0
    for d, e in changes:
        score = sign(gap - d) * sign(lead - e)
        opposite += score < 0
        same += score > 0
        tied += score == 0
    return dict(a=a, b=b, cutoff_pct=cutoff, both=both, a_only=left, b_only=right,
                neither=len(rows)-both-left-right, mean_direction=sign(gap),
                count_direction=sign(lead), relationship={1: 'same', -1: 'opposite', 0: 'tie'}[sign(gap)*sign(lead)],
                omit_one_same=same, omit_one_opposite=opposite, omit_one_tie=tied)


def pairs(rows):
    names = [s['system'] for s in summarize(rows)]
    for cutoff in CUTS:
        for a, b in combinations(names, 2):
            yield compare(rows, a, b, cutoff)


def report(out, detail):
    out = iter(out)
    first = next(out)
    w = csv.DictWriter(detail, fieldnames=first.keys(), lineterminator='\n')
    w.writeheader()
    w.writerow(first)
    w.writerows(out)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Local CSV without totals. Omit to use DocuBench.")
    parser.add_argument("--view", choices=["summary", "pairs"], default="summary")
    args = parser.parse_args()
    try:
        rows = load_source() if args.input is None else parse(args.input.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    report(pairs(rows) if args.view == "pairs" else summarize(rows), sys.stdout)


if __name__ == "__main__":
    main()
