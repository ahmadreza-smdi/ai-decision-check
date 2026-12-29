"""Rebuild or check the three threshold tables in this study. No network use."""
import argparse
from pathlib import Path
import re
from fallback import trials

ROOT = Path(__file__).resolve().parent
LANGUAGES = {
    'en': ('README.md', '0123456789%', 'Minimum|First|After switching|Backup alone|Ceiling'),
    'fa': ('README.fa.md', '۰۱۲۳۴۵۶۷۸۹٪', 'حداقل|اولی|با تعویض|فقط جایگزین|سقف'),
    'ar': ('README.ar.md', '٠١٢٣٤٥٦٧٨٩٪', 'أدنى درجة|الأول|مع التبديل|البديل وحده|الحد الأعلى'),
}
START, END = '<!-- replay:start -->', '<!-- replay:end -->'


def table(language):
    _, digits, labels = LANGUAGES[language]
    trans = str.maketrans('0123456789%', digits)
    rows = [START, '| '+' | '.join(labels.split('|'))+' |', '|---:|---:|---:|---:|---:|']
    for v,_ in trials():
        if v['primary'] == 'gemini' and v['backup'] == 'docupipe_high':
            line = '| {cutoff_pct}% | {first_passes} | {final_passes} | {backup_passes} | {ceiling} |'
            rows.append(line.format(**v).translate(trans))
    return '\n'.join(rows+[END])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Replace the marked tables only')
    args = parser.parse_args()
    for lang, (filename, _, _) in LANGUAGES.items():
        path = ROOT/filename
        content = path.read_text(encoding='utf-8')
        if content.count(START) != 1 or content.count(END) != 1 or content.index(START) > content.index(END):
            raise SystemExit('Check markers in '+filename)
        update = re.sub(re.escape(START)+'.*?'+re.escape(END),table(lang),content,flags=re.S)
        if args.write:
            path.write_bytes(update.encode('utf-8'))
        elif update != content:
            raise SystemExit('Review and rebuild '+filename)
    print('Checked 3 language editions and 12 table rows.')


if __name__ == '__main__':
    main()
