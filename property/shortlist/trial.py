"""Prepare a fictional top-ten test and score a complete return. No network."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import sys
from labels import LANGUAGES, SUBJECTS, SCRIPTS, IDS, label

TITLE = "Ahmadreza Samadi (2026). Does the right property reach the ID check? Study 1.0."
LIMIT = 1_000_000
HEADER = ["request", "state"] + [f"slot{i}" for i in range(1, 11)]
DEFAULT = ("ar", "roof", "ascii", "arabic", 357)


def inputs(language, subject, catalogue, variant, seed):
    if language not in LANGUAGES or subject not in SUBJECTS[:2] or catalogue not in SCRIPTS:
        raise ValueError("Unknown test")
    if variant not in SCRIPTS[1:] or type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Use arabic or persian and an integer seed from 0 to 4294967295")
    rng = random.Random(seed)
    # Explicit permutation keeps results stable across supported versions.
    def shuffled(items):
        return [v for _, v in sorted((rng.random(), x) for x in items)]
    fingerprint = json.dumps(["1.0", language, subject, catalogue, variant, seed]).encode()
    prefix = hashlib.sha256(fingerprint).hexdigest()[:20] + "-"
    maps = {n: f"L{prefix}{i:04}" for i, n in enumerate(shuffled(IDS), 1)}
    cases = shuffled([(q, n) for q in ("ascii", variant) for n in IDS])
    links = {f"Q{prefix}{i:04}": (n, q, maps[n]) for i, (q, n) in enumerate(cases, 1)}
    return maps, links


def tables(config):
    l, t, c, _, _ = config
    codes, key = inputs(*config)
    listings = [["record", "text"]] + [[k, label(l, "listing", c, n)] for n, k in codes.items()]
    queries = [["request", "text"]] + [[k, label(l, t, q, n)] for k, (n, q, _) in key.items()]
    blank = [HEADER] + [[k] + [""] * 11 for k in key]
    return {"listings.csv": listings, "queries.csv": queries, "return.csv": blank}


def prepare(folder, config):
    docs = tables(config)
    folder.mkdir()
    (folder / "settings.json").write_text(json.dumps(list(config)) + "\n", encoding="utf-8")
    for filename, rows in docs.items():
        with (folder / filename).open("x", newline="", encoding="utf-8-sig") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


def read_once(path):
    if path.stat().st_size > LIMIT:
        raise ValueError("CSV exceeds the test size limit")
    return path.read_bytes()


def rows(buffer):
    with io.StringIO(buffer.decode("utf-8-sig"), newline="") as f:
        return list(csv.reader(f, strict=True))


def score(folder, response):
    settings = folder / "settings.json"
    if settings.stat().st_size > 1024:
        raise ValueError("Invalid configuration")
    config = json.loads(settings.read_text(encoding="utf-8"))
    if not isinstance(config, list) or len(config) != 5:
        raise ValueError("Invalid configuration")
    codes, key = inputs(*config)
    reference = tables(config)
    for filename in ("listings.csv", "queries.csv"):
        if rows(read_once(folder / filename)) != reference[filename]:
            raise ValueError("Original test changed. Restore its inputs first.")
    buffer = read_once(response)
    raw = rows(buffer)
    if len(raw) != 1801 or raw[0] != HEADER:
        raise ValueError("Expected the original 12 columns and exactly 1800 data rows")
    answers = {}
    known = set(codes.values())
    states = Counter()
    for i, row in enumerate(raw[1:], 2):
        if len(row) != 12 or row[0] not in key or row[0] in answers:
            raise ValueError(f"Row {i}. Unknown, repeated or malformed request")
        request, state, *ordered = row
        unique = set(ordered)
        valid = state == "LIST" and len(unique) == 10 and unique <= known
        if not valid and not (state in ("EMPTY", "TIMEOUT") and unique == {""}):
            raise ValueError(f"Row {i}. Supply ten distinct known records or mark EMPTY or TIMEOUT with blank slots")
        n, script, correct = key[request]
        states[script, state] += 1
        answers[request] = ordered.index(correct) + 1 if correct in ordered else 0
    variant = config[3]
    paired = {(n, q): answers[k] for k, (n, q, _) in key.items()}
    moves = Counter(("in" if paired[n, "ascii"] else "out") + "_to_" +
                    ("in" if paired[n, variant] else "out") for n in IDS)
    report = dict(method=TITLE, author_profile="https://a-samadi.com/about.html",
                  observation="Supplied return. No independent use, identity or endorsement verified.",
                  test=dict(zip(("language", "subject", "catalogue", "variant", "seed"), config)),
                  per_format={}, changes={k: moves[k] for k in ("in_to_in", "in_to_out", "out_to_in", "out_to_out")},
                  return_sha256=hashlib.sha256(buffer).hexdigest())
    for q in ("ascii", variant):
        ranks = [paired[n, q] for n in IDS]
        report["per_format"][q] = dict(total=900, first=ranks.count(1),
                included=900-ranks.count(0), missing=ranks.count(0),
                lists=states[q, "LIST"], empty=states[q, "EMPTY"], timeout=states[q, "TIMEOUT"])
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    new = sub.add_parser("new")
    new.add_argument("directory", type=Path)
    for (flag, choices), default in zip([("language", LANGUAGES), ("subject", SUBJECTS[:2]),
                                         ("catalogue", SCRIPTS), ("variant", SCRIPTS[1:])], DEFAULT):
        new.add_argument("--"+flag, choices=choices, default=default)
    new.add_argument("--seed", type=int, default=DEFAULT[-1])
    grade = sub.add_parser("score")
    grade.add_argument("directory", type=Path)
    grade.add_argument("return_csv", type=Path)
    args = cli.parse_args()
    if args.mode == "new":
        prepare(args.directory, (args.language, args.subject, args.catalogue, args.variant, args.seed))
    else:
        print(json.dumps(score(args.directory, args.return_csv), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, csv.Error, ValueError) as e:
        sys.exit(f"No result. {e}")
