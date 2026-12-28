"""Reproduce the two snapshots using only the two supplied CSV files."""
from collections import Counter
import csv
from math import comb
from pathlib import Path
import re

from recount import trials

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def index(rows):
    by_id = {}
    for row in rows:
        key = row["id"]
        if not key or key in by_id:
            raise ValueError("Missing or repeated ID")
        if not re.fullmatch("[0-9a-f]{64}", row["sha256"]):
            raise ValueError("Invalid file fingerprint")
        by_id[key] = row
    if len({r["page"] for r in rows}) != len(rows):
        raise ValueError("Repeated page")
    return by_id


def revise(rows, replacements):
    original = index(rows)
    update = index(replacements)
    for key, row in update.items():
        if key not in original:
            raise ValueError("Unknown ID")
        if any(original[key][k] != row[k] for k in ("page", "family", "lang")):
            raise ValueError("Page identity changed")
        if original[key]["sha256"] == row["sha256"]:
            raise ValueError("Replacement is identical")
    return [update.get(key, row) for key, row in original.items()]


def measure(rows):
    # The independent count groups identical copies before considering any swap.
    copies = Counter(row["sha256"] for row in rows)
    pairs = comb(len(rows), 2)
    same = sum(comb(n, 2) for n in copies.values())
    observed = Counter(equal for _, equal in trials(rows))
    if observed[True] != same or observed[False] != pairs - same:
        raise ValueError("The pairwise comparison disagrees with the group count")
    return len(copies), pairs, same, pairs - same


def main():
    if not __debug__:
        raise SystemExit("Run Python without -O so the trial checks are active.")
    before = read("Page-images.csv")
    delta = read("Nine-charts.csv")
    if len(before) != 360 or len(delta) != 9:
        raise SystemExit("Unexpected number of pages or replacements.")
    after = revise(before, delta)
    a, b = measure(before), measure(after)
    print("snapshot,distinct_files,pairs,identical_bytes,different_bytes")
    print("before", *a, sep=",")
    print("after", *b, sep=",")
    print("Additional exchanges with different files:", b[-1] - a[-1])


if __name__ == "__main__":
    main()
