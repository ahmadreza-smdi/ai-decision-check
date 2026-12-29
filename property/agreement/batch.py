"""One-to-one batch check. Python 3.10+ and local inputs only."""
from argparse import ArgumentParser
from collections import defaultdict

from decisions import IDS, LANGUAGES, ROOT, RULES, choices, decide, dump

SIZES = (900, 100, 1)
GROUPS = ('all_four', 'balcony+bathroom', 'roof+kitchen')


def repeated_destinations(records):
    """Return all files competing for a destination in one batch.

    Pass (file_key, proposed_listing) for an entire batch, one row per
    distinct file. Use None for an unresolved file. File keys and listing
    keys must be nonempty strings. No correct answer enters this function.
    """
    seen = set()
    claims = defaultdict(list)
    for key, listing in records:
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError('Expected one nonempty key per distinct file')
        seen.add(key)
        if listing is None:
            continue
        if not isinstance(listing, str) or not listing.strip():
            raise ValueError('Expected a nonempty listing ID or None')
        claims[listing].append(key)
    return {listing: keys for listing, keys in claims.items() if len(keys) > 1}


def audit(suggestions, size):
    if type(size) is not int or size not in SIZES or len(suggestions) != len(IDS):
        raise ValueError('Expected the fixed batch size and 900 suggestions')
    repeated = {}
    groups = 0
    for start in range(0, len(IDS), size):
        files = [(f'file-{i}', str(item) if item is not None else None)
                 for i, item in enumerate(suggestions[start:start+size], start)]
        duplicates = repeated_destinations(files)
        groups += len(duplicates)
        for keys in duplicates.values():
            for key in keys:
                repeated[key] = len(keys)
    # Reveal the source IDs to score the decision only after closing the batch.
    flagged = []
    remaining = []
    for i, (actual, predicted) in enumerate(zip(IDS, suggestions, strict=True)):
        if predicted is None:
            continue
        count = repeated.get(f'file-{i}')
        if count:
            flagged.append(dict(source=actual, proposed=predicted, claimants=count,
                                originally_correct=int(predicted == actual)))
        else:
            remaining.append((actual, predicted))
    errors = [(n, v) for n, v in remaining if n != v]
    extra_correct = sum(r['originally_correct'] for r in flagged)
    extra_wrong = len(flagged) - extra_correct
    accepted = len(remaining) + len(flagged)
    row = dict(batch_size=size, total=len(IDS), accepted_before=accepted,
               wrong_before=len(errors)+extra_wrong, held_before=len(IDS)-accepted,
               repeated_groups=groups, extra_checks=len(flagged),
               correct_held=extra_correct, wrong_held=extra_wrong,
               accepted_after=len(remaining), right_after=len(remaining)-len(errors),
               wrong_after=len(errors), held_after=len(IDS)-len(remaining),
               first_error=errors[0][0] if errors else '',
               first_prediction=errors[0][1] if errors else '')
    return row, flagged


def compare():
    table = choices((ROOT / 'rankings.csv').read_bytes())
    totals = []
    changes = []
    for lang in LANGUAGES:
        for rule in GROUPS:
            suggestions = [decide(tuple(table[lang, n][i] for i in RULES[rule]))[1]
                           for n in IDS]
            for size in SIZES:
                row, flags = audit(suggestions, size)
                totals.append(dict(language=lang, rule=rule, **row))
                changes.extend(dict(language=lang, rule=rule, batch_size=size, **x)
                               for x in flags)
    return {'batches.csv': dump(totals), 'flagged.csv': dump(changes)}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    write = parser.parse_args().write
    for name, raw in compare().items():
        target = ROOT / name
        if write:
            target.write_bytes(raw)
        if target.read_bytes() != raw:
            raise SystemExit(f'Check {name}')
        print(f'{name} verified')
