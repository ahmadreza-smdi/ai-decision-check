"""Choose a second property scorecard order. Ahmadreza Samadi, 2026. Python 3.9+."""
import argparse
import csv
import itertools
import json
import re
import sys
from collections import Counter, defaultdict

CASES = ("AA", "AB", "BA", "BB")
ORDERS = tuple(itertools.permutations(CASES))


def answer(pair):
    return "LINK" if pair[0] == pair[1] else "CHECK"


def examples(first, second):
    """Return row indices starting at one. Neither view tells the rule the round."""
    if any(type(n) is not int or not 0 <= n < 24 for n in (first, second)):
        raise ValueError("Orders must be integers from 0 through 23.")
    if first == second:
        raise ValueError("Choose two different orders.")
    rows = []
    for run, n in enumerate((first, second), 1):
        for row, case in enumerate(ORDERS[n], 1):
            rows.append([f"run-{run}-row-{row}", answer(case),
                         f"{row}/{case[0]}", f"{row}/{case[1]}"])
    return rows


def maximum(rows, view):
    counts = defaultdict(Counter)
    for _, expected, listing, source in rows:
        key = {"position": listing[0], "listing": listing, "source": source}[view]
        counts[key][expected] += 1
    return sum(max(group.values()) for group in counts.values())


def compare_orders(first, second):
    rows = examples(first, second)
    a = maximum(rows, "listing")
    b = maximum(rows, "source")
    return dict(first=f"{first:02}", second=f"{second:02}",
                first_cases=" ".join(ORDERS[first]), second_cases=" ".join(ORDERS[second]),
                position=maximum(rows, "position"), position_listing=a,
                position_source=b, better_shortcut=max(a, b))


def options(first):
    return [compare_orders(first, i) for i in range(24) if i != first]


def best(first):
    rows = options(first)
    limit = min(r["better_shortcut"] for r in rows)
    return [r for r in rows if r["better_shortcut"] == limit]



def by_row(indices):
    """A rule may choose the field by position, before inspecting any value."""
    if len(indices) not in (2, 3) or len(set(indices)) != len(indices):
        raise ValueError("Use two or three distinct orders.")
    if any(type(i) is not int or not 0 <= i < 24 for i in indices):
        raise ValueError("Invalid order.")
    total = 0
    for cases in zip(*(ORDERS[i] for i in indices)):
        choices = []
        for field in range(2):
            counts = defaultdict(Counter)
            for pair in cases:
                counts[pair[field]][answer(pair)] += 1
            choices.append(sum(max(g.values()) for g in counts.values()))
        total += max(choices)
    return total


def triples():
    for a, b, c in itertools.combinations(range(24), 3):
        yield dict(order_a=f"{a:02}", order_b=f"{b:02}", order_c=f"{c:02}",
                   field_by_position=by_row((a, b, c)))

def run():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--code", help="First scorecard code, e.g. 357-852-00")
    group.add_argument("--pair", type=int, nargs=2, metavar=("FIRST", "SECOND"),
                       help="Write eight JSON Lines for the decision checker")
    group.add_argument("--table", action="store_true", help="Write the 552 pairs as CSV")
    group.add_argument("--triples", action="store_true", help="Write the 2,024 sets of three orders as CSV")
    args = cli.parse_args()
    if args.table or args.triples:
        rows = list(triples()) if args.triples else [r for i in range(24) for r in options(i)]
        out = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    elif args.pair:
        try:
            rows = examples(*args.pair)
        except ValueError as exc:
            cli.error(str(exc))
        for row in rows:
            print(json.dumps(row, separators=(",", ":")))
    else:
        code = args.code if args.code is not None else "357-852-00"
        if not re.fullmatch(r"[1-9][0-9]{2}-[1-9][0-9]{2}-(?:[01][0-9]|2[0-3])", code):
            cli.error("Use a scorecard code ending in 00 through 23.")
        a, b, n = code.split("-")
        if a == b:
            cli.error("Use two different fictional identifiers.")
        targets = best(int(n))
        for row in targets:
            print(f"{a}-{b}-{row['second']}   Position {row['position']}/8   "
                  f"Position + listing {row['position_listing']}/8   "
                  f"Position + photo source {row['position_source']}/8")

        two = [int(r["second"]) for r in targets]
        print(f"Use all three codes ({code} and both above). "
              f"Field chosen by position: {by_row([int(n)] + two)}/12 maximum.")


if __name__ == "__main__":
    run()
