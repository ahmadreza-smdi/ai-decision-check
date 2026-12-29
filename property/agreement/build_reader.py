"""Build the stand-alone reader from verified ranking rows."""
import argparse, csv, io, json
from decisions import ROOT, choices
from pairs import LANGUAGES, IDS, ORDER, LABELS

def build():
    raw=(ROOT/'rankings.csv').read_bytes()
    checks=choices(raw)
    data={l:[[None]*4 for _ in IDS] for l in LANGUAGES}
    for r in csv.DictReader(io.StringIO(raw.decode())):
        lang,n,k=r['language'],int(r['source']),ORDER.index(r['subject'])
        top,lo,hi=[int(r[f]) for f in ('top_id','best_rank','worst_rank')]
        if checks[lang,n][k]!=top or not 1<=lo<=hi<=900:
            raise ValueError('Ambiguous first choice or bad rank')
        data[lang][n-100][k]=[top,lo,hi]
    page=(ROOT/'page.in').read_text(encoding='utf-8')
    for key,value in [('DATA',data),('COPY',json.loads((ROOT/'words.json').read_bytes())),('LABELS',LABELS)]:
        slot='/*'+key+'*/null'
        if page.count(slot)!=1:
            raise ValueError('Missing placeholder')
        page=page.replace(slot,json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    return (page+(ROOT/'app.js').read_text(encoding='utf-8')+'\n</script>\n</body></html>\n').encode()

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--write',action='store_true')
    file=ROOT/'Samadi-Agreement.html'
    content=build()
    if cli.parse_args().write:
        file.write_bytes(content)
    if file.read_bytes()!=content:
        raise SystemExit('Reader mismatch')
    print('All 10800 top IDs and rank intervals match the reader.')
