"""How far can a repeated AI pilot move above its peak review count?

Python 3.9+. Run python3 stress.py to verify the two result files or
python3 stress.py --csv counts.csv --capacity 180 to test your own four
columns of counts. The input format is described in METHOD.md.
"""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import io
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DIGEST = "5af32c7cb911c0e3a2e99152a252abc1bf63d4d4c3bbdfb73e1869b657d48bd5"
AGENTS = ("claude-3-7-sonnet-20250219", "gpt-4.1-2025-04-14",
          "gpt-4.1-mini-2025-04-14", "o4-mini-2025-04-16")
TRIALS = ("trial_1", "trial_2", "trial_3", "trial_4")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(matrix):
    require(1 <= len(matrix) <= 500, "Use 1 to 500 tasks")
    for case, values in matrix.items():
        require(isinstance(case, str) and re.fullmatch(r"T[0-9]{3}", case), "Use task IDs like T001")
        require(len(values) == 4 and all(type(x) is int and 0 <= x <= 1000000 for x in values),
                "Each task needs four integer counts from 0 to 1000000")


def totals(matrix):
    return tuple(map(sum, zip(*matrix.values())))


def panels():
    data = (HERE / "groups.csv").read_bytes()
    require(sha256(data).hexdigest() == DIGEST, "Check groups.csv against the published input")
    cases = defaultdict(dict)
    passed = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        agent, key = row["agent"], row["case"]
        counts = tuple(int(row["requests_" + str(t)]) for t in range(1, 5))
        require(agent in AGENTS and key not in cases[agent], "Check trial groups")
        cases[agent][key] = counts
        if row["passes"] == "4":
            passed[agent][key] = counts
    for group, records in (("all", cases), ("passing", passed)):
        for agent in AGENTS:
            if group == "all":
                require(set(records[agent]) == {f"T{i:03d}" for i in range(1, 115)}, "Missing task")
            validate(records[agent])
            yield agent, group, records[agent]


def swaps(matrix, target):
    # For one target trial, each task contributes at most its maximum minus
    # its current count. Different tasks can achieve these gains together.
    gains = []
    for case, values in matrix.items():
        high = max(values)
        gain = high - values[target]
        if gain:
            gains.append((gain, case, values.index(high)))
    return sorted(gains, key=lambda x: (-x[0], x[1], x[2]))


def frontier(matrix):
    """One attainable upper bound for each allowance, with a swap witness."""
    validate(matrix)
    before = totals(matrix)
    orders = [swaps(matrix, j) for j in range(4)]
    running = list(before)
    changed = sum(min(x) < max(x) for x in matrix.values())
    for k in range(changed + 1):
        if k:
            for j, order in enumerate(orders):
                if len(order) >= k:
                    running[j] += order[k - 1][0]
        target = running.index(max(running))
        moves = orders[target][:k]
        after = list(before)
        labels = []
        for gain, key, donor in moves:
            after[target] += gain
            after[donor] -= gain
            labels.append(f"{key}:{donor + 1}>{target + 1}")
        require(after[target] == max(after) == running[target] and sum(before) == sum(after),
                "Inconsistent witness")
        yield dict(allowed=k, used=len(moves), peak=running[target], target=target + 1,
                   **dict(zip(TRIALS, after)), swaps="|".join(labels))


def breach(curve, capacity):
    require(type(capacity) is int and capacity >= 0, "Enter a nonnegative integer capacity")
    return next((row for row in curve if row["peak"] > capacity), None)


def datasets():
    results, limits = [], []
    for agent, group, matrix in panels():
        curve = list(frontier(matrix))
        tag = dict(agent=agent, subset=group, tasks=len(matrix))
        results.extend({**tag, **row} for row in curve)
        ceiling = sum(max(v) for v in matrix.values())
        require(curve[-1]["peak"] == ceiling, "Check sum of task peaks")
        for cap in range(curve[0]["peak"], ceiling + 1):
            hit = breach(curve, cap)
            limits.append(dict(**tag, capacity=cap, possible=int(hit is not None),
                               min_tasks=hit["allowed"] if hit else "",
                               scenario_peak=hit["peak"] if hit else ""))
    return {"peaks.csv": results, "limits.csv": limits}


def encode(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def custom(path):
    require(path.is_file() and path.stat().st_size <= 200000, "Use a small local count table")
    rows = csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig")), strict=True)
    require(next(rows, None) == list(TRIALS), "Use trial_1,trial_2,trial_3,trial_4 as the header")
    counts = {}
    for i, row in enumerate(rows, 1):
        require(len(row) == 4 and all(re.fullmatch(r"(?:0|[1-9][0-9]{0,6})", n) for n in row),
                f"Check the four counts on row {i}")
        counts[f"T{i:03d}"] = tuple(map(int, row))
    validate(counts)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--capacity", type=int)
    args = parser.parse_args()
    if args.csv is None and args.capacity is None:
        for name, rows in datasets().items():
            require(encode(rows) == (HERE / name).read_bytes(), "Check " + name)
            print(name, len(rows), "rows verified")
        return
    if args.csv is None or args.capacity is None:
        parser.error("Use --csv and --capacity together")
    try:
        cases = custom(args.csv)
        curve = list(frontier(cases))
        row = breach(curve, args.capacity)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print("Original totals", *totals(cases))
    if row is None:
        print("No permitted rearrangement exceeds this capacity.")
    elif not row["allowed"]:
        print("An original trial already exceeds this capacity.")
    else:
        print("Fewest tasks to change", row["allowed"])
        print("One hypothetical example", row["swaps"])
        print("Rearranged totals", *(row[t] for t in TRIALS))
    print("Counts only. This is a stress test, not a probability or staffing forecast.")


if __name__ == "__main__":
    main()
