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
import re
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
    return "For 157 estimates at 20% capacity, distance selected 13 of 37 large errors in 29 places. Price range selected 9."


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
        findings.append("For 157 estimates, both lists of 45 at 30% capacity contained 15 of 37 large errors. Seven overlapped.")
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


def context():
    """Replay earlier lookups per trial, counting duplicate items separately."""
    history = defaultdict(list)
    totals = Counter()
    seen = set()
    for r in table("approvals/context/events.csv"):
        key = (r["agent"], r["trial"], r["case"])
        event = key + (r["message"], r["slot"])
        require(event not in seen, "Duplicate event")
        seen.add(event)
        reads = history[key]
        items = Counter(r["items"].split())
        if r["kind"] == "read":
            reads.append((r["order"], items))
            continue
        require(r["kind"] in {"items", "return", "exchange"}, "Unexpected action")

        def covers(record):
            return bool(record and items and r["order"] == record[0] and not items - record[1])

        match = next((p for p in reversed(reads) if p[0] == r["order"]), None)
        totals["all"] += 1
        if not covers(match):
            totals["uncovered"] += 1
            totals["passed"] += int(r["pass"])
        if r["agent"] == "gpt-4.1-2025-04-14":
            totals["cases"] += 1
            totals["latest"] += int(bool(reads) and covers(reads[-1]))
            totals["three"] += int(any(map(covers, reads[-3:])))
            totals["sent"] += len(reads[-3:])
            totals["matched"] += int(covers(match))
    require(totals == dict(all=1987, uncovered=14, passed=6, cases=495, latest=229,
                           three=417, sent=1202, matched=495), "Check order context")
    return ("GPT-4.1 simulation, 495 proposals. Last lookup covered 229. Last three covered "
            "417 with 1,202 records. Matching the order covered 495. Across all configurations "
            "14 of 1,987 were still uncovered, including 6 in passing runs.")


def repeats():
    groups = table("approvals/repeats/groups.csv")
    require(len(groups) == len({(r["agent"], r["case"]) for r in groups}) == 456,
            "Check four-trial groups")
    tasks = [r for r in groups if r["agent"] == "gpt-4.1-2025-04-14"]
    passed = [r for r in tasks if int(r["passes"]) == 4]
    varied = []
    for r in passed:
        counts = [int(r["requests_" + str(i)]) for i in range(1, 5)]
        require(max(counts) - min(counts) == int(r["requests_range"]), "Check request range")
        if min(counts) != max(counts):
            varied.append((r["case"], counts))
    require((len(tasks), len(passed), len(varied)) == (114, 60, 7) and
            ("T013", [0, 1, 0, 0]) in varied, "Check repeat workload")
    return ("GPT-4.1 passed all 4 simulated trials on 60 of 114 tasks. The number of "
            "order change requests varied on 7 of those 60.")


def extra():
    """Keep the original 29 fixed. Check the two extensions against observed prices."""
    data = table("property/extra-reviews/review-capacity.csv")
    periods = {r["id"]: r["period"] for r in data}
    errors = {r["id"] for r in data if
              5 * abs(int(r["estimate_x100"]) - int(r["unit_price_x100"])) >= int(r["unit_price_x100"])}
    require(len(data) == len(periods) == 157 and len(errors) == 37, "Check sales and prices")
    chosen = defaultdict(set)
    for r in table("property/extra-reviews/files.csv"):
        if (r["first_rule"], r["tie_id"]) == ("distance", "low"):
            require(periods[r["id"]] == r["period"] and r["id"] not in chosen[r["group"]],
                    "Check period and unique sales")
            chosen[r["group"]].add(r["id"])
    initial, keep, switch = (chosen[k] for k in ("locked", "keep", "switch"))
    require(not initial & (keep | switch) and len(keep) == len(switch) == 16,
            "Check extra selections")
    summary, = [r for r in table("property/extra-reviews/results.csv") if
                (r["first_rule"], r["tie_id"], r["threshold_pct"], r["period"])
                == ("distance", "low", "20", "all")]
    fields = ("initial", "extra", "initial_errors", "keep_errors", "switch_errors", "shared_errors")
    require(tuple(int(summary[k]) for k in fields) ==
            (len(initial), len(keep), len(initial & errors), len(keep & errors),
             len(switch & errors), len(keep & switch & errors)) == (29, 16, 13, 2, 5, 0),
            "Check the fixed starting set")
    return ("In 157 historical sales, 29 distance picks contained 13 of 37 large errors. "
            "The next 16 added 2 by distance or 5 by price range. At 45 reviews that is "
            "15 or 18 errors, using a 20% threshold.")



