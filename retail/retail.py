"""Repeat purchase prediction with a fixed review budget. No customer data is written."""

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import io
import json

import numpy as np
from openpyxl import load_workbook

SOURCE = "43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d"
END = date(2011, 12, 1)
PERIOD = timedelta(days=28)
CUTOFFS = [END - i * PERIOD for i in range(10, 0, -1)]
TRAIN = 6
SLOTS = (50, 100, 200)
HERE = Path(__file__).resolve().parent


def classify(row):
    invoice, _, _, qty, when, price, buyer, _ = row
    if buyer is None or not str(buyer).strip():
        return "missing_id"
    if (
        invoice is None
        or not str(invoice).strip()
        or str(invoice).strip().lower().startswith("c")
    ):
        return "cancelled_or_missing_invoice"
    if qty is None or qty <= 0:
        return "nonpositive_or_missing_quantity"
    if price is None or price <= 0:
        return "nonpositive_or_missing_price"
    if not isinstance(when, datetime):
        raise ValueError("Invalid invoice date")
    return "positive"


def read_book(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError(
            "Expected the original Online Retail.xlsx from UCI dataset 352"
        )
    days = defaultdict(lambda: defaultdict(Decimal))
    audit = Counter()
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        rows = book.active.iter_rows(values_only=True)
        if tuple(next(rows)) != (
            "InvoiceNo",
            "StockCode",
            "Description",
            "Quantity",
            "InvoiceDate",
            "UnitPrice",
            "CustomerID",
            "Country",
        ):
            raise ValueError("Unexpected columns")
        for row in rows:
            reason = classify(row)
            audit[reason] += 1
            if reason == "positive":
                _, _, _, qty, when, price, buyer, _ = row
                days[buyer][when.date()] += Decimal(str(qty)) * Decimal(str(price))
    finally:
        book.close()
    if sum(audit.values()) != 541909:
        raise ValueError("Check record count")
    return days, dict(audit)


def snapshot(days, cutoff):
    start, stop = cutoff - 3 * PERIOD, cutoff + PERIOD
    features, labels = [], []
    for history in days.values():
        past = [d for d in history if start <= d < cutoff]
        if past:
            features.append(
                [
                    (cutoff - max(past)).days,
                    len(past),
                    float(sum(history[d] for d in past)),
                ]
            )
            labels.append(int(any(cutoff <= d < stop for d in history)))
    return np.asarray(features, dtype=float), np.asarray(labels, dtype=int)


def fit(x, y):
    """Newton updates on summed binary log loss with an L2 slope penalty."""
    z = np.log1p(x)
    mean, std = z.mean(0), z.std(0)
    if np.any(std <= 0) or len(np.unique(y)) != 2:
        raise ValueError("Need variation in the features and outcome")
    design = np.column_stack((np.ones(len(z)), (z - mean) / std))
    penalty = np.eye(design.shape[1])
    penalty[0, 0] = 0
    beta = np.zeros(design.shape[1])
    for _ in range(60):
        prob = 1 / (1 + np.exp(-(design @ beta)))
        grad = design.T @ (prob - y) + penalty @ beta
        if np.max(np.abs(grad)) < 1e-8:
            return mean, std, beta
        hessian = design.T @ ((prob * (1 - prob))[:, None] * design) + penalty
        beta -= np.linalg.solve(hessian, grad)
    raise ArithmeticError("Model did not converge")


def scores(model, x):
    mean, std, beta = model
    linear = beta[0] + (np.log1p(x) - mean) / std @ beta[1:]
    return [round(float(s), 10) for s in linear]


def weights(values, k):
    """Expected selection weight with a uniform draw within the boundary tie."""
    if not 0 < k <= len(values):
        raise ValueError("Out-of-range shortlist size")
    threshold = sorted(values, reverse=True)[k - 1]
    tied = values.count(threshold)
    available = k - sum(v > threshold for v in values)
    share = Fraction(available, tied)
    return [share if v == threshold else Fraction(int(v > threshold)) for v in values]


def points(ws, labels):
    return sum((w for w, y in zip(ws, labels, strict=True) if y), Fraction(0))


def moved(a, b):
    return sum((abs(x - y) for x, y in zip(a, b, strict=True)), Fraction(0)) / 2


def show(x):
    return f"{float(x):.6f}"


def csv_text(records):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue()


def evaluate(sets):
    if len(sets) != len(CUTOFFS):
        raise ValueError("Expected ten chronological samples")
    train_x = np.concatenate([x for x, y in sets[:TRAIN]])
    train_y = np.concatenate([y for x, y in sets[:TRAIN]])
    models = {n: fit(train_x[:, :n], train_y) for n in (2, 3)}
    periods, results, summary = [], [], []
    totals = {k: defaultdict(Fraction) for k in SLOTS}
    for i, (cut, (x, y)) in enumerate(zip(CUTOFFS, sets, strict=True)):
        periods.append(
            dict(
                sample="train" if i < TRAIN else "test",
                history_start=(cut - 3 * PERIOD).isoformat(),
                first_day=cut.isoformat(),
                stop_exclusive=(cut + PERIOD).isoformat(),
                eligible=len(x),
                returned=int(sum(y)),
                rate=show(np.mean(y)),
            )
        )
        if i < TRAIN:
            continue
        rankings = {
            "recent": [-int(r) for r in x[:, 0]],
            "frequent": [(int(f), -int(r)) for r, f, _ in x],
            "RF": scores(models[2], x[:, :2]),
            "RFM": scores(models[3], x),
        }
        for k in SLOTS:
            chosen = {name: weights(rank, k) for name, rank in rankings.items()}
            hits = {name: points(w, y) for name, w in chosen.items()}
            hits["RFM_minus_RF"] = hits["RFM"] - hits["RF"]
            hits["shifted_weight"] = moved(chosen["RF"], chosen["RFM"])
            for name, value in hits.items():
                totals[k][name] += value
            results.append(
                dict(
                    first_day=cut.isoformat(),
                    slots=k,
                    **{name: show(value) for name, value in hits.items()},
                )
            )
    for k in SLOTS:
        summary.append(
            dict(
                slots_per_period=k,
                slots_total=k * (len(sets) - TRAIN),
                **{name: show(v) for name, v in totals[k].items()},
            )
        )
    return {
        "periods.csv": csv_text(periods),
        "results.csv": csv_text(results),
        "summary.csv": csv_text(summary),
    }


def run(path):
    days, audit = read_book(path)
    outputs = evaluate([snapshot(days, c) for c in CUTOFFS])
    outputs["filters.json"] = json.dumps(audit, sort_keys=True, indent=2) + "\n"
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare aggregates with the published files",
    )
    args = parser.parse_args()
    for filename, text in run(args.workbook).items():
        if args.check:
            if text != (HERE / filename).read_text(encoding="utf-8"):
                raise SystemExit("Mismatch in " + filename)
            print("Matched", filename)
        else:
            print(filename)
            print(text, end="")
