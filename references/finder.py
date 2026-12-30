"""Build the offline source finder using only Python 3.9+ and this repository.

Run python3 references/finder.py from the repository root. The ZIP contains
one stand-alone HTML document. No data leaves the file when filtering.
"""
import base64
import hashlib
from html import escape
import json
import re
from zipfile import ZipFile, ZipInfo, ZIP_STORED

import verify as v

NAME = "Samadi-Source-Finder"
URL = "https://github.com/ahmadreza-smdi/ai-decision-check/blob/main/references/"
LANGS = {
    "en": ("README.md", "Find a source by number", "Enter one figure",
           "Try 45 to compare two property studies, or 495 for order records. Search covers the numbers listed on each card.",
           "Show all", "Matches", "No matches. Try one number such as 45.",
           "Study and evidence online", "Save RIS", "Sources",
           "The RIS file includes the analysis and its underlying sources. Two cards use different examples from one study. Check titles before importing both."),
    "fa": ("README.fa.md", "منبع یک عدد را پیدا کنید", "یک عدد وارد کنید",
           "برای مقایسهٔ دو پژوهش ملک ۴۵ و برای سوابق سفارش ۴۹۵ را امتحان کنید. جست‌وجو فقط عددهای فهرست‌شده روی هر کارت را بررسی می‌کند.",
           "نمایش همه", "تعداد نتایج", "نتیجه‌ای پیدا نشد. یک عدد مانند ۴۵ را امتحان کنید.",
           "پژوهش و شواهد در وب", "ذخیرهٔ RIS", "منابع",
           "فایل ارجاع شامل تحلیل و منابع آن است. دو کارت، مثال‌های متفاوت یک پژوهش را نشان می‌دهند. قبل از وارد کردن هر دو، عنوان‌ها را مقایسه کنید."),
    "ar": ("README.ar.md", "اعثر على مصدر الرقم", "أدخل رقمًا واحدًا",
           "جرّب ٤٥ لمقارنة دراستين عن العقارات أو ٤٩٥ لسجلات الطلبات. يشمل البحث الأرقام المدرجة على كل بطاقة فقط.",
           "عرض الكل", "عدد النتائج", "لا توجد نتيجة. جرّب رقمًا واحدًا مثل ٤٥.",
           "الدراسة والأدلة عبر الإنترنت", "حفظ RIS", "المصادر",
           "يشمل ملف الاستشهاد التحليل ومصادره. تعرض بطاقتان مثالين مختلفين من دراسة واحدة. قارن العناوين قبل استيراد الملفين."),
}
DIGITS = {"en": "0123456789.", "fa": "۰۱۲۳۴۵۶۷۸۹٫", "ar": "٠١٢٣٤٥٦٧٨٩٫"}


def cases():
    for path, digest in v.HASHES.items():
        v.require(hashlib.sha256((v.HERE / path).read_bytes()).hexdigest() == digest, path)
    records = json.loads((v.HERE / "works.csl.json").read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in records}
    v.verify_inputs(v.CHECKS, by_id, None)
    ris = (v.HERE / "works.ris").read_text(encoding="utf-8").strip().split("\n\n")
    v.require(len(ris) == len(by_id) == len(records), "Check the RIS file")
    parts = dict(zip(by_id, ris))
    result = {}
    for key, check in v.CHECKS.items():
        for example in (("property", "support") if key == "queues" else (None,)):
            name = key + "-" + example if example else key
            summary = check(example) if example else check()
            credits = v.CREDITS.get(key, [])
            if example:
                credits = [v.KEYS["yeh" if example == "property" else "banking"]]
            ids = [v.KEYS[key], *credits]
            payload = ("\n\n".join(text for i, text in parts.items() if i in ids) + "\n").encode()
            v.require(payload == (v.HERE / "by-result" / (name + ".ris")).read_bytes(), name)
            result[name] = (sorted(v.numbers(summary), key=float),
                            [by_id[i]["title"] for i in ids], base64.b64encode(payload).decode("ascii"))
    return result


