"""Ahmadreza Samadi's AI pilot evidence checker. Python 3.10+, standard library."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
import sys

MAX_CASES = 1000
MAX_BYTES = 65536
RECORD = re.compile(r'([A-Za-z0-9][A-Za-z0-9_-]{0,39})[ \t]+([a-z]+)')


def parse(text, name):
    """Two-column rows with exact, anonymous IDs. An omitted grade stays unknown."""
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise ValueError(f"{name} exceeds {MAX_BYTES} bytes")
    text = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n")
    labels = {"must", "standard"} if name == "plan" else {"pass", "fail"}
    rows, seen = {}, set()
    for pos, line in enumerate(text.split("\n") if text else (), 1):
        m = RECORD.fullmatch(line)
        if not m or m[2] not in labels or m[1].lower() in seen or pos > MAX_CASES:
            raise ValueError(f"Check {name}, line {pos} for its format, length or duplicate ID")
        rows[m[1]] = m[2]
        seen.add(m[1].lower())
    if not rows and name == "plan":
        raise ValueError("The buyer's plan is empty")
    return rows


def summary(plan, grades):
    if not grades.keys() <= plan.keys():
        raise ValueError("A grade ID does not match the plan")
    missing = [k for k in plan if k not in grades]
    return dict(passed=sum(v == "pass" for v in grades.values()), open=len(missing),
                must_open=sum(plan[k] == "must" for k in missing),
                blocked=any(plan[k] == "must" and v == "fail" for k, v in grades.items()))


def outcomes(a, b):
    """The interval conditional on meeting all mandatory checks has no gaps."""
    results = []
    for key, x, y in (("A", a, b), ("B", b, a)):
        if not x["blocked"] and (y["blocked"] or y["must_open"] or
                                 x["passed"] + x["open"] > y["passed"] + y["must_open"]):
            results.append(key)
    if not (a["blocked"] or b["blocked"]):
        low = max(x["passed"] + x["must_open"] for x in (a, b))
        high = min(x["passed"] + x["open"] for x in (a, b))
        if low <= high:
            results.append("tie")
    if all(x["blocked"] or x["must_open"] for x in (a, b)):
        results.append("neither")
    return results


def compare(plan_text, a_text, b_text):
    plan = parse(plan_text, "plan")
    grades = [parse(a_text, "A"), parse(b_text, "B")]
    totals = [summary(plan, g) for g in grades]
    possible = outcomes(*totals)
    requests = []
    for index, g in enumerate(grades):
        for kind in ("must", "standard"):
            ids = [k for k in plan if k not in g and plan[k] == kind]
            if not ids:
                continue
            request = {"supplier": "AB"[index], "type": kind, "ids": ids}
            # Within this supplier and type any single missing ID has the same effect.
            for value in ("pass", "fail"):
                trial = totals.copy()
                trial[index] = summary(plan, {**g, ids[0]: value})
                request[value] = outcomes(*trial)
            request["decisive"] = (len(possible) > 1 and
                                   len(request["pass"]) == len(request["fail"]) == 1)
            requests.append(request)
    return dict(planned=len(plan), A=totals[0], B=totals[1], possible=possible, requests=requests)


def read(path):
    with path.open("rb") as f:
        return f.read(MAX_BYTES + 1).decode("utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("plan", "a", "b"):
        parser.add_argument(name, type=Path)
    files = parser.parse_args()
    try:
        result = compare(*(read(p) for p in (files.plan, files.a, files.b)))
    except (OSError, ValueError) as error:
        print(f"Input error. {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
