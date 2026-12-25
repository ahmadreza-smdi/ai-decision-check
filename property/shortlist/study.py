"""Score property retrieval using the local vectors. No network or model required."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import zipfile
from labels import LANGUAGES, SCRIPTS, SUBJECTS, IDS, label, texts

HERE = Path(__file__).resolve().parent
DEPTHS = (1, 5, 10, 20, 50, 100)
UNIT = 10_000_000
N = len(IDS)


def write_rows(p, rows):
    with p.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def data(folder, lang):
    import numpy as np
    desc = json.loads((folder / "runtime.json").read_text())["labels"][lang]
    with zipfile.ZipFile(folder / "vectors.zip") as z:
        raw = z.read(lang + ".f32")
    if hashlib.sha256(raw).hexdigest() != desc["data_sha256"]:
        raise ValueError("Vectors do not match the recorded run")
    if hashlib.sha256("\n".join(texts(lang)).encode()).hexdigest() != desc["text_sha256"]:
        raise ValueError("Labels do not match the recorded run")
    a = np.frombuffer(raw, dtype="<f4").reshape(3, 3, N, 384).astype(np.float64)
    if not np.allclose(np.linalg.norm(a, axis=-1), 1, rtol=0, atol=1e-6):
        raise ValueError("Invalid vectors")
    return a


def score(a, b):
    import numpy as np
    v = np.rint((a @ b.T) * UNIT).astype(np.int32)
    t = np.diag(v)[:, None]
    first = v.argmax(axis=1)
    best = v.max(axis=1)[:, None]
    return [dict(best_rank=int(i), worst_rank=int(j), correct_score=f"{s/UNIT:.7f}",
                 top_id=IDS[int(p)], top_score=f"{u/UNIT:.7f}", top_ties=int(k))
            for i, j, s, p, u, k in zip(1+(v > t).sum(axis=1), (v >= t).sum(axis=1),
                    t[:, 0], first, best[:, 0], (v == best).sum(axis=1))]


def outcome(r, depth):
    if int(r["best_rank"]) > depth:
        return "out"
    return "in" if int(r["worst_rank"]) <= depth else "tie"


def evaluate(folder, dest):
    dest.mkdir()
    rows, summary, pairs, examples = [], [], [], []
    for lang in LANGUAGES:
        a = data(folder, lang)
        for t, subject in enumerate(SUBJECTS[:2]):
            ref = None
            for c, catalogue in enumerate(SCRIPTS):
                before = None
                for q, query in enumerate(SCRIPTS):
                    fields = dict(language=lang, subject=subject, query=query, catalogue=catalogue)
                    results = score(a[t, q], a[2, c])
                    if q == 0:
                        before = results
                        if c == 0:
                            ref = results
                    for n, r in zip(IDS, results):
                        rows.append(dict(**fields, source=n, **r))
                        if n == 357:
                            examples.append(dict(**rows[-1], input_text=label(lang, subject, query, n),
                                  target_text=label(lang, "listing", catalogue, n),
                                  leader_text=label(lang, "listing", catalogue, r["top_id"])))
                    for d in DEPTHS:
                        counts = Counter(outcome(r, d) for r in results)
                        summary.append(dict(**fields, depth=d, inside=counts["in"], outside=counts["out"],
                                boundary=counts["tie"], both_ascii_inside=sum(outcome(r, d) == "in" for r in ref),
                                exact_id_first=N))
                    if q:
                        moves = Counter((outcome(x, 10), outcome(y, 10))
                                        for x, y in zip(before, results))
                        states = ("in", "out", "tie")
                        pairs.append(dict(**fields, **{x+"_to_"+y: moves[x, y]
                                             for x in states for y in states}))
    for path, table in (("ranks", rows), ("depths", summary),
                        ("from_ascii_10", pairs), ("case357", examples)):
        write_rows(dest / (path + ".csv"), table)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("vectors", type=Path, help="folder with runtime.json and vectors.zip")
    cmd.add_argument("output", type=Path, help="new directory")
    args = cmd.parse_args()
    evaluate(args.vectors, args.output)