def page(lang, items):
    filename, title, prompt, tip, clear, count, empty, link, save, credit, note = LANGS[lang]
    md = (v.HERE / filename).read_text(encoding="utf-8")
    blocks = re.split(r'<a name="(\w+)"></a>\n\n## ', md)
    v.require(len(blocks) == 1 + 2 * len(v.CHECKS) and set(blocks[1::2]) == set(v.CHECKS), filename)
    cards = []
    digits = str.maketrans(DIGITS["en"], DIGITS[lang])
    for key, block in zip(blocks[1::2], blocks[2::2]):
        body, sep, _ = block.partition("Samadi, Ahmadreza (2026).")
        v.require(sep and body.strip(), key)
        heading, *paras = body.strip().split("\n\n")
        if key == "queues":
            v.require(len(paras) == 2, key)
            choices = [(key + "-property", paras[:1]), (key + "-support", paras[1:])]
        else:
            choices = [(key, paras)]
        for name, paragraphs in choices:
            nums, titles, data = items[name]
            chips = "".join('<bdi dir="ltr">' + n.translate(digits) + "</bdi>" for n in nums)
            lines = "".join("<p>" + escape(p) + "</p>" for p in paragraphs)
            refs = "".join('<li lang="en" dir="ltr">' + escape(t) + "</li>" for t in titles)
            cards.append(f"""<article data-id="{name}" data-numbers="{' '.join(nums)}">
<h2>{escape(heading)}</h2>{lines}<div class="numbers">{chips}</div>
<details><summary>{credit}</summary><ul>{refs}</ul></details>
<div class="actions"><a class="save" download="{name}.ris" href="data:application/x-research-info-systems;base64,{data}">{save}</a>
<a href="{URL}{filename}#{key}" rel="noreferrer">{link}</a></div></article>""")
    v.require(len(cards) == len(items), filename)
    hidden = "" if lang == "en" else " hidden"
    return f"""<section lang="{lang}" data-count="{count}" data-empty="{empty}"{hidden}>
<h1>{title}</h1><label for="q-{lang}">{prompt}</label>
<div class="actions"><input id="q-{lang}" type="search" dir="ltr" inputmode="decimal" autocomplete="off"
 maxlength="32" aria-describedby="hint-{lang}"><button type="button" class="clear">{clear}</button></div>
<p id="hint-{lang}">{tip}</p><p class="note">{note}</p><p role="status" aria-live="polite"></p>
<div class="grid">{''.join(cards)}</div></section>"""


