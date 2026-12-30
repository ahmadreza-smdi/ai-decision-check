"""Run with python -m unittest inside the extracted folder."""
from contextlib import redirect_stdout
import csv
import io
import json
import unittest

import context_audit as audit


def event(pos, code="A", items="x", action="read", trial="1", slot=None):
    if slot is None:
        slot = 0 if action == "read" else 1
    return dict(zip(audit.FIELDS, ["agent", trial, "T001", "0", str(pos),
                                  str(slot), action, code, items], strict=True))


def request(pos, **kwargs):
    return event(pos, action="return", **kwargs)


def tool(i, code):
    return {"role": "tool", "id": i, "error": False, "content": json.dumps(
        {"order_id": code, "items": [{"item_id": "x"}]})}


def ask(i, code):
    return {"id": i, "name": audit.LOOKUP, "arguments": {"order_id": code},
            "requestor": "assistant"}


class Check(unittest.TestCase):
    def one(self, *rows):
        result, = audit.evaluate(rows)
        return tuple(result[m + "_covered"] for m in audit.MODES)

    def test_no_lookup(self):
        self.assertEqual(self.one(request(1)), (0, 0, 0))

    def test_cannot_use_the_future(self):
        self.assertEqual(self.one(request(1), event(2)), (0, 0, 0))

    def test_trial_isolation(self):
        self.assertEqual(self.one(event(1), request(2, trial="2")), (0, 0, 0))

    def test_quantity_matters(self):
        self.assertEqual(self.one(event(1), request(2, items="x x")), (0, 0, 0))
        self.assertEqual(self.one(event(1, items="x x"), request(2, items="x x")), (1, 1, 1))

    def test_empty_request(self):
        self.assertEqual(self.one(event(1), request(2, items="")), (0, 0, 0))

    def test_one_record_must_cover_all_items(self):
        self.assertEqual(self.one(event(1), event(2, items="y"),
                                  request(3, items="x y")), (0, 0, 0))

    def test_latest_match_can_lose_to_three(self):
        self.assertEqual(self.one(event(1), event(2, items="z"), request(3)), (0, 1, 0))

    def test_wrong_order(self):
        self.assertEqual(self.one(event(1, code="B"), request(2)), (0, 0, 0))

    def test_fourth_back(self):
        self.assertEqual(self.one(event(1), event(2, code="B"), event(3, code="C"),
                                  event(4, code="D"), request(5)), (0, 0, 1))

    def test_parallel_calls(self):
        rows = [event(1), request(2), request(2, code="B", slot=2)]
        self.assertEqual([r["matched_covered"] for r in audit.evaluate(rows)], [1, 0])

    def test_chronology(self):
        for bad in ([event(2), request(1)], [event(1), request(1)], [request(2), request(2)]):
            with self.assertRaises(ValueError):
                list(audit.evaluate(bad))

    def test_failed_lookup_and_unrelated_reply(self):
        request0 = {"role": "assistant", "tool_calls": [ask("r", "A")]}
        self.assertEqual(list(audit.encode([request0, tool("r", "A") | {"error": True},
                                            tool("s", "A")])), [])

    def test_replies_can_arrive_in_reverse_order(self):
        pair = {"role": "assistant", "tool_calls": [ask("a", "A"), ask("b", "B")]}
        rows = list(audit.encode([pair, tool("b", "B"), tool("a", "A")]))
        self.assertEqual(rows, [[2, 0, "read", "O1", "I1"], [3, 0, "read", "O2", "I1"]])

    def test_reject_wrong_order_reply(self):
        req = {"role": "assistant", "tool_calls": [ask("r", "A")]}
        with self.assertRaises(ValueError):
            list(audit.encode([req, tool("r", "B")]))

    def test_reject_duplicate_call(self):
        req = {"role": "assistant", "tool_calls": [ask("r", "A")] * 2}
        with self.assertRaises(ValueError):
            list(audit.encode([req]))

    def test_no_replacement_or_other_fields(self):
        call = {"name": "exchange_delivered_order_items", "requestor": "assistant",
                "arguments": {"order_id": "example order", "item_ids": ["one", "one"],
                              "new_item_ids": ["new"], "payment_method_id": "sample"}, "id": "p"}
        result = list(audit.encode([{"role": "assistant", "tool_calls": [call]}]))
        self.assertEqual(result, [[1, 1, "exchange", "O1", "I1 I1"]])

    def test_all_tables(self):
        with redirect_stdout(io.StringIO()) as output:
            audit.verify()
        self.assertIn('matched 495 / 495 records sent 495', output.getvalue())

    def test_exceptions(self):
        with (audit.ROOT / "proposals.csv").open(encoding="utf-8") as f:
            cases = list(csv.DictReader(f))
        self.assertEqual(len(cases), 1987)
        misses = [r for r in cases if r["matched_covered"] == "0"]
        self.assertEqual(len(misses), 14)
        self.assertEqual(sum(r["matched_order"] == "0" for r in misses), 2)
        self.assertEqual(sum(not r["items"] for r in misses), 1)
        self.assertEqual(sum(r["pass"] == "1" for r in misses), 6)


if __name__ == "__main__":
    unittest.main()
