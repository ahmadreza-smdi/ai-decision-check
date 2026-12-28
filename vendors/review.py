"""Compare decisions across two runs of the twelve fictional files. Python 3.10+."""
import argparse
import csv
import json
from itertools import product
from pathlib import Path
from check import IDS, KEY, CASES_WITH_KEYS, grade

# Each trial has one false approval in loading, one in construction
# and one false rejection in property. These are choices made for the example.
DEMOS = {
    'first': ('C28', 'K37', 'D75'),
    'loading': ('C28', 'G53', 'N27'),
    'listing': ('R94', 'G53', 'D75'),
}


def answers(mistakes):
    mistakes = set(mistakes)
    if not mistakes <= set(KEY):
        raise ValueError('Unknown file.')
    return {i: ('N' if k == 'Y' else 'Y') if i in mistakes else k
            for i, k in KEY.items()}


def load(path):
    if Path(path).stat().st_size > 8192:
        raise ValueError('Expected a small CSV with only id and decision.')
    with open(path, newline='', encoding='utf-8-sig') as source:
        entries = list(csv.reader(source, strict=True))
    if len(entries) != 13 or entries[0] != ['id', 'decision']:
        raise ValueError('Expected id,decision and twelve entries.')
    values = {}
    for row in entries[1:]:
        if len(row) != 2 or row[0] in values:
            raise ValueError('Check the file IDs and the number of columns.')
        values[row[0]] = row[1]
    grade(values)
    return values


def compare(left, right):
    """Review disagreements and unclear answers. Classify agreements against the key."""
    scores = [grade(r)['counts'] for r in (left, right)]
    groups = {name: [] for name in ('review', 'correct', 'false_approval', 'false_rejection')}
    for i in IDS:
        a, b = left[i], right[i]
        if a != b or a == 'U':
            reason = 'review'
        elif a == KEY[i]:
            reason = 'correct'
        else:
            reason = 'false_approval' if a == 'Y' else 'false_rejection'
        groups[reason].append(i)
    return {'scores': scores, 'counts': {k: len(v) for k, v in groups.items()}, 'ids': groups}


def profiles():
    choices = [[r['id'] for r in CASES_WITH_KEYS
                if r['task'] == task and r['key'] == key]
               for task, key in [('H', 'N'), ('F', 'N'), ('M', 'Y')]]
    return list(product(*choices))


def matrix():
    for a, b in product(profiles(), repeat=2):
        result = compare(answers(a), answers(b))
        groups = result['ids']
        yield {'errors_A': ' '.join(a), 'errors_B': ' '.join(b),
               **result['counts'], 'review_ids': ' '.join(groups['review']),
               'false_approval_ids': ' '.join(groups['false_approval']),
               'false_rejection_ids': ' '.join(groups['false_rejection'])}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trials', nargs='*')
    parser.add_argument('--matrix', action='store_true', help='Show the 64 constructed pairs')
    args = parser.parse_args()
    if args.matrix and not args.trials:
        report = list(matrix())
    elif not args.matrix and len(args.trials) == 2:
        try:
            report = compare(*(load(p) for p in args.trials))
        except (ValueError, OSError, csv.Error) as err:
            parser.error(str(err))
    else:
        parser.error('Pass two trial CSV paths or use --matrix.')
    print(json.dumps(report, indent=2))
