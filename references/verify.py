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


def scores():
    source = table("document-scores/docubench.csv")
    aggregate, = [r for r in source if r["doc_id"] == "AGGREGATE"]
    docs = [r for r in source if r["doc_id"] != "AGGREGATE"]
    require(len(docs) == len({r["doc_id"] for r in docs}) == 72, "Check the document IDs")
    values = [Decimal(r["docupipe_high"]) for r in docs]
    require(abs(sum(values) / 72 - Decimal(aggregate["docupipe_high"])) < Decimal("1e-12"),
            "Check the summary row separately")
    require(round(sum(values) * 100 / 72, 2) == Decimal("97.02") and values.count(1) == 31,
            "Check the mean and full-credit count")
    return "On 72 DocuBench files DocuPipe high averaged 97.02%. Only 31 received full credit."


def fallback():
    statuses = table("document-fallback/statuses.csv")
    status = {r["doc_id"]: r["status"] for r in statuses if r["primary"] == "gemini"}
    tests = table("document-fallback/decisions.csv")
    require(len(tests) == len(status) == 72 and {r["doc_id"] for r in tests} == set(status),
            "Check the fallback file IDs")
    first = after = changes = 0
    for row in tests:
        change = status[row["doc_id"]] == "failed"
        require(change == bool(int(row["switch"])), "Only replace failed runs")
        changes += change
        first += Decimal(row["first"]) >= Decimal(".95")
        after += Decimal(row["backup" if change else "first"]) >= Decimal(".95")
    require((changes, first, after) == (7, 40, 47), "Check the fallback at 95%")
    return "At 95%, replacing seven failed runs took Gemini from 40 to 47 of 72 passing files."


def pilot():
    def report(s):
        lines = (PROJECT / "pilot/example" / (s + ".tsv")).read_text(encoding="utf-8").splitlines()
        return dict(line.split("\t") for line in lines)

    plan, a, b = map(report, ("plan", "a", "b"))
    require(len(plan) == 10 and set(plan) == set(b) and set(plan) - set(a) == {"S09", "S10"},
            "Check missing grades")
    must = [k for k in plan if plan[k] == "must"]
    require(must == ["S10"] and b["S10"] == "pass" and list(b.values()).count("pass") == 8,
            "Check the mandatory order")
    results = {}
    for pair in product(("pass", "fail"), repeat=2):
        grades = dict(a, S09=pair[0], S10=pair[1])
        wins = grades[must[0]] == "pass" and list(grades.values()).count("pass") > 8
        results[pair] = wins
    require(all(wins == (s10 == "pass") for (_, s10), wins in results.items()), "Check all four outcomes")
    return "In ten fictional orders, S10 alone settles the result. Two 9/10 reports give opposite winners."


def runs(name):
    data = table(name + "/runs.csv")
    require(len(data) == len({(r["agent"], r["trial"], r["case"]) for r in data}) == 1824,
            "Check simulation keys")
    return data


def workload():
    group = [r for r in runs("approvals") if r["agent"] == "gpt-4.1-2025-04-14"]
    requests = [r["requests"].split("|") for r in group if r["requests"]]
    require((len(group), len(requests), sum(map(len, requests))) == (456, 403, 696),
            "Check conversations versus individual requests")
    return "In 456 GPT-4.1 simulations, 403 conversations contained 696 order change requests."


def tools():
    errors = [r for r in runs("tool-errors")
              if any(e.endswith(":1") for e in r["events"].split("|"))]
    require(len(errors) == 236 and sum(int(r["pass"]) for r in errors) == 131,
            "Check runs with error replies")
    return "Of 1,824 simulations, 236 had an error reply to an order change. Of these, 131 passed."


def match():
    checks = [r for r in table("property/agreement/decisions.csv")
              if r["language"] == "en" and r["rule"] == "all_four"]
    accepted = [r for r in checks if r["destination"]]
    wrong = {r["source"]: r["destination"] for r in accepted if r["source"] != r["destination"]}
    require(len(checks) == len({r["source"] for r in checks}) == 900 and len(accepted) == 12 and
            wrong == {"508": "507", "509": "507"}, "Check the English four-label results")
    return "Four English searches agreed on 12 of 900 fictional listings. Two of those 12 were wrong."


