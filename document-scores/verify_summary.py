"""Independent check from upstream summary.json, using Decimal and explicit omission."""
import csv
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

getcontext().prec = 50
ROOT = Path(__file__).parent
VERSION = "331841359b78541bf75c019c6b575fda7635ff2d77d87283dc668311f76668e5"


def table(name):
    with (ROOT/name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify(path):
    if not __debug__:
        raise RuntimeError("Run without -O so the checks are active.")
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == VERSION
    feed = json.loads(raw, parse_float=D, parse_int=D)
    fields = list(feed["aggregates"])
    summary = table("systems.csv")
    matrix = table("docubench.csv")
    cases = feed["per_doc"]
    bottom = matrix.pop()
    assert len(fields) == len(summary) == 10
    assert bottom.pop("doc_id") == "AGGREGATE"
    assert len(cases) == len(matrix) == len(set(r["doc_id"] for r in cases)) == 72
    for doc, row in zip(cases, matrix):
        assert doc["doc_id"] == row.pop("doc_id")
        assert set(row) == set(fields)
        assert all(doc[k] == D(row[k]) for k in fields)
    means = {k:sum(r[k] for r in cases) / len(cases) for k in fields}
    order = sorted(fields, key=means.get, reverse=True)
    for k, s in zip(order, summary):
        assert s["system"] == k and s["documents"] == "72"
        assert D(bottom[k]) == feed["aggregates"][k]
        assert abs(D(bottom[k])-means[k]) < D("1e-14")
        assert D(s["mean_pct"]) == round(100*means[k],6)
        assert int(s["zero"]) == sum(not row[k] for row in cases)
        for t in (90,95,99,100):
            assert int(s[f"at_{t}"]) == sum(row[k]*100 >= t for row in cases)

    def winner(x,y):
        return 0 if x == y else 1 if x > y else -1

    results = table("pairs.csv")
    assert len(results) == 180
    keyed = {(r["a"],r["b"],int(r["cutoff_pct"])):r for r in results}
    n = 0
    for t in [90,95,99,100]:
        winners = {k:{i for i,r in enumerate(cases) if 100*r[k]>=t} for k in order}
        for a,b in combinations(order,2):
            row = keyed[a,b,t]
            x,y = winners[a],winners[b]
            for field,value in zip(("both","a_only","b_only","neither"),
                                   [len(x&y),len(x-y),len(y-x),72-len(x|y)]):
                assert int(row[field]) == value
            assert int(row["mean_direction"]) == winner(means[a],means[b])
            assert int(row["count_direction"]) == winner(len(x),len(y))
            assert row["relationship"] == ("same" if len(x)>len(y) else "tie" if len(x)==len(y) else "opposite")
            votes = {"same":0, "tie":0, "opposite":0}
            for leave in range(72):
                kept = cases[:leave]+cases[leave+1:]
                by_score = winner(sum(r[a] for r in kept),sum(r[b] for r in kept))
                by_count = winner(len(x-{leave}),len(y-{leave}))
                votes[{0:"tie",1:"same",-1:"opposite"}[by_score*by_count]] += 1
                n += 1
            assert all(int(row["omit_one_"+k])==v for k,v in votes.items())
    print(f"Matched {len(cases)*len(fields)} scores, {len(summary)} means, {len(results)} pair rows and {n} omissions.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Pass the upstream results/summary.json path. See METHOD.md.")
    verify(sys.argv[1])