SHELL = """<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="author" content="Ahmadreza Samadi"><title>Find a source by number · Ahmadreza Samadi</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:70rem;padding:clamp(1rem,4vw,3rem);
background:linear-gradient(150deg,#ddf8ee,#e5f3fc 35rem,#f6fafb 65rem);color:#16334a;
font:1.04rem/1.65 system-ui,sans-serif;overflow-wrap:anywhere;min-height:100vh}
header,nav,.actions,.numbers{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap}
header{justify-content:space-between}strong{font-size:1.13rem}h1{font-size:clamp(1.9rem,5vw,3.3rem);
line-height:1.28;margin:2.4rem 0 1.4rem;letter-spacing:-.03em}html[dir=rtl] h1{letter-spacing:normal}
h2{font-size:1.34rem;line-height:1.45;margin:0}button,a,input,summary{font:inherit}
input,button,.save{border:1px solid #406580;background:white;color:#133b55;border-radius:.7rem;
padding:.52rem .9rem;min-height:2.85rem}button,summary{cursor:pointer}label,[role=status]{font-weight:700}
label{display:block;margin-bottom:.5rem}input{width:min(17rem,100%);font-size:1.25rem}
a,summary{color:#154c74;text-underline-offset:.2em}summary{margin:.8rem 0}
a.save,button[aria-pressed=true]{background:#124a56;color:white;border-color:#124a56}
button:hover,a:hover,summary:hover{text-decoration:underline;text-decoration-thickness:2px}
:focus-visible{outline:3px solid #893309;outline-offset:3px}.note{font-size:.95rem;color:#35546b}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,26rem),1fr));gap:1rem}
article{background:white;border:1px solid #abc8d4;border-radius:1.1rem;padding:clamp(1rem,3vw,1.6rem)}
article:only-child{max-width:45rem}.numbers{gap:.4rem}bdi{font-variant-numeric:tabular-nums;
background:#e2f5ee;color:#124a41;border-radius:.45rem;padding:.1rem .55rem}bdi.hit{background:#124a56;color:white}
li{text-align:start}ul{padding-inline:1.3rem}p{max-width:68ch}[hidden]{display:none}
</style></head>
<body><header><strong lang="en" dir="ltr">Ahmadreza Samadi</strong>
<nav aria-label="Language" lang="en" dir="ltr">
<button type="button" lang="en" aria-pressed="true">English</button>
<button type="button" lang="fa" aria-pressed="false">فارسی</button>
<button type="button" lang="ar" aria-pressed="false">العربية</button></nav></header>
<noscript>Enable JavaScript to filter results or switch languages.</noscript>
<main>__CONTENT__</main>
<script>
"use strict";
const root=document.documentElement;
const buttons=Array.from(document.querySelectorAll("nav button"));
const panels=Array.from(document.querySelectorAll("section"));
function normalize(value){
  const n=value.trim().replace(/[۰-۹٠-٩]/g,c=>String(c.charCodeAt(0)%16))
    .replace(/٬/g,",").replace(/٫/g,".");
  if(!n)return "";
  return /^(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:[.][0-9]+)?$/.test(n)?n.replace(/,/g,""):"?";
}
function filter(panel){
  const n=normalize(panel.querySelector("input").value);
  let count=0;
  panel.querySelectorAll("article").forEach(card=>{
    card.hidden=!!n&&!card.dataset.numbers.split(" ").includes(n);
    if(!card.hidden){
      count++;
      card.querySelectorAll("bdi").forEach(el=>el.classList.toggle("hit",normalize(el.textContent)===n));
    }
  });
  const locale=panel.lang==="ar"?"ar-EG":panel.lang;
  panel.querySelector("[role=status]").textContent=count?
    panel.dataset.count+" · "+count.toLocaleString(locale):panel.dataset.empty;
}
function select(lang){
  const value=panels.find(p=>!p.hidden).querySelector("input").value;
  root.lang=lang;
  root.dir=lang==="en"?"ltr":"rtl";
  buttons.forEach(b=>b.setAttribute("aria-pressed",String(b.lang===lang)));
  panels.forEach(p=>{
    p.hidden=p.lang!==lang;
    if(!p.hidden){
      p.querySelector("input").value=value;
      document.title=p.querySelector("h1").textContent+" · Ahmadreza Samadi";
      filter(p);
    }
  });
}
buttons.forEach(b=>b.addEventListener("click",()=>select(b.lang)));
panels.forEach(p=>{
  const field=p.querySelector("input");
  field.addEventListener("input",()=>filter(p));
  p.querySelector(".clear").addEventListener("click",()=>{
    field.value="";filter(p);field.focus();
  });
});
const language=navigator.language.split("-")[0];
select(buttons.some(b=>b.lang===language)?language:"en");
</script></body></html>
"""


def build():
    items = cases()
    return SHELL.replace("__CONTENT__", "\n".join(page(lang, items) for lang in LANGS))


if __name__ == "__main__":
    document = build()
    output = v.HERE / (NAME + ".zip")
    entry = ZipInfo(NAME + ".html", date_time=(2026, 12, 30, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    with ZipFile(output, "w", compression=ZIP_STORED) as archive:
        archive.writestr(entry, document.encode("utf-8"))
    print(output.name)
