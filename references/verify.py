"""Check the numbers in the decision guides, then print the corresponding sources.

Run from a complete repository checkout with Python 3.9 or later. No network or
third-party packages are needed. This checks published tables, not raw model runs.
"""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product, combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent


def require(condition, note):
    if not condition:
        raise ValueError(note)


def table(name):
    with (PROJECT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def records(name):
    return [json.loads(line) for line in (PROJECT / name).read_text(encoding="utf8").splitlines()]


def handoff():
    rows = records("examples/recent-note.en.jsonl")
    require(len({row[0] for row in rows}) == len(rows) == 8, "Expected eight unique histories")
    scores = []
    for field in (2, 3):
        groups = defaultdict(Counter)
        for row in rows:
            groups[row[field]][row[1]] += 1
        scores.append(sum(max(group.values()) for group in groups.values()))
    require(scores == [5, 7], "Check the two input conditions")
    return "8 histories. A fixed rule can match at most 5 decisions, or 7 with the handoff."


def listing():
    rows = records("property/property-photos.jsonl")
    expected = {(a, b) for a in ("14", "41") for b in ("14", "41")}
    require(len(rows) == 4 and {tuple(r[3].split("/")) for r in rows} == expected,
            "Check listing and source combinations")
    for _, key, source, full in rows:
        a, b = full.split("/")
        require(source == b and key == ("LINK" if a == b else "CHECK"), "Check the photo key")
    for choices in product(("LINK", "CHECK"), repeat=2):
        rule = dict(zip(("14", "41"), choices))
        require(sum(rule[row[2]] == row[1] for row in rows) == 2, "Check the source-only bound")
    return "4 decisions. Each of four binary rules using the source alone gets 2 right."


def retest():
    rows = table("property/order/triples.csv")
    orders = {r["order"] for r in table("property/order/orders.csv")}
    triples = [tuple(r[f"order_{x}"] for x in "abc") for r in rows]
    require(len(orders) == 24 and len(rows) == 2024 and
            set(triples) == set(combinations(sorted(orders), 3)), "Check all sets of three orders")
    counts = Counter(int(r["field_by_position"]) for r in rows)
    require(counts == {8: 96, 9: 320, 10: 576, 11: 960, 12: 72}, "Check the shortcut limits")
    return "96 of 2,024 sets of three orders cap the specified shortcut at 8 of 12."


def delivery():
    rows = table("property/files/References.csv")
    swaps = [r for r in rows if r["delivery"] == "swap"]
    require(len(swaps) == 2 and all(r["received"] == r["copies"] == "4" for r in swaps),
            "Check the swap delivery")
    require({r["reference"]: r["retained"] for r in swaps} == {"trusted": "2", "swap": "4"},
            "Check the reference used")
    return "Same 4 files. 2 match the approved list. All 4 match a copy of the delivery."


def previews():
    rows = table("property/files/Exchange-totals.csv")
    pages = table("property/files/Page-images.csv")
    require(len(pages) == 360 and len(rows) == 4, "Check the saved snapshot")
    require(sum(int(r["swaps"]) for r in rows) == len(pages) * (len(pages) - 1) // 2 == 64620,
            "Check all pairs of pages")
    require(all(int(r["listed_counts_changed"]) == int(r["combined_file_copies_changed"]) == 0
                for r in rows), "Check the inventory")
    changed = sum(int(r["changed_assignments_detected"]) for r in rows)
    require(changed == sum(int(r["swaps"]) for r in rows if r["same_bytes"] == "0") == 59826,
            "Check the changed assignments")
    return "59,826 of 64,620 simulated swaps change assignments. File counts stay the same."


def digits():
    rows = table("property/shortlist/results/case357.csv")
    for lang, chars, expected in (("ar", "arabic", 762), ("fa", "persian", 506)):
        group = [r for r in rows if r["language"] == lang and r["subject"] == "roof"
                 and r["source"] == "357" and r["catalogue"] == "ascii"
                 and r["query"] in ("ascii", chars)]
        require(len(group) == 2 and all(r["best_rank"] == r["worst_rank"] for r in group),
                "Check rank ties and language")
        require({r["query"]: int(r["best_rank"]) for r in group} == {"ascii": 1, chars: expected},
                "Check the changed query digits")
    return "One roof label for listing 357. Rank 1 to 762 in Arabic, 1 to 506 in Persian."


def vendors():
    def read(name):
        rows = table("vendors/" + name + ".csv")
        result = {r["id"]: r["decision"] for r in rows}
        require(len(result) == len(rows) == 12 and set(result.values()) == {"Y", "N"},
                "Check the twelve decisions")
        return result

    key, a = read("answer-key"), read("trial-first")
    for trial, shared in (("trial-loading", "C28"), ("trial-listing", "D75")):
        b = read(trial)
        require(key.keys() == a.keys() == b.keys(), "Check the same files")
        failures = [{i for i in key if sample[i] != key[i]} for sample in (a, b)]
        require([len(f) for f in failures] == [3, 3] and failures[0] & failures[1] == {shared},
                "Check the shared mistake")
        agreements = [i for i in a if a[i] == b[i]]
        pairs = list(combinations(agreements, 2))
        require(len(agreements) == 8 and len(pairs) == 28 and
                sum(shared in p for p in pairs) == 7, "Check the additional review pairs")
    return "Both trials score 9/12. The shared error is C28 or D75. 7 of 28 pairs include it."


def retail():
    rows = [r for r in table("retail/results.csv") if r["slots"] == "100"]
    ties = [r for r in table("retail/ties.csv") if r["slots"] == "100" and r["ranker"] == "frequent"]
    require(len(ties) == len(rows) == len({r["first_day"] for r in rows}) == 4 and
            {r["first_day"] for r in rows} == {r["first_day"] for r in ties}, "Check the four windows")
    require(sum(Decimal(r["RFM"]) for r in rows) == 345, "Check the model total")
    require([sum(int(r[field]) for r in ties) for field in ("worst", "best")] == [343, 344],
            "Check the ranking rule at the tie boundary")
    return "400 list places. The model picked 345 cases with a later purchase, the rule 343 or 344."


CHECKS = {fn.__name__: fn for fn in (handoff, listing, retest, delivery, previews, digits, vendors, retail)}
KEYS = dict(handoff="Samadi2026DecisionCheck", listing="Samadi2026PhotoScorecard",
            retest="Samadi2026PhotoRetest", delivery="samadi2026photoreferences",
            previews="samadi2026listingfiles", digits="Samadi2026PropertyID",
            vendors="samadi2026twelvedecisions", retail="SamadiRepeatPurchase2026",
            chen2015="Chen2015OnlineRetail")


def verify_inputs(chosen, refs):
    evidence = table("references/evidence.csv")
    require(len(evidence) == len({row["path"] for row in evidence}) == 14 and
            {row["work"] for row in evidence} == set(CHECKS), "Check the evidence index")
    for row in evidence:
        if row["work"] not in chosen:
            continue
        path = (PROJECT / row["path"]).resolve()
        require(PROJECT in path.parents, "Unexpected input path")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"],
                "Data changed since publication. Recheck " + row["path"])
        require(row["citation"] == refs[KEYS[row["work"]]]["URL"], "Check the citation URL")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=sorted(CHECKS), help="Choose one finding")
    parser.add_argument("--format", choices=("text", "ris", "bib", "json"), default="text")
    args = parser.parse_args()
    refs = json.loads((HERE / "works.csl.json").read_text(encoding="utf-8"))
    require([r["id"] for r in refs] == list(KEYS.values()), "Check citation order and IDs")
    chosen = [args.only] if args.only else list(CHECKS)
    verify_inputs(chosen, {r["id"]: r for r in refs})
    values = {KEYS[k]: CHECKS[k]() for k in chosen}
    if "retail" in chosen:
        chosen.append("chen2015")
    wanted = {KEYS[k] for k in chosen}
    selection = [r for r in refs if r["id"] in wanted]
    if args.format == "text":
        for r in selection:
            print(values.get(r["id"], "Credit the original data separately."))
            a = r["author"][0]
            print(f"{a['family']}, {a['given']} ({r['issued']['date-parts'][0][0]}). {r['title']}")
            print(r["URL"], end="\n\n")
    elif args.format == "json":
        print(json.dumps(selection, ensure_ascii=False, indent=2))
    else:
        raw = (HERE / ("works." + args.format)).read_text(encoding="utf-8")
        parts = raw.strip().split("\n\n")
        require(len(parts) == len(refs), "Check the number of records")
        output = []
        for record, part in zip(refs, parts):
            require(record["URL"] in part and record["title"] in part, "Check the record order")
            if record["id"] in wanted:
                output.append(part)
        sys.stdout.write("\n\n".join(output) + "\n")


if __name__ == "__main__":
    main()
