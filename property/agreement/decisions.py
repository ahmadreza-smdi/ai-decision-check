"""Audit what an agreement rule would accept. Standard Python 3.10+ and local data only."""
import argparse
from collections import Counter
import csv
import hashlib
from itertools import product
import io
from pathlib import Path
from pairs import LANGUAGES, IDS, ORDER

ROOT=Path(__file__).resolve().parent
DIGEST='e0da459027dc117dee9b66e52c829c6efb235ab82c69cc97924f1ab5597d5812'
RULES={'roof':(0,), 'kitchen':(1,), 'roof+kitchen':(0,1),
       'balcony':(2,), 'bathroom':(3,), 'balcony+bathroom':(2,3),'all_four':(0,1,2,3)}

def choices(raw):
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('Different ranking file')
    items={}
    for row in csv.DictReader(io.StringIO(raw.decode())):
        dest, ties = int(row['top_id']), int(row['top_ties'])
        key = (row['language'],int(row['source']),row['subject'])
        if key in items or dest not in IDS or not 1<=ties<=900:
            raise ValueError('Duplicate or malformed top result')
        items[key]=dest if ties==1 else None
    if set(items)!=set(product(LANGUAGES,IDS,ORDER[:4])):
        raise ValueError('Incomplete table')
    return {(l,n):tuple(items[l,n,t] for t in ORDER[:4]) for l,n in product(LANGUAGES,IDS)}

def decide(sequence):
    if not sequence:
        raise ValueError('At least one suggestion is required')
    if None in sequence:
        return 'tie', None
    if len(set(sequence))!=1:
        return 'disagree', None
    return 'accept',sequence[0]

def rate(num,den):
    return '' if not den else f'{100*num/den:.2f}'

def apply(items):
    records,summary=[],[]
    for lang in LANGUAGES:
        for rule,indices in RULES.items():
            first=indices[0]
            counts=Counter()
            wrong=set()
            earliest=('','')
            for n in IDS:
                candidates=items[lang,n]
                action,choice=decide(tuple(candidates[i] for i in indices))
                grade=('right' if choice==n else 'wrong') if action=='accept' else action
                counts[grade]+=1
                if grade=='wrong':
                    if not wrong:
                        earliest=n,choice
                    wrong.add(choice)
                if choice is None:
                    counts['withheld']+=1
                    if candidates[first] is not None:
                        counts['lost_right' if candidates[first]==n else 'stopped_wrong']+=1
                records.append(dict(language=lang,rule=rule,source=n,
                                    decision=grade,destination=choice or '',
                                    first=ORDER[first],first_pick=candidates[first] or ''))
            total=counts['right']+counts['wrong']
            summary.append(dict(language=lang,rule=rule,cases=len(IDS),accepted=total,
                right=counts['right'],wrong=counts['wrong'],disagree=counts['disagree'],tie=counts['tie'],
                coverage_pct=rate(total,len(IDS)),wrong_among_accepted_pct=rate(counts['wrong'],total),
                distinct_wrong_destinations=len(wrong),first_wrong_source=earliest[0],
                first_wrong_destination=earliest[1],first_right_held=counts['lost_right'],
                first_wrong_held=counts['stopped_wrong']))
    return records,summary

def dump(rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    a=parser.parse_args()
    items=choices((ROOT/'rankings.csv').read_bytes())
    records,summary=apply(items)
    for name,data in [('decisions.csv',records),('agreement.csv',summary)]:
        path=ROOT/name
        if a.write:
            path.write_bytes(dump(data))
        if path.read_bytes()!=dump(data):
            raise SystemExit('Mismatch in '+name)
    print(dump(summary).decode())

if __name__=='__main__':
    main()
