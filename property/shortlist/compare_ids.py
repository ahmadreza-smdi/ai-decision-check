"""Post-hoc check. Which properties return when the search list grows?"""
import argparse
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANTS = {"ar": "arabic", "fa": "persian"}
IDS = range(100, 1000)


def read(path, lang):
    by_script = {"ascii": {}, VARIANTS[lang]: {}}
    with path.open(encoding="utf-8", newline="") as fp:
        for row in csv.DictReader(fp):
            if (row["language"], row["subject"], row["catalogue"]) != (lang, "roof", "ascii"):
                continue
            if row["query"] not in by_script:
                continue
            group = by_script[row["query"]]
            key, lo, hi = (int(row[n]) for n in ("source", "best_rank", "worst_rank"))
            if key not in IDS or key in group or not 1 <= lo <= hi <= len(IDS):
                raise ValueError("Malformed or repeated record")
            group[key] = (lo, hi)
    if any(set(g) != set(IDS) for g in by_script.values()):
        raise ValueError("Incomplete comparison")
    return by_script["ascii"], by_script[VARIANTS[lang]]


def included(group, depth):
    if any(lo <= depth < hi for lo, hi in group.values()):
        raise ValueError("Tie at the cutoff. Keep this comparison separate.")
    return {k for k, (_, hi) in group.items() if hi <= depth}


def compare(before, after):
    baseline = included(before, 10)
    # First limit that guarantees at least the original count, allowing a jump.
    limit = sorted(hi for _, hi in after.values())[len(baseline) - 1]
    report = []
    for depth in (10, 100, limit):
        current = included(after, depth)
        report.append(dict(limit=depth, before=len(baseline), after=len(current),
                           retained=len(baseline & current), lost=len(baseline - current),
                           gained=len(current - baseline), neither=len(IDS) - len(current | baseline)))
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--csv", type=Path, help="new file for paired ranks")
    args = cli.parse_args()
    rows, results = [], {}
    for lang, variant in VARIANTS.items():
        a, b = read(HERE / "results/ranks.csv", lang)
        results[lang] = compare(a, b)
        for n in IDS:
            rows.append([lang, variant, n, *a[n], *b[n]])
    if args.csv:
        with args.csv.open("x", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp, lineterminator="\n")
            writer.writerow(["language", "variant", "source", "before_best", "before_worst",
                             "after_best", "after_worst"])
            writer.writerows(rows)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
