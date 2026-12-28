"""Record assignments before delivery, then compare without reopening the source folder.
Only use with stable, staged, private local folders. Python 3.9+ standard library.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from check_files import DIGEST, compare, location, scan

LIMIT = 8 * 1024 * 1024
FORMAT = "listing-copies-v1"


def separate(folder, path):
    folder, path = Path(folder), Path(path)
    if path.is_symlink() or folder.resolve() in path.resolve().parents:
        raise ValueError("Keep the reference file separate from the selected folder and avoid links.")
    return path


def encode(pairs):
    return (json.dumps([FORMAT, sorted(pairs)], ensure_ascii=True,
                       separators=(",", ":")) + "\n").encode("ascii")


def freeze(trusted, target):
    """One row per copy. Never store a filename or write over an existing file."""
    path = separate(trusted, target)
    rows, skipped = scan(trusted)
    data = encode([(key, h) for key, _, h in rows])
    if len(data) > LIMIT:
        raise ValueError("Register over 8 MiB. Use the two-folder checker.")
    with open(path, "xb", opener=private_open) as out:
        out.write(data)
    return dict(copies=len(rows), ignored_ds_store=skipped, reference_sha256=sha256(data).hexdigest())


def private_open(name, flags):
    return os.open(name, flags, 0o600)


def read_reference(path, expected):
    if not isinstance(expected, str) or not DIGEST.fullmatch(expected) or not path.is_file():
        raise ValueError("Provide the original reference file and saved SHA-256.")
    with path.open("rb") as src:
        data = src.read(LIMIT + 1)
    if len(data) > LIMIT or sha256(data).hexdigest() != expected:
        raise ValueError("Reference differs from the saved copy or exceeds 8 MiB. Stop and verify it.")
    try:
        version, pairs = json.loads(data.decode("ascii"))
        if version != FORMAT or not isinstance(pairs, list) or not pairs:
            raise ValueError()
        rows = []
        for i, pair in enumerate(pairs):
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError()
            key, digest = pair
            name = "copy-" + str(i)
            location(key, name)
            if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
                raise ValueError()
            rows.append((key, name, digest))
        if data != encode(pairs):
            raise ValueError()
        return rows
    except (ValueError, TypeError, RecursionError):
        raise ValueError("Invalid reference. Recover the original saved copy.") from None


def check(target, expected, delivered):
    """Validate the saved reference before reading a delivery. Omit file names."""
    trusted = read_reference(separate(delivered, target), expected)
    batch, skipped = scan(delivered)
    result = compare(trusted, batch)
    for issue in result["issues"]:
        del issue["source"], issue["delivery"]
    return dict(result, delivery_ignored_ds_store=skipped, reference_sha256=expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    save = commands.add_parser("freeze", help="Save a new reference outside the approved folder.")
    save.add_argument("trusted")
    save.add_argument("target")
    run = commands.add_parser("check", help="Use a separately retained SHA-256 and a delivery.")
    run.add_argument("target")
    run.add_argument("expected", help="reference_sha256 printed by freeze")
    run.add_argument("delivered")
    args = parser.parse_args()
    try:
        if args.action == "freeze":
            result = freeze(args.trusted, args.target)
        else:
            result = check(args.target, args.expected, args.delivered)
    except (OSError, ValueError, RuntimeError) as err:
        print(str(err) if isinstance(err, ValueError) else "Cannot read or create a file. Check paths and permissions.",
              file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result.get("assignments_equal", True) else 1


if __name__ == "__main__":
    sys.exit(main())