def upgrade():
    totals = []
    for name in ("five", "one"):
        data = table("vendors/upgrade/" + name + ".csv")
        require(len(data) == len({r["id"] for r in data}) == 12, "Check the twelve decisions")
        totals.append((sum(r["upgrade"] == r["key"] for r in data),
                       sum(r["upgrade"] != r["first"] for r in data),
                       sum(r["upgrade"] == r["first"] != r["key"] for r in data)))
    require(totals == [(10, 5, 0), (10, 1, 2)], "Check agreement on wrong decisions")
    return "Two fictional upgrades scored 10/12. Reviewing only disagreements left 0 vs 2 shared errors."


def sales():
    cases = table("property/comparables/cases.csv")
    pairs = defaultdict(list)
    for r in table("property/comparables/evidence.csv"):
        if r["first_five"] == "1":
            pairs[r["test_id"]].append(r["pair_rank"])
    require(len(cases) == len(pairs) == 157 and all(len(v) == 5 for v in pairs.values()),
            "Check the five earlier sales per estimate")
    for row in cases:
        require(len(set(pairs[row["id"]])) == int(row["pairs_in_first_five"]), "Check coordinates")
    sizes = [len(set(v)) for v in pairs.values()]
    require(sum(s < 5 for s in sizes) == 111 and sizes.count(1) == 26, "Check shared coordinates")
    return "In 111 of 157 tests the five nearest sales covered fewer than five coordinate pairs."


