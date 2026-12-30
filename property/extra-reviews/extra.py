"""Allocate extra reviews without changing an existing list. Python 3.10+."""
import csv
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from math import comb
from pathlib import Path

DATA_SHA256 = "a4a928957b858391b29192c9931d5215099a3d9edaf857ff05f09ce78bbc39ec"
RULES = {"distance": "distance_mm", "spread": "price_range_x100"}


def additions(locked, first, other, slots):
    """Two alternatives for the same remaining places. Supply ranked IDs best first."""
    locked, first, other = tuple(locked), tuple(first), tuple(other)
    if any(len(s) != len(set(s)) for s in (locked, first, other)):
        raise ValueError("A file occurs twice in one list")
    if set(first) != set(other) or not set(locked) <= set(first):
        raise ValueError("Supply the same pool, including all previously chosen files")
    if type(slots) is not int or not 0 <= slots <= len(first) - len(locked):
        raise ValueError("Check available files and the number of new places")
    seen = set(locked)
    return tuple([key for key in ranking if key not in seen][:slots]
                 for ranking in (first, other))


def read_data(raw):
    if sha256(raw).hexdigest() != DATA_SHA256:
        raise ValueError("Expected the published review-capacity.csv")
    cases = list(csv.DictReader(StringIO(raw.decode("utf-8"))))
    if len(cases) != 157 or len({int(x["id"]) for x in cases}) != 157:
        raise ValueError("Expected 157 distinct sales")
    return cases


def choose(cases, start="distance", reverse_ties=False):
    """Build the lists using only period, ID and the two earlier-sales scores."""
    if start not in RULES:
        raise ValueError("Unknown ranking")
    plans = []
    for period in sorted({s["period"] for s in cases}):
        rows = [s for s in cases if s["period"] == period]
        ids = [int(s["id"]) for s in rows]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate ID")
        ranks = {}
        for rule, col in RULES.items():
            ordered = sorted(rows, key=lambda x: (-int(x[col]), (-1 if reverse_ties else 1) * int(x["id"])))
            ranks[rule] = [int(x["id"]) for x in ordered]
        other = "spread" if start == "distance" else "distance"
        n = len(rows)
        old, new = n // 5, 3 * n // 10
        locked = ranks[start][:old]
        keep, switch = additions(locked, ranks[start], ranks[other], new - old)
        plans.append(dict(period=period, pool=sorted(ids), locked=locked, keep=keep, switch=switch))
    if len(set().union(*(set(p["pool"]) for p in plans))) != len(cases):
        raise ValueError("IDs must be unique across periods")
    return plans


def labels(cases, threshold=20):
    if type(threshold) is not int or threshold < 1:
        raise ValueError("Use a positive whole percent")
    outcome = {}
    for s in cases:
        key = int(s["id"])
        actual, estimate = int(s["unit_price_x100"]), int(s["estimate_x100"])
        if actual <= 0 or key in outcome:
            raise ValueError("Check unit prices and sale IDs")
        outcome[key] = int(100 * abs(estimate - actual) >= threshold * actual)
    return outcome


def score(plan, outcomes):
    rows = []
    for p in plan:
        if not set(p["pool"]) <= outcomes.keys() or any(
                type(outcomes[k]) is not int or outcomes[k] not in (0, 1) for k in p["pool"]):
            raise ValueError("This retrospective comparison needs complete binary labels")
        a, b = set(p["keep"]), set(p["switch"])
        count = lambda keys: sum(outcomes[key] for key in keys)
        row = dict(period=p["period"], files=len(p["pool"]), initial=len(p["locked"]),
                   extra=len(a), errors=count(p["pool"]), initial_errors=count(p["locked"]),
                   keep_errors=count(a), switch_errors=count(b), shared=len(a & b),
                   shared_errors=count(a & b), keep_only_errors=count(a - b),
                   switch_only_errors=count(b - a), change=count(b) - count(a))
        rows.append(row)
    if not rows:
        raise ValueError("Empty plan")
    rows.append(dict(period="all", **{k: sum(r[k] for r in rows) for k in rows[0] if k != "period"}))
    return rows


def reference(summary):
    """Exact counts for equal-probability draws within each period."""
    weights = Counter({0: 1})
    total = 1
    for r in summary:
        if r["period"] == "all":
            continue
        n = r["files"] - r["initial"]
        e = r["errors"] - r["initial_errors"]
        k = r["extra"]
        if not (0 <= k <= n and 0 <= e <= n):
            raise ValueError("Invalid remaining pool")
        following = Counter()
        for hits in range(max(0, k - (n - e)), min(e, k) + 1):
            ways = comb(e, hits) * comb(n - e, k - hits)
            for prior, count in weights.items():
                following[prior + hits] += ways * count
        weights = following
        total *= comb(n, k)
    if sum(weights.values()) != total:
        raise ArithmeticError("Lost a possible draw")
    return {hits: Fraction(count, total) for hits, count in sorted(weights.items())}


def tables(cases):
    summaries, selections, draws = [], [], []
    for start in RULES:
        for reverse in (False, True):
            plan = choose(cases, start, reverse)
            order = dict(first_rule=start, tie_id="high" if reverse else "low")
            for p in plan:
                for group in ("locked", "keep", "switch"):
                    for i, key in enumerate(p[group], 1):
                        selections.append(dict(**order, period=p["period"], group=group, position=i, id=key))
            for threshold in (10, 20, 30):
                rows = score(plan, labels(cases, threshold))
                tag = dict(**order, threshold_pct=threshold)
                summaries.extend(dict(**tag, **r) for r in rows)
                for hits, probability in reference(rows).items():
                    draws.append(dict(**tag, extra_errors=hits, numerator=probability.numerator,
                                      denominator=probability.denominator))
    return {"results.csv": summaries, "files.csv": selections, "random.csv": draws}


def encode(rows):
    text = StringIO()
    writer = csv.DictWriter(text, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue().encode("utf-8")


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    data = read_data((folder / "review-capacity.csv").read_bytes())
    for name, records in tables(data).items():
        if (folder / name).read_bytes() != encode(records):
            raise SystemExit(f"Review {name} before using these figures")
        print(f"Verified {name}: {len(records)} rows")
