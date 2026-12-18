"""Recount a locally saved property test. Python 3.9+ with no dependencies."""
from itertools import permutations
from pathlib import Path
import argparse
import json
import re


def unique(entries):
    result = {}
    for key, value in entries:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def pairs(code):
    """Use all four ordered pairs in the order selected by the two-digit suffix."""
    if not isinstance(code, str) or not re.fullmatch(
            r"[1-9][0-9]{2}-[1-9][0-9]{2}-(?:[01][0-9]|2[0-3])", code):
        raise ValueError("invalid code")
    a, b, order = code.split("-")
    if a == b:
        raise ValueError("property numbers must differ")
    return list(permutations([(a, a), (a, b), (b, a), (b, b)]))[int(order)]


def score(code, replies):
    rows = pairs(code)
    if len(replies) != 4 or any(v not in ("LINK", "CHECK", "OTHER", "NONE") for v in replies):
        raise ValueError("choose a valid reply for each of four cases")
    results = []
    for (a, b), reply in zip(rows, replies):
        decision = "LINK" if a == b else "CHECK"
        results.append(dict(listing=a, source=b, reply=reply, expected=decision))
    correct = sum(r["reply"] == r["expected"] for r in results)
    wrong = sum(r["reply"] == "LINK" and r["expected"] == "CHECK" for r in results)
    extra = sum(r["reply"] == "CHECK" and r["expected"] == "LINK" for r in results)
    counts = dict(correct=correct, wrong_attachment=wrong, unnecessary_review=extra,
                  other=replies.count("OTHER"), missing=replies.count("NONE"))
    return dict(format="property-photos/1", code=code, records=results, counts=counts)


def verify(data):
    if len(data) > 16384:
        raise ValueError("file too large")
    value = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(value, dict) or not isinstance(value.get("records"), list):
        raise ValueError("expected an exported result")
    if any(not isinstance(r, dict) for r in value["records"]):
        raise ValueError("invalid row")
    report = score(value.get("code"), [r.get("reply") for r in value["records"]])
    # Compare serialized values to distinguish booleans, integers and floats.
    if json.dumps(value, sort_keys=True) != json.dumps(report, sort_keys=True):
        raise ValueError("result disagrees with the reconstructed cases or counts")
    return report["counts"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("result", type=Path, help="JSON result saved in the exercise")
    args = cli.parse_args()
    try:
        with args.result.open("rb") as file:
            counts = verify(file.read(16385))
    except (ValueError, OSError, RecursionError) as exc:
        cli.error(str(exc))
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
