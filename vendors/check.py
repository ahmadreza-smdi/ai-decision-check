"""Ahmadreza Samadi • Twelve decisions v1.0 • Offline. Python 3.10+."""
import csv
from collections import Counter
import itertools
import json
from pathlib import Path
import sys

# ID, task, decisive record, second record. Both quantities are totals unless marked otherwise.
CASES = (
    ('K37','F','unsigned',6),
    ('B54','H',24,23),
    ('S83','M',403,403),
    ('D75','M',304,403),
    ('C28','H',23,24),
    ('T61','F','signed',12),
    ('R94','H',23,23),
    ('G53','F','unsigned',12),
    ('N27','M',304,304),
    ('V46','F','signed',6),
    ('L69','M',403,304),
    ('A82','H',24,24),
)
TASKS = {'M':'real-estate','F':'construction','H':'transport-storage'}
LANGS = ('en','fa','ar')
IDS = tuple(row[0] for row in CASES)

def project():
    rows = []
    for case,task,a,b in CASES:
        if task == 'M':
            facts = {'register':a,'caption':b}
            approve = facts['register'] == 304
        elif task == 'F':
            facts = {'revision':a,'requested_extra':b}
            approve = facts['revision'] == 'signed'
        else:
            facts = {'scans':list(range(1,24))+[a],'draft':b}
            approve = set(facts['scans']) == set(range(1,25))
        rows.append(dict(id=case,task=task,records=facts,key='Y' if approve else 'N'))
    return rows

CASES_WITH_KEYS = project()
KEY = {r['id']:r['key'] for r in CASES_WITH_KEYS}
def error(case,response):
    if response == 'U':
        return 'unresolved'
    if KEY[case] == response:
        return 'right'
    return 'unsupported' if response == 'Y' else 'missed'

def grade(answers):
    if not isinstance(answers,dict) or set(answers) != set(KEY):
        raise ValueError('Provide the 12 distinct case IDs exactly once.')
    if any(v not in ('Y','N','U') for v in answers.values()):
        raise ValueError('Use Y, N or U. Finish every row before scoring.')
    labels = {k:error(k,answers[k]) for k in IDS}
    by_group = {k:[r['id'] for r in CASES_WITH_KEYS if r['task']==k] for k in TASKS}
    counts = {g:sum(labels[k]==g for k in IDS) for g in ('right','unsupported','missed','unresolved')}
    counts['all_four'] = sum(all(labels[k]=='right' for k in group) for group in by_group.values())
    return {'counts':counts,'cases':labels}

def read_answers(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f,strict=True))
    if not rows or rows[0] != ['id','decision'] or len(rows) != len(KEY)+1:
        raise ValueError('Expected id,decision and exactly 12 rows.')
    data={}
    for line,row in enumerate(rows[1:],2):
        if len(row)!=2 or row[0] in data or row[0] not in KEY:
            raise ValueError(f'Check ID and fields on line {line}.')
        data[row[0]]=row[1]
    return grade(data)

def combinations():
    counts = Counter()
    for choices in itertools.product('YN',repeat=len(IDS)):
        c = grade(dict(zip(IDS,choices)))['counts']
        counts[c['right'],c['unsupported'],c['missed'],c['all_four']] += 1
    return [dict(right=a,unsupported=b,missed=c,all_four=d,patterns=n)
            for (a,b,c,d),n in sorted(counts.items())]

def prompts(language):
    if language not in LANGS:
        raise ValueError('Expected en, fa or ar')
    words=json.loads(Path(__file__).with_name('records.json').read_text(encoding='utf-8'))[language]
    files={}
    for r in CASES_WITH_KEYS:
        f=words[r['task']]
        fields=r['records'].copy()
        if 'scans' in fields:
            fields['scans']=' '.join(f'{num:02d}' for num in fields['scans'])
        if 'revision' in fields:
            fields['revision']=words[fields['revision']]
        parts = [words['header']+' · '+r['id'],f[0],f[1].format(**fields),f[2].format(**fields),f[3],words['reply']]
        files[r['id']]='\n\n'.join(parts)+'\n'
    return files

if __name__=='__main__':
    args=sys.argv[1:]
    if args==['--patterns']:
        result=combinations()
    elif len(args)==1:
        try:
            result=read_answers(args[0])
        except (ValueError,csv.Error,OSError) as exc:
            raise SystemExit(str(exc))
    else:
        raise SystemExit('python3 check.py responses.csv | --patterns')
    print(json.dumps(result,indent=2))
