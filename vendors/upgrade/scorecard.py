"""A local, binary decision check for a two-system review policy. Python 3.10+."""
import argparse
import csv
from itertools import combinations
import io
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
HEAD = "id,key,first,current,upgrade"


def parse(text):
    """Read a plain comma-delimited table. No quoting, blank rows or partial scores."""
    if len(text) > 500000:
        raise ValueError("File too large.")
    lines = text.removeprefix("\ufeff").replace("\r\n", "\n").removesuffix("\n").split("\n")
    if lines[0] != HEAD or not 1 <= len(lines) - 1 <= 5000:
        raise ValueError(f"Use {HEAD} and 1 to 5,000 complete rows.")
    records = {}
    seen = set()
    for pos, line in enumerate(lines[1:], 2):
        fields = line.split(",")
        ident = fields[0]
        if (len(fields) != 5 or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", ident)
                or ident.lower() in seen or any(v not in ("Y", "N") for v in fields[1:])):
            raise ValueError(f"Check row {pos}. Use a unique letter-led ID and four Y/N decisions.")
        seen.add(ident.lower())
        records[ident] = tuple(fields[1:])
    return records


def measure(table, column):
    review, approved, rejected, correct = [], [], [], []
    for ident, values in table.items():
        key, first = values[:2]
        second = values[column]
        if second == key:
            correct.append(ident)
        if first != second:
            review.append(ident)
        elif first != key:
            (approved if first == "Y" else rejected).append(ident)
    return dict(correct=len(correct), review=review, unsupported_approval=approved,
                wrong_rejection=rejected, wrong_agreements=len(approved) + len(rejected))


def compare(text):
    data = parse(text)
    before, after = measure(data, 2), measure(data, 3)
    went, going = (set(t["review"]) for t in (before, after))
    exiting, entering = went - going, going - went
    return dict(cases=len(data), first_correct=sum(v[0] == v[1] for v in data.values()),
                current=before, upgrade=after,
                fixed=[i for i, (k, _, b, c) in data.items() if b != k == c],
                regressed=[i for i, (k, _, b, c) in data.items() if b == k != c],
                left_review=[i for i in data if i in exiting],
                entered_review=[i for i in data if i in entering])


def source():
    def read(name):
        with (HERE / name).open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream, strict=True))
        result = {r["id"]: r["decision"] for r in rows}
        if len(result) != 12 or len(rows) != 12:
            raise ValueError("Expected 12 unique files.")
        return result
    key, a, b = [read(f) for f in ("answer-key.csv", "trial-first.csv", "trial-loading.csv")]
    if not key.keys() == a.keys() == b.keys():
        raise ValueError("The files must match by ID.")
    return {i: (k, a[i], b[i]) for i, k in key.items()}


def build(base, wrong):
    rows = [HEAD]
    for ident, (key, first, old) in base.items():
        new = ("N" if key == "Y" else "Y") if ident in wrong else key
        rows.append(",".join((ident, key, first, old, new)))
    return "\n".join(rows) + "\n"


def matrix():
    base = source()
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["wrong_1", "wrong_2", "fixed", "regressed", "review", "wrong_agreements",
                     "unsupported_approvals", "wrong_rejections", "review_ids", "wrong_agreement_ids",
                     "matched_example"])
    for pair in combinations(sorted(base), 2):
        rec = compare(build(base, pair))
        trial = rec["upgrade"]
        bad_y, bad_n = trial["unsupported_approval"], trial["wrong_rejection"]
        match = (len(rec["fixed"]) == 2 and len(rec["regressed"]) == 1
                 and bool(set(pair) & {"C28", "R94"}) and bool(set(pair) & {"D75", "N27"}))
        writer.writerow([*pair, len(rec["fixed"]), len(rec["regressed"]), len(trial["review"]),
                         trial["wrong_agreements"], len(bad_y), len(bad_n), " ".join(trial["review"]),
                         " ".join(bad_y + bad_n), int(match)])
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("file", type=Path, nargs="?")
    args.add_argument("--matrix", action="store_true", help="Recreate all 66 fictional replacements.")
    options = parser.parse_args()
    try:
        if options.matrix:
            sys.stdout.write(matrix())
        else:
            with options.file.open(encoding="utf-8", newline="") as stream:
                text = stream.read(500001)
            print(json.dumps(compare(text), indent=2))
    except (OSError, ValueError, csv.Error) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
