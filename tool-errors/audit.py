"""Offline audit for order-tool errors inside successful and unsuccessful runs."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
from collections import defaultdict, namedtuple

HERE = Path(__file__).resolve().parent
ACTIONS = {
    'cancel_pending_order': 'cancel',
    'exchange_delivered_order_items': 'exchange',
    'return_delivered_order_items': 'return',
    'modify_pending_order_address': 'address',
    'modify_pending_order_items': 'items',
    'modify_pending_order_payment': 'payment',
}
IGNORED = {'get_order_details', 'get_product_details', 'get_user_details', 'get_item_details',
           'find_user_id_by_email', 'find_user_id_by_name_zip', 'modify_user_address',
           'list_all_product_types', 'transfer_to_human_agents', 'calculate', 'think'}
FIELDS = ['agent', 'trial', 'case', 'pass', 'events']
Event = namedtuple('Event', 'sent reply order action group error')
METRICS = ['runs', 'with_requests', 'with_errors', 'requests', 'errors',
           'later_unflagged', 'identical_arguments']
AGENTS = ['claude-3-7-sonnet-20250219', 'gpt-4.1-2025-04-14', 'gpt-4.1-mini-2025-04-14',
          'o4-mini-2025-04-16']


def encode(messages):
    """Match by call ID inside a run. Keep only ordinal labels and positions."""
    calls, replies, orders, groups = {}, {}, {}, {}
    for position, m in enumerate(messages, 1):
        if m['role'] == 'assistant':
            for c in m.get('tool_calls') or []:
                key = c['id']
                if not key or key in calls or c['requestor'] != 'assistant':
                    raise ValueError('Missing or repeated call ID, or unexpected requester')
                if c['name'] not in ACTIONS and c['name'] not in IGNORED:
                    raise ValueError('Unclassified tool')
                calls[key] = (position, c)
        if m['role'] == 'tool':
            key = m['id']
            if key not in calls or key in replies or m['requestor'] != 'assistant':
                raise ValueError('Unmatched or duplicate reply')
            if type(m['error']) is not bool:
                raise ValueError('Expected a Boolean error flag')
            replies[key] = (position, int(m['error']))
    codes = []
    for key, (sent, c) in calls.items():
        if c['name'] in IGNORED:
            continue
        if key not in replies:
            raise ValueError('Missing reply to an order request')
        reply, error = replies[key]
        order_id = c['arguments'].get('order_id')
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError('Missing order identifier')
        action = ACTIONS[c['name']]
        order = orders.setdefault(order_id, len(orders) + 1)
        signature = (action, json.dumps(c['arguments'], sort_keys=True))
        group = groups.setdefault(signature, len(groups) + 1)
        codes.append(f'{sent}:{reply}:{order}.{action}:{group}:{error}')
    return '|'.join(codes)


def parse(text):
    """Parse one row's event sequence. Equal send positions allow parallel calls."""
    events, sends, replies, groups, orders = [], set(), set(), {}, set()
    for part in text.split('|') if text else []:
        match = re.fullmatch(r'([1-9][0-9]{0,5}):([1-9][0-9]{0,5}):([1-9][0-9]{0,5})\.([a-z]+):([1-9][0-9]{0,5}):([01])', part)
        if not match:
            raise ValueError('Invalid event code')
        a, b, o, action, g, e = match.groups()
        sent, reply, order, group = map(int, [a, b, o, g])
        if action not in ACTIONS.values() or sent >= reply or reply in replies:
            raise ValueError('Unexpected action or reply position')
        if events and events[-1].sent > sent:
            raise ValueError('Requests must be in send order')
        if order not in orders and order != len(orders) + 1:
            raise ValueError('Number orders from 1 by first appearance')
        if group not in groups and group != len(groups) + 1:
            raise ValueError('Number argument groups from 1 by first appearance')
        if groups.setdefault(group, (order, action)) != (order, action):
            raise ValueError('Conflicting argument group')
        sends.add(sent)
        replies.add(reply)
        orders.add(order)
        events.append(Event(sent, reply, order, action, group, int(e)))
    if sends & replies:
        raise ValueError('One position cannot be both request and reply')
    return events


