"""Reproduce the property review comparison offline with Python 3.10+."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
DIGESTS = {'cases.csv': '11b90c64746301819dcb1add2827c402ba8b50bb76f23f161da24f88bf3e96a8', 'evidence.csv': 'a4ba1caf85279600812d589b9db8ab1d79bb8e92ca78e7da965e01c4a77ae56e'}
RULES = ("spread", "distance", "repeats", "disagreement")
RATES = (10, 20, 30)


def load(name):
    data = (ROOT / name).read_bytes()
    if sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f"{name} differs from the original study")
    return list(csv.DictReader(StringIO(data.decode("utf-8"))))


def cents(raw):
    """Integer hundredths of the original unit, not currency cents."""
    val = Decimal(raw) * 100
    if not val.is_finite() or val < 0 or val != int(val):
        raise ValueError("Check unit price precision")
    return int(val)


def signals(case, earlier):
    """No observed sale price or target error is used here."""
    selected = [r for r in earlier if r["first_five"] == "1"]
    if len(selected) != 5 or any(Decimal(r['period']) >= Decimal(case['period']) for r in earlier):
        raise ValueError("Require five eligible sales, all evidence from earlier groups")
    if len({r["earlier_id"] for r in selected}) != 5:
        raise ValueError("Repeated transaction ID")
    values = [cents(r["unit_price"]) for r in selected]
    by_pair = [cents(r["unit_price"]) for r in earlier if r["first_at_pair"] == "1"]
    if len(by_pair) != 5:
        raise ValueError("Expected five coordinate pairs")
    if median(values) != cents(case["sales"]) or median(by_pair) != cents(case["locations"]):
        raise ValueError("Estimate differs from evidence")
    pairs = len({r["pair_rank"] for r in selected})
    if pairs != int(case["pairs_in_first_five"]):
        raise ValueError("Pair count differs")
    return dict(id=int(case["id"]), period=case["period"], estimate=median(values),
                spread=max(values)-min(values), distance=max(int(r["distance_mm"]) for r in selected),
                repeats=5-pairs, disagreement=abs(median(values)-median(by_pair)))


def queue(records, rule, capacity):
    if rule not in RULES or type(capacity) is not int or not 0 <= capacity <= 100:
        raise ValueError("Check rule or capacity")
    ordered = sorted(records, key=lambda x: (-x[rule], x["id"]))
    count = len(ordered) * capacity // 100
    return ordered, count


def grade(ordered, count, actuals, rule, cutoff):
    """Grade the fixed order and bound uncertainty at the last available place."""
    if not 0 <= count <= len(ordered) or type(cutoff) is not int or not 0 < cutoff <= 100:
        raise ValueError("Check count and cutoff")
    if len({v["id"] for v in ordered}) != len(ordered):
        raise ValueError("Duplicate case")
    flags = []
    for row in ordered:
        actual = actuals[row["id"]]
        if actual <= 0:
            raise ValueError("Nonpositive target")
        delta = row["estimate"] - actual
        flags.append(0 if 100*abs(delta) < cutoff*actual else (1 if delta > 0 else -1))
    total = sum(map(abs, flags))
    selected = sum(map(abs, flags[:count]))
    if count:
        edge = ordered[count-1][rule]
        above = sum(r[rule] > edge for r in ordered)
        tied = sum(r[rule] == edge for r in ordered)
        places = count - above
        fixed = sum(map(abs, flags[:above]))
        pool = sum(map(abs, flags[above:above+tied]))
        low = fixed + max(0, places - (tied - pool))
        high = fixed + min(pool, places)
    else:
        low = high = 0
    return dict(cases=len(ordered), reviews=count, large=total,
                above_sale=flags[:count].count(1), below_sale=flags[:count].count(-1),
                flagged=selected, missed=total-selected, low=low, high=high,
                random=Fraction(count*total, len(ordered)) if ordered else Fraction(0))


def calculate():
    cases = load("cases.csv")
    evidence = defaultdict(list)
    for row in load("evidence.csv"):
        evidence[row["test_id"]].append(row)
    by_date = defaultdict(list)
    if len(cases) != len(evidence) or len({c['id'] for c in cases}) != len(cases):
        raise ValueError("Check case IDs")
    for case in cases:
        by_date[case["period"]].append(signals(case, evidence[case["id"]]))
    orders = {(date, rule, cap): queue(records, rule, cap)
              for date, records in by_date.items() for rule in RULES for cap in RATES}
    actuals = {int(case["id"]): cents(case["actual"]) for case in cases}
    rollup, periods, trace = [], [], []
    for cap in RATES:
        for threshold in RATES:
            for rule in RULES:
                config = dict(capacity_pct=cap, error_pct=threshold, rule=rule)
                parts = []
                for date in sorted(by_date, key=Decimal):
                    ordered, count = orders[date, rule, cap]
                    result = grade(ordered, count, actuals, rule, threshold)
                    parts.append(result)
                    periods.append(dict(**config, period=date, **result))
                    if cap == threshold == 20:
                        for rank, record in enumerate(ordered, 1):
                            actual = actuals[record['id']]
                            large = 100 * abs(record["estimate"] - actual) >= threshold * actual
                            trace.append(dict(rule=rule, **record, rank=rank, selected=int(rank <= count),
                                              actual=actual, large=int(large)))
                rollup.append(dict(**config, **{k: sum(r[k] for r in parts) for k in parts[0]}))
    return {"results.csv": rollup, "periods.csv": periods, "trace.csv": trace}


def encode(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write tables to a new directory")
    args = parser.parse_args()
    tables = calculate()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    for filename, records in tables.items():
        data = encode(records)
        if args.out:
            (args.out / filename).write_bytes(data)
        elif (ROOT / filename).read_bytes() != data:
            raise SystemExit("Result differs for " + filename)
        print(filename, len(records))