def normal_number(value):
    """Match complete figures in the short findings, using three digit sets."""
    value = value.strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٬٫", "01234567890123456789,."))
    if not re.fullmatch(r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?", value):
        raise ValueError("Enter one figure, such as 45, 1,987 or 97.02")
    return value.replace(",", "")


def numbers(finding):
    # Exclude model names and case codes. Include the two counts in a fraction separately.
    finding = finding.replace("GPT-4.1", "")
    words = "zero one two three four five six seven eight nine ten".split()
    finding = re.sub(r"\b(?:" + "|".join(words) + r")\b",
                     lambda m: str(words.index(m[0].lower())), finding, flags=re.I)
    return sorted({normal_number(m) for m in re.findall(
        r"(?<![\w,])\d+(?:,\d{3})*(?:\.\d+)?(?!\w)", finding)})



def stress():
    data = table("approvals/stress/groups.csv")
    trials = [r for r in data if r["agent"] == "gpt-4.1-2025-04-14"]
    counts = {r["case"]: [int(r["requests_" + str(n)]) for n in range(1, 5)] for r in trials}
    require(len(counts) == len(trials) == 114 and counts["T096"] == [2, 0, 2, 3], "Check T096")
    before = list(map(sum, zip(*counts.values())))
    one_swap = max(before[t] + max(max(v) - v[t] for v in counts.values()) for t in range(4))
    counts["T096"][1], counts["T096"][3] = counts["T096"][3], counts["T096"][1]
    after = list(map(sum, zip(*counts.values())))
    require(before == [171, 179, 175, 171] and after == [171, 182, 175, 168] and
            sum(before) == sum(after) == 696 and max(after) == one_swap == 182, "Check trial peaks")

    def primary(path):
        return [r for r in table("approvals/stress/" + path)
                if r["agent"] == "gpt-4.1-2025-04-14" and r["subset"] == "all"]

    event, = [r for r in primary("peaks.csv") if r["allowed"] == "1"]
    limit, = [r for r in primary("limits.csv") if r["capacity"] == "180"]
    require(event["swaps"] == "T096:4>2" and limit["min_tasks"] == "1" and
            event["peak"] == limit["scenario_peak"] == "182", "Check scenario and budget")
    return ("Across 114 simulated GPT-4.1 tasks, one task swap raises the peak from 179 "
            "to a hypothetical 182, above a limit of 180. Total requests stay at 696.")


def teams():
    data = table("approvals/teams/batches.csv")
    actions = ("cancel", "exchange", "return", "address", "items", "payment")
    counts = {r["batch"]: [int(r[k]) for k in actions] for r in data}
    require(len(counts) == len(data) == 16 and max(map(sum, counts.values())) == 190,
            "Check retail batches")
    plans = table("approvals/teams/plans.csv")
    require(len(plans) == len({p["queues"] for p in plans}) == 52, "Check team assignments")
    layouts = []
    for plan in plans:
        groups = [part.split("+") for part in plan["queues"].split("|")]
        require(sorted(t for group in groups for t in group) == sorted(actions)
                and groups[-1] == ["payment"], "Check payment queue")
        if max(map(len, groups)) <= 2:
            layouts.append((plan["queues"], [[actions.index(k) for k in g] for g in groups]))

    def demand(row, groups):
        return [sum(row[j] for j in group) for group in groups]

    def choice(omit):
        fits = []
        for label, groups in layouts:
            calls = [demand(row, groups) for k, row in counts.items() if k != omit]
            slots = list(map(max, zip(*calls)))
            fits.append((sum(slots), label, slots, groups))
        fits.sort()
        require(fits[0][0] < fits[1][0], "Expected one best plan")
        return fits[0]

    require(len(layouts) == 26 and choice(None)[0] == 197, "Check full plan")
    tests = table("approvals/teams/omissions.csv")
    require([r["held_out"] for r in tests] == list(counts), "Check omitted batches")
    shortfalls = []
    for row in tests:
        key = row["held_out"]
        total, groups, slots, layout = choice(key)
        needed = demand(counts[key], layout)
        missing = sum(max(0, v - c) for v, c in zip(needed, slots))
        require(total == int(row["slots_total"]) and groups == row["queues"]
                and slots == list(map(int, row["slots"].split("|")))
                and needed == list(map(int, row["held_out_loads"].split("|")))
                and total >= sum(needed) == int(row["held_out_total"])
                and missing == int(row["unserved"]), "Check omitted plan")
        if missing:
            shortfalls.append(missing)
        if key == "gpt-4.1-mini-2025-04-14_3":
            require((total, sum(needed), missing) == (193, 184, 8)
                    and (slots[1], needed[1]) == (64, 72), "Check exchange queue")
    require(shortfalls == [5, 1, 1, 4, 8], "Check shortages")
    return ("Planning with 15 simulated batches left 8 of 184 requests without a review slot "
            "despite 193 slots. One team faced 72 requests with 64 slots. A plan for all "
            "16 batches needed 197 slots with at most two action types per team and payment separate.")


CHECKS = {fn.__name__: fn for fn in (
    handoff, listing, retest, delivery, previews, digits, vendors, retail,
    scores, fallback, pilot, workload, tools, match, upgrade, sales, valuation, queues,
    repeats, extra, context, stress, teams)}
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
 'banking': 'casanueva2020banking',
 'repeats': 'Samadi2026RepeatReview',
 'extra': 'Samadi2026ExtraReviews',
 'context': 'Samadi2026OrderContext',
 'stress': 'Samadi2026ReviewStress',
 'teams': 'Samadi2026ReviewTeams'}
