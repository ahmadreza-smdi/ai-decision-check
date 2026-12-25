"""Produce a reference CSV from the saved rankings for a new local demonstration."""
import argparse
import csv
import json
from pathlib import Path
from labels import SCRIPTS, SUBJECTS
from study import data, UNIT
from trial import inputs, score


def write_reference(folder, vectors, output):
    import numpy as np
    settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    lang, subject, catalogue, variant, _ = settings
    codes, queries = inputs(*settings)
    a = data(vectors, lang)
    bank = a[2, SCRIPTS.index(catalogue)]
    order = {}
    for q in ("ascii", variant):
        source = a[SUBJECTS.index(subject), SCRIPTS.index(q)]
        similarity = np.rint((source @ bank.T) * UNIT).astype(np.int32)
        positions = np.argsort(-similarity, axis=1, kind="stable")
        values = np.take_along_axis(similarity, positions, axis=1)
        # Stable ID order resolves ties among distractors only. Never settle
        # a boundary tie involving the target for the reference comparison.
        if np.any((values[:, 9] == values[:, 10]) & (values[:, 9] == np.diag(similarity))):
            raise ValueError("The correct listing is tied across the cutoff.")
        order[q] = positions[:, :10] + 100
    with (folder / "return.csv").open(encoding="utf-8-sig", newline="") as f:
        template = list(csv.reader(f))
    rows = [template[0]]
    for request, (n, q, _) in queries.items():
        rows.append([request, "LIST", *(codes[int(x)] for x in order[q][n-100])])
    with output.open("x", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return score(folder, output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("vectors", type=Path)
    cli.add_argument("new_file", type=Path)
    args = cli.parse_args()
    print(json.dumps(write_reference(args.folder, args.vectors, args.new_file), indent=2))