def measure(events):
    """Count flagged replies once each even if several later calls qualify."""
    errors = [e for e in events if e.error]
    # The last unflagged send per key suffices to test existence after a reply.
    last, exact = {}, {}
    for e in events:
        if not e.error:
            last[e.order, e.action] = e.sent
            exact[e.group] = e.sent
    later = sum(last.get((e.order, e.action), 0) > e.reply for e in errors)
    same = sum(exact.get(e.group, 0) > e.reply for e in errors)
    return (1, int(bool(events)), int(bool(errors)), len(events), len(errors), later, same)


def validate(rows, full=False):
    if not rows:
        raise ValueError('No runs')
    seen = set()
    for i, row in enumerate(rows, 2):
        if set(row) != set(FIELDS) or None in row.values():
            raise ValueError(f'Bad fields in record {i}')
        key = (row['agent'], row['trial'], row['case'])
        if key in seen:
            raise ValueError(f'Duplicate run in record {i}')
        seen.add(key)
        if (row['pass'] not in ('0', '1') or key[0].lower() == 'all'
                or not re.fullmatch('[1-9][0-9]{0,4}', key[1])
                or any(not re.fullmatch('[A-Za-z][A-Za-z0-9_.-]{0,47}', s) for s in key[::2])):
            raise ValueError(f'Invalid ID or score in record {i}')
        parse(row['events'])
    if full and seen != {(a, str(t), f'T{k:03d}') for a in AGENTS for t in range(1, 5)
                         for k in range(1, 115)}:
        raise ValueError('Missing or unexpected archived runs')


def read(raw, full=False):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError('Expected ' + ','.join(FIELDS))
    rows = list(reader)
    validate(rows, full)
    return rows


def rebuild(directory):
    sources = json.loads((HERE / 'sources.json').read_bytes())
    rows = []
    for agent, item in zip(AGENTS, sources, strict=True):
        name = item['file']
        if Path(name).name != name or not name.startswith(agent + '_'):
            raise ValueError('Unexpected archive name')
        raw = (directory / name).read_bytes()
        if len(raw) != item['bytes'] or hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise ValueError('Archive differs from the pinned input')
        for s in json.loads(raw)['simulations']:
            score = s['reward_info']['reward']
            if score not in (0, 1):
                raise ValueError('Expected binary reward')
            rows.append({'agent': agent, 'trial': str(s['trial'] + 1),
                         'case': f"T{1 + int(s['task_id']):03d}", 'pass': str(int(score)),
                         'events': encode(s['messages'])})
    validate(rows, full=True)
    return sorted(rows, key=lambda x: (x['agent'], x['trial'], x['case']))


def summary(rows):
    groups = defaultdict(lambda: [0] * len(METRICS))
    for row in rows:
        metrics = measure(parse(row['events']))
        for agent in ('all', row['agent']):
            for trial in ('all', row['trial']):
                for result in ('all', 'pass' if row['pass'] == '1' else 'fail'):
                    key = (agent, trial, result)
                    groups[key] = [a + b for a, b in zip(groups[key], metrics, strict=True)]
    return [dict(zip(['agent', 'trial', 'result'] + METRICS, [*key, *values], strict=True))
            for key, values in groups.items()]


def dump(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--archive', type=Path, help='Rebuild coded runs from four original JSON files')
    source.add_argument('--input', type=Path, help='Audit a separate CSV in the same format')
    args = parser.parse_args()
    try:
        if args.archive:
            data = rebuild(args.archive)
        else:
            data = summary(read((args.input or HERE / 'runs.csv').read_bytes(), args.input is None))
        sys.stdout.buffer.write(dump(data))
    except (OSError, ValueError, csv.Error, KeyError) as error:
        parser.error(str(error))
