"""Recount review units from τ²-bench retail traces or anonymized CSVs (Python 3.10+)."""
import argparse
import csv
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
ACTIONS = {
    'cancel_pending_order': 'cancel',
    'exchange_delivered_order_items': 'exchange',
    'return_delivered_order_items': 'return',
    'modify_pending_order_address': 'address',
    'modify_pending_order_items': 'items',
    'modify_pending_order_payment': 'payment',
}
OTHER = {'get_order_details', 'get_product_details', 'get_user_details', 'get_item_details',
         'find_user_id_by_email', 'find_user_id_by_name_zip', 'modify_user_address',
         'list_all_product_types', 'transfer_to_human_agents', 'calculate', 'think'}
AGENTS = ['claude-3-7-sonnet-20250219', 'gpt-4.1-2025-04-14', 'gpt-4.1-mini-2025-04-14',
          'o4-mini-2025-04-16']
COLS = ['agent', 'trial', 'case', 'pass', 'requests']


def encode(messages):
    """Replace each distinct literal order identifier with a local ordinal per run."""
    orders, events, ids = {}, [], set()
    for message in messages:
        if message['role'] != 'assistant':
            continue
        for call in message.get('tool_calls') or []:
            kind = call['name']
            if kind in OTHER:
                continue
            if kind not in ACTIONS:
                raise ValueError('Unclassified tool')
            if call['id'] in ids or call['requestor'] != 'assistant':
                raise ValueError('Review call ID or sender')
            ids.add(call['id'])
            key = call['arguments'].get('order_id')
            if not isinstance(key, str) or not key.strip():
                raise ValueError('Order identifier missing')
            code = orders.setdefault(key, len(orders) + 1)
            events.append(f'{code}.{ACTIONS[kind]}')
    return '|'.join(events)


def rebuild(folder):
    sources = json.loads((ROOT / 'sources.json').read_bytes())
    if len(sources) != 4:
        raise ValueError('Expected four files')
    result = []
    for expected, src in zip(AGENTS, sources, strict=True):
        if Path(src['file']).name != src['file'] or not src['file'].startswith(expected + '_'):
            raise ValueError('Unexpected source name')
        raw = (folder / src['file']).read_bytes()
        if len(raw) != src['bytes'] or hashlib.sha256(raw).hexdigest() != src['sha256']:
            raise ValueError('Expected the pinned retail file')
        data = json.loads(raw)
        if data['info']['agent_info']['llm'] != expected:
            raise ValueError('Unexpected agent')
        for s in sorted(data['simulations'], key=lambda x: (x['trial'], int(x['task_id']))):
            reward = s['reward_info']['reward']
            if reward not in (0, 1):
                raise ValueError('Expected a binary benchmark score')
            result.append(dict(zip(COLS, [expected, str(s['trial'] + 1),
                                         f"T{int(s['task_id'])+1:03d}", str(int(reward)),
                                         encode(s['messages'])], strict=True)))
    validate(result, True)
    return result


def read(raw, strict=False):
    data = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if data.fieldnames != COLS:
        raise ValueError('Expected ' + ','.join(COLS))
    rows = list(data)
    validate(rows, strict)
    return rows


def validate(rows, strict):
    seen = set()
    for i, row in enumerate(rows, 2):
        if set(row) != set(COLS) or None in row.values():
            raise ValueError(f'Bad fields in record {i}')
        key = row['agent'], row['trial'], row['case']
        if key in seen:
            raise ValueError(f'Duplicate run in record {i}')
        seen.add(key)
        if not (all(re.fullmatch(r'[a-zA-Z][a-zA-Z0-9._-]{0,47}', k) for k in key[::2])
                and re.fullmatch(r'[1-9][0-9]{0,4}', key[1]) and row['pass'] in ('0', '1')):
            raise ValueError(f'Invalid code or score in record {i}')
        codes = set()
        for event in row['requests'].split('|') if row['requests'] else []:
            n, _, action = event.partition('.')
            if not re.fullmatch(r'[1-9][0-9]{0,4}', n) or action not in ACTIONS.values():
                raise ValueError(f'Invalid request at record {i}')
            codes.add(int(n))
            if int(n) > len(codes):
                raise ValueError(f'Number orders by first appearance at record {i}')
    if not seen:
        raise ValueError('No runs supplied')
    if strict and seen != {(agent, str(t), f'T{q:03d}') for agent in AGENTS
                           for t in range(1, 5) for q in range(1, 115)}:
        raise ValueError('Expected complete archived task sets')


def totals(rows):
    calls = [r['requests'].split('|') if r['requests'] else [] for r in rows]
    kinds = Counter(e.partition('.')[2] for events in calls for e in events)
    return dict(runs=len(rows), active=sum(bool(v) for v in calls),
                orders=sum(len({e.partition('.')[0] for e in v}) for v in calls),
                order_actions=sum(len(set(v)) for v in calls),
                requests=sum(map(len, calls)), **{k: kinds[k] for k in ACTIONS.values()})


def summary(rows):
    for agent in sorted({r['agent'] for r in rows}):
        group = [r for r in rows if r['agent'] == agent]
        for trial in ['all', *sorted({r['trial'] for r in group}, key=int)]:
            runs = [r for r in group if trial == 'all' or r['trial'] == trial]
            for label, score in [('all', None), ('pass', '1'), ('fail', '0')]:
                use = [r for r in runs if score is None or r['pass'] == score]
                yield dict(agent=agent, trial=trial, result=label, **totals(use))


def render(rows):
    rows = list(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--archive', type=Path, help='Local directory containing the four original files')
    source.add_argument('--input', type=Path, help='Your own anonymized run CSV')
    args = parser.parse_args()
    try:
        if args.archive:
            rows = rebuild(args.archive)
        else:
            runs = read((args.input or ROOT / 'runs.csv').read_bytes(), args.input is None)
            rows = summary(runs)
        sys.stdout.buffer.write(render(rows).encode('utf-8'))
    except (OSError, KeyError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
