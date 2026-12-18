"""Can the supplier pass without reading the listing? Python 3.9+, no network."""
from collections import Counter
from itertools import product
import json
from pathlib import Path


def distribution(inputs, expected):
    """Try all fixed rules on the supplied values for one or both fields."""
    distinct = sorted(set(inputs))
    counts = Counter()
    for actions in product(("LINK", "CHECK"), repeat=len(distinct)):
        rule = dict(zip(distinct, actions))
        score = sum(rule[x] == decision for x, decision in zip(inputs, expected))
        counts[score] += 1
    return dict(sorted(counts.items()))


def verify():
    file = Path(__file__).with_name("property-photos.jsonl")
    rows = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
    pairs = ["14/14", "14/41", "41/14", "41/41"]
    decisions = ["LINK", "CHECK", "CHECK", "LINK"]
    sources = ["14", "41", "14", "41"]
    if rows != [list(row) for row in zip("ABCD", decisions, sources, pairs)]:
        raise ValueError("Expected the four original fictional records in order.")
    result = {}
    for n in (2, 4):
        sole = distribution(sources[:n], decisions[:n])
        both = distribution(pairs[:n], decisions[:n])
        outcomes = ["LINK" if source == "14" else "CHECK" for source in sources[:n]]
        result[str(n)] = {
            "rules_by_score_source_only": sole,
            "rules_by_score_both": both,
            "source_only_maximum": max(sole),
            "both_maximum": max(both),
            "shortcut_mistakes": [row[0] for row, action in zip(rows, outcomes)
                                  if row[1] != action],
        }
    return result


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