def ranked(source, percent):
    # Rebuild each queue using the requested budget. The saved 'selected' column
    # uses 20% and must not be used for the 30% comparison.
    data = table(source + "/trace.csv")
    chosen = {}
    errors = None
    for rule in ("distance", "spread"):
        groups = defaultdict(list)
        large = set()
        for row in data:
            if row["rule"] != rule:
                continue
            groups[row["period"]].append(row)
            actual = int(row["actual"])
            if abs(int(row["estimate"]) - actual) * 5 >= actual:
                large.add(row["id"])
        require(len(groups) == 4 and len(large) == 37 and
                len({r["id"] for group in groups.values() for r in group}) == 157, "Check estimates")
        require(errors is None or large == errors, "Use the same errors for both queues")
        errors = large
        chosen[rule] = set()
        for group in groups.values():
            order = sorted(group, key=lambda x: (-int(x[rule]), int(x["id"])))
            chosen[rule].update(x["id"] for x in order[:len(order) * percent // 100])
    return chosen["distance"], chosen["spread"], errors


def valuation():
    a, b, errors = ranked("property/review", 20)
    require((len(a), len(b), len(a & errors), len(b & errors), len(errors - a)) == (29, 29, 13, 9, 24),
            "Check the 20% review budget")
    return "At 20% capacity, distance selected 13 of 37 large errors in 29 places. Price range selected 9."


def queues(example=None):
    findings = []
    rows = table("review-switch/examples.csv")
    if example != "support":
        a, b, errors = ranked("review-switch", 30)
        require((len(a), len(b), len(a & b), len(a & errors), len(b & errors), len(a & b & errors),
                 len(errors - a - b)) == (45, 45, 20, 15, 15, 7, 14), "Check the 30% budget")
        row, = [r for r in rows if r["example"] == "property-30-20" and r["view"] == "complete"]
        require(int(row["both_errors"]) == 7 and int(row["proposed_cases"]) == len(b - a) == 25,
                "Check the additional files")
        findings.append("At 30% capacity, both lists of 45 contained 15 large errors. Seven overlapped.")
    if example != "property":
        source, = [r for r in table("review-switch/comparisons.csv")
                   if (r["sample"], r["primary"], r["partner"]) == ("all", "words", "pairs")]
        row, = [r for r in rows if r["example"] == "support-all-words-pairs" and r["view"] == "complete"]
        common = int(source["caught_by_both"])
        left, right = (common + int(source[k]) for k in ("only_disagreement_caught", "only_gap_caught"))
        require((int(source["cases"]), int(source["checks"]), left, right) == (3080, 351, 226, 231)
                and (left, right) == (int(row["min_a"]), int(row["min_b"])), "Check BANKING77 counts")
        findings.append("Of 3,080 support requests, two lists of 351 included 226 vs 231 mismatches.")
    return " ".join(findings)


CHECKS = {fn.__name__: fn for fn in (
    handoff, listing, retest, delivery, previews, digits, vendors, retail,
    scores, fallback, pilot, workload, tools, match, upgrade, sales, valuation, queues)}
KEYS = {'handoff': 'Samadi2026DecisionCheck',
 'listing': 'Samadi2026PhotoScorecard',
 'retest': 'Samadi2026PhotoRetest',
 'delivery': 'samadi2026photoreferences',
 'previews': 'samadi2026listingfiles',
 'digits': 'Samadi2026PropertyID',
 'vendors': 'samadi2026twelvedecisions',
 'retail': 'SamadiRepeatPurchase2026',
 'chen2015': 'Chen2015OnlineRetail',
 'scores': 'SamadiDocumentScores2026',
 'fallback': 'SamadiDocumentFallback2026',
 'pilot': 'samadi2026pilotevidence',
 'workload': 'Samadi2026ApprovalWorkload',
 'tools': 'Samadi2026ToolErrors',
 'match': 'samadi2026listingagreement',
 'upgrade': 'Samadi2026ReviewOverlap',
 'sales': 'samadi2026comparables',
 'valuation': 'samadi2026valuationreview',
 'queues': 'samadi2026reviewswitch',
 'docubench': 'DocuBench2026',
 'benchmark': 'Barres2025Tau',
 'yeh': 'yeh2018realestate',
 'banking': 'casanueva2020banking'}
CREDITS = {'retail': ['Chen2015OnlineRetail'],
 'scores': ['DocuBench2026'],
 'fallback': ['DocuBench2026'],
 'workload': ['Barres2025Tau'],
 'tools': ['Barres2025Tau'],
 'sales': ['yeh2018realestate'],
 'valuation': ['yeh2018realestate'],
 'queues': ['yeh2018realestate', 'casanueva2020banking']}
HASHES = {'works.csl.json': '3bee2ee28709201070644458af8ebfe100481f4a07a0101664c263060663b45d',
 'works.bib': '14757659d950cb0282b921d8ee33a3abe883cdc59c24c3ba5814a9ef90868e23',
 'works.ris': '548537ce1efa244e87d018b847a2515cd6e65ad2b708fa724476d67fe4e7d928',
 'evidence.csv': '8cd09495386b78ca4649d83a983dbf84bfabf40195b47fd637d8403088250e75'}


def verify_inputs(chosen, refs, example):
    evidence = table("references/evidence.csv")
    require(len(evidence) == len({row["path"] for row in evidence}) == 31 and
            {row["work"] for row in evidence} == set(CHECKS), "Check the evidence index")
    for row in evidence:
        if row["work"] not in chosen:
            continue
        if example == "support" and row["path"].endswith("/trace.csv"):
            continue
        if example == "property" and row["path"].endswith("/comparisons.csv"):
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
    parser.add_argument("--example", choices=("property", "support"),
                        help="Limit --only queues to one example and its source")
    args = parser.parse_args()
    if args.example and args.only != "queues":
        parser.error("--example requires --only queues")
    for filename, digest in HASHES.items():
        require(hashlib.sha256((HERE / filename).read_bytes()).hexdigest() == digest,
                "Reference file changed. Check " + filename)
    refs = json.loads((HERE / "works.csl.json").read_text(encoding="utf-8"))
    require([r["id"] for r in refs] == list(KEYS.values()), "Check citation order and IDs")
    chosen = [args.only] if args.only else list(CHECKS)
    verify_inputs(chosen, {r["id"]: r for r in refs}, args.example)
    values = {}
    wanted = set()
    for key in chosen:
        values[KEYS[key]] = queues(args.example) if key == "queues" else CHECKS[key]()
        wanted.add(KEYS[key])
        credits = CREDITS.get(key, [])
        if args.example:
            credits = [KEYS["yeh" if args.example == "property" else "banking"]]
        wanted.update(credits)
    selection = [r for r in refs if r["id"] in wanted]
    if args.format == "text":
        for r in selection:
            print(values.get(r["id"], "Credit the source separately."))
            authors = " and ".join(a["family"] + ", " + a["given"] for a in r["author"])
            print(f"{authors} ({r['issued']['date-parts'][0][0]}). {r['title']}")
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
