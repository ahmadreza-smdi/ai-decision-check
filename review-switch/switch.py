"""Bounds on the difference in errors selected for review. Python 3.10+."""
from pathlib import Path
from hashlib import sha256
from itertools import product
from io import StringIO
import argparse
import csv

HERE = Path(__file__).resolve().parent
SOURCE = {
    "periods.csv": "65ac0a301164f75bc9eca7d7b59e167af59c5992a7de74f0a5090bce1e8915d4",
    "trace.csv": "f453851b54286a051669ffbb9d03afe9e3601a7367345069e255c1f042416888",
    "comparisons.csv": "b031a0c9ab4fa0a99f18f812d93f9b415ede9a7f27f9a406f77d84a57f5ffdf2",
}
GROUPS = ("both", "current", "proposed", "neither")
FIELDS = ("cases", "errors", "unknown")
MAXIMUM = 9_999_999


def compare(groups):
    """Supply four disjoint groups, each (cases, known errors, unknown labels)."""
    if len(groups) != 4:
        raise ValueError("Expected both, current only, proposed only, neither")
    for group in groups:
        if len(group) != 3 or any(type(v) is not int or not 0 <= v <= MAXIMUM for v in group):
            raise ValueError("Use three nonnegative integers per group, up to 9,999,999")
        n, errors, unknown = group
        if errors + unknown > n:
            raise ValueError("Errors and unknowns cannot exceed group size")
    total = sum(g[0] for g in groups)
    if total == 0:
        raise ValueError("Use at least one case")
    shared, a, b, outside = groups
    # The same case has the same outcome under either selection rule.
    # Shared and excluded outcomes cancel in B minus A.
    lo = b[1] - a[1] - a[2]
    hi = b[1] + b[2] - a[1]
    result = ("proposed" if lo > 0 else "current" if hi < 0 else
              "tie" if lo == hi else "current_or_tie" if hi == 0 else
              "proposed_or_tie" if lo == 0 else "either")
    return dict(total=total, slots_a=shared[0]+a[0], slots_b=shared[0]+b[0],
                min_a=shared[1]+a[1], max_a=shared[1]+a[1]+shared[2]+a[2],
                min_b=shared[1]+b[1], max_b=shared[1]+b[1]+shared[2]+b[2],
                delta_low=lo, delta_high=hi, result=result,
                unresolved_difference=a[2]+b[2], unresolved_total=sum(g[2] for g in groups),
                missed_b_min=a[1]+outside[1], missed_b_max=a[1]+outside[1]+a[2]+outside[2])


def load(name):
    data = (HERE / name).read_bytes()
    if sha256(data).hexdigest() != SOURCE[name]:
        raise ValueError("Input file changed: " + name)
    return list(csv.DictReader(StringIO(data.decode("utf-8"))))


def property_cases():
    trace, periods = load("trace.csv"), load("periods.csv")
    rules = ("distance", "spread")
    by_rule = {k: {int(x["id"]): x for x in trace if x["rule"] == k} for k in rules}
    first, second = (by_rule[k] for k in rules)
    if len(first) != 157 or first.keys() != second.keys():
        raise ValueError("Join the same cases by ID")
    for cap, cut in product((10, 20, 30), repeat=2):
        budgets = {x["period"]: int(x["reviews"]) for x in periods
                   if (int(x["capacity_pct"]), int(x["error_pct"]), x["rule"]) == (cap, cut, "distance")}
        groups = [[0, 0] for _ in GROUPS]
        for i, a in first.items():
            b = second[i]
            if any(a[k] != b[k] for k in ("estimate", "actual", "period")):
                raise ValueError("Different outcome or period")
            slots = budgets[a["period"]]
            index = 2 * (int(a["rank"]) > slots) + (int(b["rank"]) > slots)
            actual = int(a["actual"])
            large = 100 * abs(int(a["estimate"]) - actual) >= cut * actual
            groups[index][0] += 1
            groups[index][1] += int(large)
        yield f"property-{cap}-{cut}", groups


def support_cases():
    for row in load("comparisons.csv"):
        n, slots, both = (int(row[k]) for k in ("cases", "checks", "same_queue_ids"))
        sizes = (both, slots-both, slots-both, n-2*slots+both)
        errors = [int(row[k]) for k in ("caught_by_both", "only_disagreement_caught",
                                        "only_gap_caught", "caught_by_neither")]
        if sum(errors) != int(row["primary_misses"]):
            raise ValueError("Mismatch total changed")
        name = "support-{sample}-{primary}-{partner}".format(**row)
        yield name, list(zip(sizes, errors))


def make_rows():
    for name, actual in [*property_cases(), *support_cases()]:
        for view, known in (("current", 2), ("union", 3), ("complete", 4)):
            groups = [(n, err, 0) if i < known else (n, 0, n)
                      for i, (n, err) in enumerate(actual)]
            fields = {f"{g}_{field}": value for g, row in zip(GROUPS, groups)
                      for field, value in zip(FIELDS, row)}
            yield dict(example=name, view=view, **fields, **compare(groups))


def encode():
    out = StringIO()
    rows = list(make_rows())
    w = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write a new CSV. Default: verify examples.csv.")
    args = parser.parse_args()
    data = encode()
    if args.out:
        with args.out.open("xb") as fp:
            fp.write(data)
    elif data != (HERE / "examples.csv").read_bytes():
        raise SystemExit("Difference in examples.csv")
    print("examples.csv", len(data.splitlines()) - 1)
