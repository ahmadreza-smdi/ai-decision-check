"""Reconstruct examples from the original local handoff-test.zip download."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

SOURCE = "c147fd95d026a222623531afb76877d60c7f85180bc3ec9cb8be9ced65c3f6dd"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def extract(path):
    raw = Path(path).read_bytes()
    if digest(raw) != SOURCE:
        raise ValueError("expected the handoff-test.zip edition listed in the README")
    with ZipFile(io.BytesIO(raw)) as archive:
        for lang in ("en", "fa", "ar"):
            def read(name):
                return archive.read("Samadi-Handoff-Test/" + name).decode("utf-8-sig")
            prompts = [json.loads(line) for line in read(f"prompts/{lang}.jsonl").splitlines()]
            lookup = {q["id"]: q["prompt"] for q in prompts}
            keys = list(csv.DictReader(io.StringIO(read(f"answer-keys/{lang}.csv"))))
            if len(prompts) != 24 or len(lookup) != 24 or len(keys) != 24:
                raise ValueError("unexpected study size")
            cases = {}
            for row in keys:
                prompt = lookup[row["id"]]
                if digest(prompt.encode()) != row["prompt_sha256"]:
                    raise ValueError("changed prompt")
                code = row["job"] + "-" + row["history"]
                case = cases.setdefault(code, {"target": row["full_decision"]})
                if case["target"] != row["full_decision"] or row["view"] in case:
                    raise ValueError("inconsistent key")
                case[row["view"]] = prompt
            def replace_blank(case):
                head, body, question = case["note"].split("\n\n")
                fourth = case["full"].split("\n\n")[1].split("\n")[3]
                if not fourth.startswith("M4") or not ("Q82" in fourth or "Q83" in fourth):
                    raise ValueError("expected quote instruction")
                return head + "\n\n" + fourth + "\n" + body.split("\n", 1)[1] + "\n\n" + question

            for k, case in cases.items():
                case["repair"] = replace_blank(case) if k.startswith("Q82-") else case["note"]
                case["id"] = case["recent"] + "\nID " + k
            for a, b in (("recent", "note"), ("note", "full"),
                         ("note", "repair"), ("recent", "id")):
                lines = [[k, v["target"], v[a], v[b]] for k, v in cases.items()]
                yield f"{a}-{b}.{lang}.jsonl", "".join(
                    json.dumps(line, ensure_ascii=False) + "\n" for line in lines)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 from_study.py handoff-test.zip NEW_DIRECTORY")
    out = Path(sys.argv[2])
    files = list(extract(sys.argv[1]))
    out.mkdir()
    for name, contents in files:
        (out / name).write_bytes(contents.encode())
