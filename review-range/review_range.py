"""Bound the number of AI agent runs with tool errors, using only aggregate counts.

Ahmadreza Samadi · https://a-samadi.com/tools/ai-tool-error-rate/
Run without options for the simulated retail example. Python 3.10+.
"""
import argparse
import csv
from pathlib import Path
import re
import sys

# Calls per run -> number of runs, across all six order changes.
# Rebuild from tool-errors/runs.csv with reproduce.py.
RETAIL = {1: 885, 2: 401, 3: 230, 4: 76, 5: 14, 6: 1}
FIELDS = ('calls', 'runs_with_calls', 'min_errors', 'max_errors', 'min_runs', 'max_runs')


def read_counts(path):
    counts = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ['calls_per_run', 'runs']:
            raise ValueError('Expected calls_per_run,runs')
        for row in reader:
            if len(row) != 2 or not all(re.fullmatch(r'[1-9][0-9]{0,8}', x) for x in row):
                raise ValueError(f'Line {reader.line_num} needs two positive integers of at most nine digits')
            k, n = map(int, row)
            if k in counts:
                raise ValueError(f'Duplicate calls_per_run at line {reader.line_num}')
            counts[k] = n
    if not counts:
        raise ValueError('No rows')
    return counts


def ceil_ratio(n, d):
    return -(-n // d)


def error_interval(calls, rate):
    """Integer error counts that round to this percentage, nearest tenth, half up."""
    if type(calls) is not int or calls < 1:
        raise ValueError('Need at least one call')
    if not isinstance(rate, str) or not re.fullmatch(r'(?:0|[1-9][0-9]?|100)\.[0-9]', rate):
        raise ValueError('Use a percentage with one decimal place, such as 10.2')
    t = int(rate.replace('.', ''))
    if t > 1000:
        raise ValueError('A percentage cannot exceed 100.0')
    low = max(0, ceil_ratio(calls * (2*t - 1), 2000))
    # The upper endpoint is excluded because ties round up.
    high = min(calls, ceil_ratio(calls * (2*t + 1), 2000) - 1)
    if low > high:
        raise ValueError('No whole error count gives that rate for this call total')
    return low, high


def bounds(counts, *, errors=None, rate=None):
    """Sharp limits with one reply per call and no restrictions on where flags occur."""
    if not isinstance(counts, dict) or not counts or any(
        type(x) is not int or x < 1 for pair in counts.items() for x in pair
    ):
        raise ValueError('Need positive whole calls per run and positive run counts')
    if (errors is None) == (rate is None):
        raise ValueError('Supply exactly one error count or rounded rate')
    calls = sum(k*n for k, n in counts.items())
    runs = sum(counts.values())
    if errors is not None:
        if type(errors) is not int or not 0 <= errors <= calls:
            raise ValueError('Error count must be between zero and total calls')
        low = high = errors
    else:
        low, high = error_interval(calls, rate)
    remaining = low
    minimum = 0
    for k in sorted(counts, reverse=True):
        if not remaining:
            break
        take = min(counts[k], ceil_ratio(remaining, k))
        remaining -= min(remaining, take*k)
        minimum += take
    return dict(zip(FIELDS, (calls, runs, low, high, minimum, min(runs, high)), strict=True))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, help='Two columns, calls_per_run,runs. Omit for sample counts.')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--errors', type=int, help='Exact number of flagged replies')
    group.add_argument('--rate', help='Percentage of calls flagged, rounded half up to one decimal')
    args = parser.parse_args(argv)
    if args.rate is None and args.errors is None:
        if args.csv is not None:
            parser.error('Supply --errors or --rate with your CSV')
        args.errors = 280
    try:
        counts = RETAIL if args.csv is None else read_counts(args.csv)
        result = bounds(counts, errors=args.errors, rate=args.rate)
    except (ValueError, OSError, csv.Error) as problem:
        parser.error(str(problem))
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerow(result)


if __name__ == '__main__':
    main()
