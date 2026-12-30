"""Minimum fixed human review capacity for six types of retail tool calls.

Use Python 3.10+ and local inputs only. No packages, internet or API keys.
"""
import argparse
import csv
from itertools import chain
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ACTIONS = ("cancel", "exchange", "return", "address", "items", "payment")


def read(path):
    batches = {}
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        table = csv.reader(stream, strict=True)
        if next(table, None) != ["batch", *ACTIONS]:
            raise ValueError("Check header and column order against batches.csv")
        for i, row in enumerate(table, 2):
            if (len(row) != 7 or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9._-]{0,59}", row[0])
                    or row[0] in batches):
                raise ValueError(f"Expected a unique batch code and six counts in record {i}")
            if not all(re.fullmatch(r"0|[1-9][0-9]{0,5}", s) for s in row[1:]):
                raise ValueError(f"Expected six whole numbers from 0 to 999999 in record {i}")
            batches[row[0]] = tuple(map(int, row[1:]))
    validate(batches)
    return batches


def validate(batches):
    if not 1 <= len(batches) <= 500:
        raise ValueError("Supply 1 to 500 batches")
    for row in batches.values():
        if len(row) != 6 or any(type(v) is not int or v < 0 or v > 999999 for v in row):
            raise ValueError("Each batch must have six whole numbers from 0 to 999999")


def partitions(next_action=0, groups=()):
    """Insert each of the first five actions once. Payment always stays separate."""
    if next_action == 5:
        yield groups + ((5,),)
        return
    for i, team in enumerate(groups):
        yield from partitions(next_action + 1,
                              groups[:i] + (team + (next_action,),) + groups[i + 1:])
    yield from partitions(next_action + 1, groups + ((next_action,),))


def loads(row, groups):
    return tuple(sum(row[k] for k in team) for team in groups)


def profile(batches, groups):
    if (not groups or groups[-1] != (5,) or not all(groups)
            or sorted(chain.from_iterable(groups)) != list(range(6))):
        raise ValueError("Assign each action once. Give payment its own last queue.")
    validate(batches)
    matrix = [loads(row, groups) for row in batches.values()]
    caps = tuple(map(max, zip(*matrix)))
    return sum(caps), caps


def names(groups):
    return "|".join("+".join(ACTIONS[i] for i in team) for team in groups)


def winners(batches, width):
    if type(width) is not int or not 1 <= width <= 5:
        raise ValueError("Choose a whole number from 1 to 5")
    validate(batches)
    all_scores = [(*profile(batches, g), g) for g in partitions() if max(map(len, g)) <= width]
    best = min(x[0] for x in all_scores)
    return sorted((s for s in all_scores if s[0] == best), key=lambda s: names(s[2]))


def omissions(batches, width=2):
    """Fit on all other rows. Check every tied plan against the omitted row."""
    if len(batches) < 2:
        raise ValueError("Omission needs two or more batches")
    for batch, row in batches.items():
        others = {k: v for k, v in batches.items() if k != batch}
        fits = winners(others, width)
        for total, caps, teams in fits:
            demand = loads(row, teams)
            missing = sum(max(0, v - c) for v, c in zip(demand, caps))
            yield (batch, len(fits), names(teams), total, join(caps),
                   sum(row), join(demand), missing)


def join(values):
    return "|".join(map(str, values))


def tables(batches):
    plans = []
    for teams in partitions():
        total, caps = profile(batches, teams)
        plans.append((names(teams), max(map(len, teams)), join(caps), total))
    return {"plans.csv": [("queues", "width", "slots", "total"), *sorted(plans)],
            "omissions.csv": [("held_out", "ties", "queues", "slots_total", "slots",
                               "held_out_total", "held_out_loads", "unserved"), *omissions(batches)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, default=HERE / "batches.csv")
    parser.add_argument("--width", type=int, choices=range(1, 6), default=2)
    parser.add_argument("--verify", action="store_true", help="Compare both archived CSV outputs")
    args = parser.parse_args()
    try:
        counts = read(args.input)
        print("Largest batch:", max(map(sum, counts.values())))
        for total, caps, groups in winners(counts, args.width):
            print(total, names(groups), join(caps))
        if args.verify:
            for name, grid in tables(counts).items():
                with (HERE / name).open(encoding="utf-8", newline="") as stream:
                    if list(csv.reader(stream, strict=True)) != [list(map(str, r)) for r in grid]:
                        raise ValueError("Mismatch in " + name)
            print("Verified 52 partitions and every two-type omission.")
    except (ValueError, csv.Error, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
