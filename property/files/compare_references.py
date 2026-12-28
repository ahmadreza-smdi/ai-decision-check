"""Replay both references on one untouched delivery and the four control cases.

Print a CSV. Use --verify to check the packaged data. Only temporary files are created.
"""
import csv
import io
from pathlib import Path
import sys
import tempfile

import register

ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / "examples"


def trials():
    with tempfile.TemporaryDirectory() as tmp:
        for folder, versions in [("trusted", ("swap", "rename", "copy", "edit", "missing")),
                                 ("swap", ("swap",))]:
            target = Path(tmp) / (folder + ".json")
            pin = register.freeze(SAMPLES / folder, target)["reference_sha256"]
            for version in versions:
                result = register.check(target, pin, SAMPLES / version)
                yield dict(reference=folder, delivery=version, copies=result["trusted"],
                           received=result["delivered"], retained=result["retained"],
                           missing=result["missing"], unexpected=result["unexpected"],
                           affected_ids=" ".join(sorted({i["id"] for i in result["issues"]})),
                           assignments_equal=result["assignments_equal"], reference_sha256=pin)


def table():
    data = list(trials())
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return out.getvalue()


def main():
    report = table()
    if sys.argv[1:] == ["--verify"]:
        if report != (ROOT / "References.csv").read_text(encoding="utf-8"):
            sys.exit("Reference results differ. Check the original files, including line endings.")
        print("All six comparisons match References.csv.")
    elif sys.argv[1:]:
        sys.exit("Use no arguments for CSV or --verify for a comparison.")
    else:
        sys.stdout.write(report)


if __name__ == "__main__":
    main()
