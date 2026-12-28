"""Supplementary check using a different reader, optimizer and tie calculation."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys
import zipfile

HERE = Path(__file__).resolve().parent


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


from lxml import etree
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata
import pandas as pd


def raw(path):
    check(
        sha256(path.read_bytes()).hexdigest()
        == "43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d",
        "Wrong UCI workbook",
    )
    z = zipfile.ZipFile(path)
    shared = [
        "".join(x.itertext()) for x in etree.fromstring(z.read("xl/sharedStrings.xml"))
    ]
    audit = Counter()
    items = []
    with z.open("xl/worksheets/sheet1.xml") as stream:
        for _, row in etree.iterparse(
            stream, events=("end",), tag="{*}row", no_network=True
        ):
            if row.get("r") == "1":
                continue
            cells = {x.get("r")[0]: (x.get("t"), x.findtext("{*}v")) for x in row}
            row.clear()
            while row.getprevious() is not None:
                del row.getparent()[0]
            id = cells.get("G", (None, None))[1]
            if not id:
                audit["missing_id"] += 1
                continue
            kind, x = cells["A"]
            invoice = shared[int(x)] if kind == "s" else x
            if not invoice or invoice.upper().startswith("C"):
                audit["cancelled_or_missing_invoice"] += 1
                continue
            qty = int(cells["D"][1])
            price = float(cells["F"][1])
            if qty <= 0:
                audit["nonpositive_or_missing_quantity"] += 1
                continue
            if price <= 0:
                audit["nonpositive_or_missing_price"] += 1
                continue
            audit["positive"] += 1
            items.append([int(id), int(float(cells["E"][1])), qty * price])
    check(
        dict(audit) == json.loads((HERE / "filters.json").read_text()), "Filters differ"
    )
    data = pd.DataFrame(items, columns=["buyer", "date", "spend"])
    data["date"] = pd.to_datetime(data["date"], unit="D", origin="1899-12-30")
    return data


def regression(train, n):
    x = np.log(1 + train[["r", "f", "m"]].to_numpy()[:, :n])
    m = x.mean(axis=0)
    s = x.std(axis=0)
    x = (x - m) / s
    y = train["label"].to_numpy().astype(int)

    def obj(b):
        scores = x @ b[1:] + b[0]
        loss = (np.logaddexp(0, scores) - scores * y).sum() + 0.5 * b[1:] @ b[1:]
        e = expit(scores) - y
        return loss, np.r_[e.sum(), x.T @ e + b[1:]]

    result = minimize(obj, np.zeros(n + 1), method="BFGS", jac=True, tol=1.0e-7)
    check(np.abs(result.jac).max() < 2e-5, result.message)

    def scores(frame):
        v = np.log(1 + frame[["r", "f", "m"]].to_numpy()[:, :n])
        return np.round((v - m) / s @ result.x[1:] + result.x[0], 10)

    return scores


def independently(path):
    d = raw(path)
    summaries = []
    instances = []
    for i, p in enumerate(pd.date_range("2011-02-24", periods=10, freq="28D")):
        begin = p - pd.Timedelta("84D")
        stop = p + pd.Timedelta("28D")
        sample = d.loc[d.date.between(begin, p, inclusive="left")].groupby("buyer")
        obs = sample.agg(
            last=("date", "max"), f=("date", "nunique"), m=("spend", "sum")
        )
        obs["r"] = (p - obs["last"]).dt.days
        obs["label"] = obs.index.isin(
            d.loc[d.date.between(p, stop, inclusive="left"), "buyer"]
        )
        instances.append(obs)
        summaries.append(
            dict(
                sample="train" if i < 6 else "test",
                history_start=str(begin.date()),
                first_day=str(p.date()),
                stop_exclusive=str(stop.date()),
                eligible=str(len(obs)),
                returned=str(obs.label.sum()),
                rate=f"{obs.label.mean():.6f}",
            )
        )
    check(summaries == rows(HERE / "periods.csv"), "Windows differ")
    train = pd.concat(instances[:6])
    models = {k: regression(train, i) for k, i in [("RF", 2), ("RFM", 3)]}
    comparisons = []
    ties = []
    nums = defaultdict(list)
    for i, frame in enumerate(instances[6:], 6):
        labels = frame.label.to_numpy().astype(int)
        col = {
            "recent": -frame.r.to_numpy(),
            "frequent": (frame.f * 100 - frame.r).to_numpy(),
            **{k: f(frame) for k, f in models.items()},
        }
        for slots in [50, 100, 200]:
            r = dict(first_day=summaries[i]["first_day"], slots=str(slots))
            prob = {}
            for which, score in col.items():
                first = rankdata(-score, method="min")
                last = rankdata(-score, method="max")
                w = np.clip((slots + 1 - first) / (1 + last - first), 0.0, 1.0)
                check(abs(w.sum() - slots) < 1e-8, "Invalid list size")
                prob[which] = w
                r[which] = w @ labels
                group = (first <= slots) & (last >= slots)
                left = slots - int((last < slots).sum())
                count = int(group.sum())
                hits = int(labels[group].sum())
                certain = int(labels[last < slots].sum())
                ties.append(
                    dict(
                        first_day=r["first_day"],
                        slots=slots,
                        ranker=which,
                        above_hits=certain,
                        boundary_size=count,
                        places=left,
                        returning_in_boundary=hits,
                        worst=certain + max(0, left - (count - hits)),
                        best=certain + min(left, hits),
                    )
                )
            r["RFM_minus_RF"] = r["RFM"] - r["RF"]
            r["shifted_weight"] = np.maximum(prob["RFM"] - prob["RF"], 0).sum()
            nums[slots].append(r)
            comparisons.append(
                {k: f"{v:.6f}" if not isinstance(v, str) else v for k, v in r.items()}
            )
    check(comparisons == rows(HERE / "results.csv"), "Results differ")
    for total in rows(HERE / "summary.csv"):
        series = nums[int(total["slots_per_period"])]
        for f in total:
            if f.startswith("slots"):
                continue
            check(total[f] == f"{sum(x[f] for x in series):.6f}", "Summary differs")
    check(
        [{k: str(v) for k, v in row.items()} for row in ties]
        == rows(HERE / "ties.csv"),
        "Boundary cases differ",
    )
    print("Filters, 10 windows, 12 comparisons, 3 summaries and 48 tie rows matched.")
    print("Eligible ID-periods:", len(pd.concat(instances[6:])))
    print("Distinct eligible IDs:", pd.concat(instances[6:]).index.nunique())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass the original UCI workbook path")
    independently(Path(sys.argv[1]))