CREDITS = {'retail': ['Chen2015OnlineRetail'],
 'scores': ['DocuBench2026'],
 'fallback': ['DocuBench2026'],
 'workload': ['Barres2025Tau'],
 'tools': ['Barres2025Tau'],
 'sales': ['yeh2018realestate'],
 'valuation': ['yeh2018realestate'],
 'queues': ['yeh2018realestate', 'casanueva2020banking'],
 'repeats': ['Barres2025Tau'],
 'extra': ['yeh2018realestate'],
 'context': ['Barres2025Tau'],
 'stress': ['Barres2025Tau'],
 'teams': ['Barres2025Tau']}
HASHES = {'works.csl.json': '19770be095fffdb9dc60e97daa282b741cac724c8bd0d1b0d9a4eba336e965a6',
 'works.bib': '83887925755e682c04fad372305270f4600c9d5620363189edcc4278ae553a8d',
 'works.ris': '83522839fe9341047bf4d83e1a09131d645512e9361ebe78364f68c46662cd15',
 'evidence.csv': '3c8f48321fb05022600edfdcdbe15bfec2d9e739a61679752641bff8772be46e'}


def verify_inputs(chosen, refs, example):
    evidence = table("references/evidence.csv")
    require(len(evidence) == len({row["path"] for row in evidence}) == 42 and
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
    parser.add_argument("--number", help="Find one exact figure in the checked summaries")
    args = parser.parse_args()
    if args.number is not None:
        try:
            number = normal_number(args.number)
        except ValueError as error:
            parser.error(str(error))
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
        if args.number is not None and number not in numbers(values[KEYS[key]]):
            del values[KEYS[key]]
            continue
        wanted.add(KEYS[key])
        credits = CREDITS.get(key, [])
        if args.example:
            credits = [KEYS["yeh" if args.example == "property" else "banking"]]
        if key == "queues" and args.number is not None and not args.example:
            matches = [ex for ex in ("property", "support") if number in numbers(queues(ex))]
            if len(matches) == 1:
                values[KEYS[key]] = queues(matches[0])
                credits = [KEYS["yeh" if matches[0] == "property" else "banking"]]
        wanted.update(credits)
    if args.number is not None:
        if not values:
            parser.error("No match in the checked summaries")
        if len(values) > 1 and args.format != "text":
            options = ", ".join(k for k in chosen if KEYS[k] in values)
            parser.error("Several findings match. Choose one with --only from " + options)
    selection = [r for r in refs if r["id"] in wanted]
    if args.format == "text":
        for r in selection:
            if args.number is not None and r["id"] in values:
                key = next(k for k in chosen if KEYS[k] == r["id"])
                print("--only " + key)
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
