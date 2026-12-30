"""Replay a simulated review queue. Python 3.10+, no network or dependencies."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parent
LOOKUP = "get_order_details"
ACTIONS = {"modify_pending_order_items": "items",
           "return_delivered_order_items": "return",
           "exchange_delivered_order_items": "exchange"}
KEY = ["agent", "trial", "case", "pass"]
FIELDS = KEY + ["message", "slot", "kind", "order", "items"]
MODES = ("latest", "three", "matched")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def alias(mapping, value, prefix):
    require(isinstance(value, str) and value.strip(), "Expected an identifier")
    return mapping.setdefault(value, prefix + str(len(mapping) + 1))


def encode(messages):
    """Emit only successful order reads and proposed item changes, in stored order."""
    known, pending, orders, items = set(), {}, {}, {}
    for i, message in enumerate(messages, 1):
        role = message["role"]
        if role == "assistant":
            for j, call in enumerate(message.get("tool_calls") or (), 1):
                key = call["id"]
                require(key and key not in known, "Check duplicate call ID")
                known.add(key)
                kind, args = call["name"], call["arguments"]
                if kind not in ACTIONS and kind != LOOKUP:
                    continue
                require(call["requestor"] == "assistant", "Check requesting party")
                if kind == LOOKUP:
                    pending[key] = args["order_id"]
                    continue
                require(isinstance(args["item_ids"], list), "Check requested items")
                yield [i, j, ACTIONS[kind], alias(orders, args["order_id"], "O"),
                       " ".join(alias(items, s, "I") for s in args["item_ids"])]
        elif role == "tool" and message["id"] in pending:
            order = pending.pop(message["id"])
            if message["error"]:
                continue
            require(message["error"] is False, "Unknown result status")
            result = json.loads(message["content"])
            require(result["order_id"] == order, "Response order ID differs")
            yield [i, 0, "read", alias(orders, order, "O"),
                   " ".join(alias(items, r["item_id"], "I") for r in result["items"])]


def rebuild(folder):
    sources = json.loads((ROOT / "sources.json").read_bytes())
    require(len(sources) == 4, "Expected four archive files")
    for src in sources:
        name = src["file"]
        require(Path(name).name == name, "Expected a filename")
        raw = (folder / name).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == src["sha256"], "Unexpected trace")
        data = json.loads(raw)
        agent = data["info"]["agent_info"]["llm"]
        require(name.startswith(agent + "_"), "Unexpected configuration")
        seen = set()
        for run in sorted(data["simulations"], key=lambda r: (r["trial"], int(r["task_id"]))):
            trial, task = run["trial"] + 1, int(run["task_id"]) + 1
            require((trial, task) not in seen and 1 <= trial <= 4 and 1 <= task <= 114,
                    "Unexpected run key")
            seen.add((trial, task))
            score = run["reward_info"]["reward"]
            require(score in (0, 1), "Expected binary score")
            for row in encode(run["messages"]):
                yield dict(zip(FIELDS, map(str, [agent, trial, f"T{task:03}", int(score), *row]),
                               strict=True))
        require(len(seen) == 456, "Incomplete archive")


def covers(record, proposal):
    wanted = proposal["items"].split()
    return bool(wanted) and record["order"] == proposal["order"] and (
        Counter(wanted) <= Counter(record["items"].split()))


def evaluate(events):
    lookups, positions, scores = defaultdict(list), {}, {}
    for row in events:
        key = tuple(row[k] for k in KEY[:3])
        pos = int(row["message"]), int(row["slot"])
        require(row["pass"] == scores.setdefault(key, row["pass"]), "Run score changed")
        require(pos[0] > 0 and pos > positions.get(key, (0, 0)), "Check event order")
        require(row["order"] and row["kind"] in {"read", *ACTIONS.values()}, "Unknown event")
        positions[key] = pos
        history = lookups[key]
        if row["kind"] == "read":
            require(pos[1] == 0, "A read must be a tool reply")
            history.append(row)
            continue
        require(pos[1] > 0 and (not history or int(history[-1]["message"]) < pos[0]),
                "A proposal must follow earlier replies")
        depth = next((i for i, r in enumerate(reversed(history), 1)
                      if r["order"] == row["order"]), 0)
        chosen = (history[-1:], history[-3:], [history[-depth]] if depth else [])
        details = dict(row, prior=len(history), depth=depth)
        for label, records in zip(MODES, chosen, strict=True):
            details[label + "_sent"] = len(records)
            details[label + "_order"] = int(any(r["order"] == row["order"] for r in records))
            details[label + "_covered"] = int(any(covers(r, row) for r in records))
        yield details


def totals(calls):
    for agent in sorted({r["agent"] for r in calls}):
        rows = [r for r in calls if r["agent"] == agent]
        for group in ("all", "pass", "fail", "items", "return", "exchange"):
            selected = [r for r in rows if group == "all" or group == r["kind"]
                        or group == ("pass" if r["pass"] == "1" else "fail")]
            for mode in MODES:
                v = [r[mode + "_covered"] for r in selected]
                yield dict(agent=agent, group=group, rule=mode, proposals=len(v),
                           sent=sum(r[mode + "_sent"] for r in selected),
                           order=sum(r[mode + "_order"] for r in selected), covered=sum(v),
                           added=sum(a > r["latest_covered"] for a, r in zip(v, selected)),
                           lost=sum(a < r["latest_covered"] for a, r in zip(v, selected)))


def serialize(data):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return buf.getvalue().encode()


def verify(folder=None):
    raw = (ROOT / "events.csv").read_bytes()
    if folder is not None:
        require(raw == serialize(list(rebuild(folder))), "Different source events")
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    require(list(rows[0]) == FIELDS and serialize(rows) == raw, "Check event columns")
    results = list(evaluate(rows))
    table = list(totals(results))
    for name, entries in [("proposals.csv", results), ("summary.csv", table)]:
        require((ROOT / name).read_bytes() == serialize(entries), name + " differs")
    for row in table:
        if row["group"] == "all":
            print(row["agent"], row["rule"], row["covered"], "/", row["proposals"],
                  "records sent", row["sent"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--traces", type=Path, help="directory with the four original JSON files")
    verify(p.parse_args().traces)
