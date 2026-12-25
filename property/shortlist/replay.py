"""Recalculate four 900-listing rankings from the offline reader with Python 3.10+."""
import argparse
import base64
import csv
import hashlib
import math
from pathlib import Path
import re
import struct

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "Samadi-Listing-357.html"
SHA256 = "6e136b579da53d64dfddd2e5ed18579b4b13a96718fcb4254c5cf9b7a942c1a7"
SCALE = 10_000_000
VARIANTS = {"ar": "arabic", "fa": "persian"}


def read_vectors(source=SOURCE):
    blocks = re.findall(rb'<script id="vectors" type="application/octet-stream">([^<]+)</script>',
                        source.read_bytes())
    if len(blocks) != 1:
        raise ValueError("Expected one set of model outputs")
    raw = base64.b64decode(blocks[0], validate=True)
    if len(raw) != 1804 * 384 * 4 or hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("The saved vectors have changed")
    return list(struct.iter_unpack("<384f", raw))


def calculate(query, listings):
    # The browser sums in a loop. Here we use an accurate sum as a separate check.
    scores = [(round(math.fsum(a * b for a, b in zip(query, listing)) * SCALE), i)
              for i, listing in enumerate(listings, start=100)]
    scores.sort(key=lambda pair: (-pair[0], pair[1]))
    return [(rank, number, f"{score / SCALE:.7f}")
            for rank, (score, number) in enumerate(scores, start=1)]


def reproduce(source=SOURCE):
    vectors = read_vectors(source)
    for i, (lang, other) in enumerate(VARIANTS.items()):
        start = i * 902
        listings = vectors[start + 2:start + 902]
        for j, script in enumerate(("ascii", other)):
            yield lang, script, calculate(vectors[start + j], listings)


def check(results, table):
    with table.open(encoding="utf-8", newline="") as fp:
        rows = list(csv.DictReader(fp))
    for lang, script, ranking in results:
        row, = [x for x in rows if x["language"] == lang and x["query"] == script
                and x["catalogue"] == "ascii" and x["subject"] == "roof" and x["source"] == "357"]
        target, = [x for x in ranking if x[1] == 357]
        first = ranking[0]
        tied = [x[0] for x in ranking if x[2] == target[2]]
        actual = [min(tied), max(tied), target[2], first[1], first[2],
                  sum(x[2] == first[2] for x in ranking)]
        fields = ("best_rank", "worst_rank", "correct_score", "top_id", "top_score", "top_ties")
        if [str(v) for v in actual] != [row[k] for k in fields]:
            raise ValueError(f"Published table differs for {lang} / {script}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="write all scores to a new file")
    args = parser.parse_args()
    results = list(reproduce())
    check(results, HERE / "results" / "case357.csv")
    for lang, script, ranking in results:
        target, = [x for x in ranking if x[1] == 357]
        print(f"{lang} {script:7} | rank of 357 = {target[0]:3} | first ten:",
              " ".join(str(number) for _, number, _ in ranking[:10]))
    if args.csv:
        with args.csv.open("x", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp, lineterminator="\n")
            writer.writerow(["language", "query", "rank", "id", "score"])
            for lang, script, ranking in results:
                writer.writerows((lang, script, *row) for row in ranking)


if __name__ == "__main__":
    main()
