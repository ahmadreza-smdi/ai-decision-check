"""Trace one fictional property file under the four-label agreement rule."""
import argparse
import json

from batch import SIZES, repeated_destinations
from decisions import IDS, LANGUAGES, ROOT, choices, decide


def trace(lang, source, table):
    if lang not in LANGUAGES or type(source) is not int or source not in IDS:
        raise ValueError('Expected en, fa or ar and an ID from 100 to 999')
    choices_for_file = table[lang, source]
    state, selected = decide(choices_for_file)
    result = dict(language=lang, source=source, first_choices=choices_for_file,
                  rule=state, proposed=selected, batches=[])
    for size in SIZES:
        start = (source - 100) // size * size + 100
        batch = []
        for n in range(start, start + size):
            pick = decide(table[lang, n])[1]
            batch.append((str(n), str(pick) if pick is not None else None))
        group = repeated_destinations(batch).get(str(selected), [])
        action = 'review' if selected is None or group else 'accept'
        result['batches'].append(dict(size=size, start=start, action=action, shared_by=group))
    if selected is not None:
        result['correct_if_accepted'] = selected == source
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('language', choices=LANGUAGES)
    parser.add_argument('source', type=int, help='100 through 999')
    args = parser.parse_args()
    if args.source not in IDS:
        parser.error('Enter a property number from 100 to 999')
    rankings = choices((ROOT / 'rankings.csv').read_bytes())
    print(json.dumps(trace(args.language, args.source, rankings), indent=2))
