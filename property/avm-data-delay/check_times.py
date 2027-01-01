"""Check recorded input availability against prediction time. Python 3.10+, no network."""
import csv
from collections import Counter
import datetime as dt
import json
from pathlib import Path
import re
import sys

HEADER = ['decision','input_version','event_at','available_at','predicted_at','expected_inputs']
STAMP = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-](?:0[0-9]|1[0-9]|2[0-3]):[0-5][0-9])')


def instant(value):
    """Require seconds and an explicit offset. Negative zero means unknown."""
    if not STAMP.fullmatch(value) or value.endswith('-00:00'):
        raise ValueError('Use a timestamp with seconds and a known UTC offset')
    try:
        return dt.datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(dt.timezone.utc)
    except (ValueError, OverflowError):
        raise ValueError('Invalid timestamp') from None


def audit(stream):
    """Inspect one row per reported decision and exact input version."""
    src = csv.reader(stream, strict=True)
    if next(src, None) != HEADER:
        raise ValueError('Use the exact six columns in example.csv')
    groups = {}
    versions = {}
    for number, line in enumerate(src, 1):
        try:
            if len(line) != 6:
                raise ValueError('Expected six cells')
            case, key, ev, av, pred, count = line
            if not all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,62}', token) for token in [case, key]):
                raise ValueError('Use short opaque IDs')
            if not re.fullmatch('[1-9][0-9]{0,6}', count):
                raise ValueError('Invalid expected count')
            event, when = instant(ev), instant(pred)
            arrival = instant(av) if av else None
            if arrival is not None and arrival < event:
                raise ValueError('Availability predates event')
            if versions.setdefault(key, (event, arrival)) != (event, arrival):
                raise ValueError('Conflicting times for one input version')
            group = groups.setdefault(case, {'cut': when, 'expected': int(count), 'entries': {}})
            if (when, int(count)) != (group['cut'], group['expected']):
                raise ValueError('Conflicting prediction time or input count')
            entries = group['entries']
            if key in entries:
                raise ValueError('Duplicate version within one decision')
            if len(entries) >= int(count):
                raise ValueError('More inputs than declared')
            issues = []
            if event > when:
                issues.append('event_after_prediction')
            elif event == when:
                issues.append('event_tied')
            if arrival is None:
                issues.append('availability_unknown')
            elif arrival == when:
                issues.append('availability_tied')
            elif arrival > when:
                issues.append('available_after_prediction')
            entries[key] = (number, issues)
        except ValueError as exc:
            raise ValueError(f'Data record {number}. {exc}') from None
    if not groups:
        raise ValueError('No decisions supplied')
    results = []
    statuses = Counter()
    for index, group in enumerate(groups.values(), 1):
        entries = group['entries']
        missing = group['expected'] - len(entries)
        review = [{'record': i, 'issues': kinds} for i, kinds in entries.values() if kinds]
        late = any(kind in ('event_after_prediction','available_after_prediction')
                   for r in review for kind in r['issues'])
        status = 'late' if late else ('unresolved' if missing or review else 'before')
        statuses[status] += 1
        results.append(dict(decision_order=index, status=status, missing_rows=missing,
                            inspected=len(entries), review=review))
    return dict(decisions=len(groups), counts={k:statuses[k] for k in ('before','late','unresolved')},
                results=results)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 check_times.py example.csv')
    try:
        with Path(sys.argv[1]).open(encoding='utf-8-sig', newline='') as f:
            report = audit(f)
    except UnicodeError:
        raise SystemExit('Expected UTF-8 data') from None
    except (OSError, csv.Error):
        raise SystemExit('Unable to read input CSV') from None
    except ValueError as err:
        raise SystemExit(str(err)) from None
    print(json.dumps(report, indent=2))
    sys.exit(2 if report['counts']['before'] != report['decisions'] else 0)
