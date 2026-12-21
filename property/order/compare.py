"""Ahmadreza Samadi · Compare two property-photos/1 exports offline. Python 3.9+."""
import argparse
import csv
import itertools
import json
import re
import sys
from pathlib import Path

SOURCE = "https://github.com/ahmadreza-smdi/ai-decision-check/tree/c3fd8a7500bf087400b66fa1118642526ce7547d/property"
CREDIT = "Ahmadreza Samadi (2026). Can a supplier pass without reading the listing? Property photo exercise, version 1.0."
LABELS = ("LINK", "CHECK", "OTHER", "NONE")
FIELDS = ("correct", "wrong_attachment", "unnecessary_review", "other", "missing")
LIMIT = 16384


def build(code, replies):
    """Generate all pairs in the published order and count each outcome once."""
    if not isinstance(code, str) or not re.fullmatch(r'[1-9][0-9]{2}-[1-9][0-9]{2}-(?:[01][0-9]|2[0-3])', code):
        raise ValueError("Invalid scorecard code.")
    a, b, order = code.split("-")
    if a == b or len(replies) != 4 or any(x not in LABELS for x in replies):
        raise ValueError("Expected distinct numbers and four valid replies.")
    choices = list(itertools.product((a, b), repeat=2))
    pairs = next(itertools.islice(itertools.permutations(choices), int(order), None))
    counts = dict.fromkeys(FIELDS, 0)
    records = []
    for (listing, source), reply in zip(pairs, replies):
        target = "LINK" if listing == source else "CHECK"
        records.append(dict(listing=listing, source=source, reply=reply, expected=target))
        index = 0 if reply == target else LABELS.index(reply) + 1
        counts[FIELDS[index]] += 1
    return dict(format="property-photos/1", code=code, records=records, counts=counts)


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate JSON field.")
    return result


def read_export(blob):
    if not blob or len(blob) > LIMIT:
        raise ValueError("Use a scorecard export no larger than 16 KiB.")
    raw = blob.decode("utf-8-sig")
    # This interchange format uses plain ASCII tokens only. Accept whitespace
    # and field reordering but reject alternate encodings of keys and numbers.
    if "\\" in raw:
        raise ValueError("Use the unmodified scorecard export.")
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or not isinstance(data.get("records"), list):
        raise ValueError("Expected a scorecard export.")
    if not all(isinstance(row, dict) for row in data["records"]):
        raise ValueError("Invalid record.")
    clean = build(data.get("code"), [row.get("reply") for row in data["records"]])
    if json.dumps(clean, sort_keys=True) != json.dumps(data, sort_keys=True):
        raise ValueError("Source rows or totals do not match.")
    if re.sub(r"[ \t\r\n]", "", raw) != json.dumps(data, separators=(",", ":")):
        raise ValueError("Use the unmodified scorecard export.")
    return clean


def compare(first, second):
    """Match both keys. Codes and filenames stay out of the exported report."""
    def index(run):
        return {(r["listing"], r["source"]): (i, r)
                for i, r in enumerate(run["records"], 1)}
    left, right = index(first), index(second)
    if left.keys() != right.keys():
        raise ValueError("The two files use different property numbers.")
    alias = dict(zip(sorted({k[0] for k in left}), "AB"))
    rows = []
    for pair in sorted(left):
        i, x = left[pair]
        j, y = right[pair]
        expected = x["expected"]
        before, after = x["reply"], y["reply"]
        change = ("same" if before == after else "lost" if before == expected
                  else "fixed" if after == expected else "different_error")
        rows.append(dict(listing=alias[pair[0]], source=alias[pair[1]],
                         first_row=i, second_row=j, expected=expected,
                         before=before, after=after, change=change))
    return dict(method=CREDIT, source=SOURCE, first=first["counts"], second=second["counts"],
                same_counts=first["counts"] == second["counts"],
                same_sequence=[r["reply"] for r in first["records"]] ==
                              [r["reply"] for r in second["records"]],
                moved=sum(r["first_row"] != r["second_row"] for r in rows),
                changed=sum(r["change"] != "same" for r in rows),
                fixed=sum(r["change"] == "fixed" for r in rows),
                lost=sum(r["change"] == "lost" for r in rows), rows=rows)


def study():
    """Hold the four replies fixed. Include the original order as a reference."""
    replies = ["LINK", "LINK", "CHECK", "CHECK"]
    original = build("357-852-00", replies)
    for i in range(24):
        run = build(f"357-852-{i:02d}", replies)
        result = compare(original, run)
        yield dict(order=f"{i:02d}", original=int(i == 0), **run["counts"],
                   same_counts=int(result["same_counts"]), changed=result["changed"],
                   fixed=result["fixed"], lost=result["lost"],
                   cases=" ".join(r["listing"] + r["source"]
                                  for r in sorted(result["rows"], key=lambda r: r["second_row"])),
                   method=CREDIT, source=SOURCE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", action="store_true", help="Write the 24 fictional orders as CSV")
    parser.add_argument("files", nargs="*", type=Path, help="Two original property scorecard exports")
    args = parser.parse_args()
    if args.study and not args.files:
        rows = list(study())
        writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return
    if args.study or len(args.files) != 2:
        parser.error("Supply two exports or use --study by itself.")
    try:
        pair = []
        for path in args.files:
            with path.open("rb") as handle:
                pair.append(read_export(handle.read(LIMIT + 1)))
        print(json.dumps(compare(*pair), indent=2))
    except (OSError, ValueError, RecursionError):
        parser.error("Use two intact scorecard exports with the same two property numbers.")


if __name__ == "__main__":
    main()
