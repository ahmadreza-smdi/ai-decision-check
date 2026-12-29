"""Rebuild the 44 review options from Ahmadreza Samadi's fictional ranking pairs.
Run python3 review.py or python3 review.py --check from this folder in a checkout.
The costs in review-lookup.csv are illustrations. No searches or timings are collected.
"""
import argparse
import csv
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "shortlist" / "results" / "paired_ids.csv"


def options(source):
    with source.open(encoding="utf-8-sig", newline="") as stream:
        raw = list(csv.DictReader(stream))
    keys = {(x["language"], int(x["source"])) for x in raw}
    if len(raw) != 1800 or keys != {(k, n) for k in ("ar", "fa") for n in range(100, 1000)}:
        raise ValueError("Expected 900 paired IDs per language with no duplicates")
    for language, script in [("ar", "arabic"), ("fa", "persian")]:
        group = [r for r in raw if r["language"] == language]
        if any(r["variant"] != script for r in group):
            raise ValueError("Unexpected query script")
        for stage, digits in (("before", "ascii"), ("after", script)):
            ranks = []
            for r in group:
                lo, hi = (int(r[stage + "_" + suffix]) for suffix in ("best", "worst"))
                if not 1 <= lo <= hi <= len(group) or (lo <= 10 and hi != lo):
                    raise ValueError("Check ranking range and ties inside first ten")
                ranks.append(hi)
            for limit in range(11):
                found = sum(1 for r in ranks if r <= limit)
                checks = sum(min(r, limit) for r in ranks)
                direct = len(group) - found
                seconds = 5 * checks + 60 * direct
                yield dict(language=language, query_digits=digits, limit=limit,
                           requests=len(group), found=found, checks=checks,
                           file_lookups=direct, example_seconds=seconds,
                           seconds_saved_vs_direct=60 * len(group) - seconds)


def build():
    rows = list(options(SOURCE))
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue().encode("utf-8")


def details():
    """Compare two fixed limits on the same ID. A positive value favours fewer checks."""
    list(options(SOURCE))  # Validate the paired data before computing the per-ID rows.
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        raw = list(csv.DictReader(stream))
    data = []
    for language, short in (("ar", 3), ("fa", 6)):
        for row in raw:
            if row["language"] != language:
                continue
            rank = int(row["before_worst"])

            def seconds(limit):
                return rank * 5 if rank <= limit else limit * 5 + 60

            data.append(dict(language=language, ascii_id=row["source"], rank=rank,
                             short_limit=short, short_seconds=seconds(short),
                             ten_seconds=seconds(10), seconds_saved_by_shorter=seconds(10)-seconds(short)))
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=data[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return text.getvalue().encode("utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Compare calculated and saved results")
    args = cli.parse_args()
    for name, result in [("review-lookup.csv", build()), ("by-request.csv", details())]:
        if args.check:
            if (ROOT / name).read_bytes() != result:
                raise SystemExit("Results differ for " + name)
            print("Verified", name)
        else:
            (ROOT / name).write_bytes(result)
