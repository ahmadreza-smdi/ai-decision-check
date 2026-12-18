"""Check whether the same input demands different decisions. Python 3.9+."""
import argparse
import json
import sys
from collections import Counter, defaultdict

LIMIT = 4 * 1024 * 1024
ROWS = 4096


def parse(data):
    if len(data) > LIMIT:
        raise ValueError("over 4 MiB")
    text = data.decode("utf-8-sig")
    records, seen = [], set()
    # Split on LF only. Unicode line separators inside strings are data.
    for i, line in enumerate(text.split("\n"), 1):
        if not line.strip(" \r\t"):
            continue
        try:
            row = json.loads(line)
        except (ValueError, RecursionError):
            raise ValueError(f"line {i} has invalid JSON") from None
        if not (isinstance(row, list) and len(row) in (3, 4)
                and all(isinstance(x, str) and x.strip(" \t\r\n") for x in row)):
            raise ValueError(f"line {i} needs three or four nonempty strings")
        try:
            for field in row:
                field.encode("utf-8")
        except UnicodeError:
            raise ValueError(f"line {i} has invalid Unicode") from None
        if len(row[0]) > 80 or len(row[1]) > 120:
            raise ValueError(f"line {i} has a long ID or label")
        if row[0] in seen:
            raise ValueError(f"line {i} repeats a case ID")
        if records and len(row) != len(records[0]):
            raise ValueError(f"line {i} has inconsistent input count")
        if len(records) >= ROWS:
            raise ValueError("over 4096 cases")
        seen.add(row[0])
        records.append(row)
    if not records:
        raise ValueError("no cases")
    return records


def partition(rows, columns):
    groups = defaultdict(Counter)
    for row in rows:
        groups[tuple(row[i] for i in columns)][row[1]] += 1
    return groups.values()


def different_pairs(groups):
    # Sum of products of counts for distinct labels in each group.
    return sum((sum(g.values()) ** 2 - sum(x*x for x in g.values())) // 2
               for g in groups)


def stats(rows, column, minimum):
    groups = partition(rows, (column,))
    ambiguous = [g for g in groups if len(g) > 1]
    ceiling = sum(max(g.values()) for g in groups)
    return dict(distinct_inputs=len(groups), conflict_groups=len(ambiguous),
                cases_in_conflict=sum(sum(g.values()) for g in ambiguous),
                max_matches=ceiling, min_misses=len(rows)-ceiling,
                conflicting_pairs=different_pairs(groups),
                shortfall=max(0, minimum-ceiling))


def check(rows, percent):
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("target must be a whole percent from 0 through 100")
    required = (len(rows)*percent + 99)//100
    result = dict(cases=len(rows), target_percent=percent, required=required,
                  original=stats(rows, 2, required))
    if len(rows[0]) == 4:
        result["revised"] = stats(rows, 3, required)
        kept = different_pairs(partition(rows, (2, 3)))
        result["pairs"] = dict(
            separated=result["original"]["conflicting_pairs"]-kept,
            still_together=kept,
            newly_joined=result["revised"]["conflicting_pairs"]-kept)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", nargs="?", default="-", help="JSON Lines file or - for stdin")
    cli.add_argument("--target", type=int, default=90, help="whole percent, default 90")
    cli.add_argument("--fail-below", action="store_true",
                     help="exit 1 when the last view cannot reach the target")
    args = cli.parse_args()
    try:
        if args.file == "-":
            data = sys.stdin.buffer.read(LIMIT+1)
        else:
            with open(args.file, "rb") as f:
                data = f.read(LIMIT+1)
        result = check(parse(data), args.target)
    except UnicodeError:
        cli.error("input must be UTF-8")
    except ValueError as error:
        cli.error(str(error))
    except OSError:
        cli.error("unable to read file")
    print(json.dumps(result, indent=2))
    return int(args.fail_below and result.get("revised", result["original"])["shortfall"] > 0)


if __name__ == "__main__":
    sys.exit(main())
