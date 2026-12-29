"""Build the portable checker with embedded resources. No network or third-party packages."""
import base64
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
NAME = "Samadi-Pilot-Evidence.html"
SOURCE = "https://github.com/ahmadreza-smdi/ai-decision-check/blob/pilot-evidence-v1.0.0/pilot/"


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rule(text):
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return "'sha256-" + base64.b64encode(digest).decode("ascii") + "'"


def build():
    words = json.loads(read("words.json"))
    if set(words) != {"en", "fa", "ar"} or any(set(w) != set(words["en"]) for w in words.values()):
        raise ValueError("Check translations")
    demo = [read("example/" + name + ".tsv") for name in ("plan", "a", "b")]
    script = read("compare.js") + "\n"
    for name, value in (("words", words), ("example", demo), ("source", SOURCE)):
        script += "const " + name + " = " + json.dumps(value, ensure_ascii=False).replace("<", "\\u003c") + ";\n"
    script += read("screen.js")
    css = read("screen.css")
    if "</script" in script.lower() or "</style" in css.lower():
        raise ValueError("Unexpected closing tag")
    csp = ("default-src 'none'; script-src " + rule(script) + "; style-src " + rule(css)
           + "; base-uri 'none'; form-action 'none'")
    inputs = "".join(f'<label><span data-text="{n}"></span><textarea rows="10" dir="ltr" spellcheck="false" '
                     f'autocomplete="off" autocapitalize="off" id="{n}" aria-describedby="hint policy"></textarea></label>'
                     for n in ("plan", "a", "b"))
    presets = "".join(f'<button type="button" data-case="{i}"></button>' for i in range(4))
    return f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI pilot evidence · Ahmadreza Samadi</title><style>{css}</style></head>
<body><noscript>Enable JavaScript to compare grades. Or use pilot.py in the study archive.
<a href="https://a-samadi.com/tools/ai-pilot-checklist/">AI pilot checklist</a></noscript>
<main id="app" hidden>
<header><strong data-text="label"></strong><div class="buttons">
<button type="button" data-lang="en" lang="en">English</button>
<button type="button" data-lang="fa" lang="fa">فارسی</button>
<button type="button" data-lang="ar" lang="ar">العربية</button></div></header>
<article><h1 data-text="title"></h1><p data-text="intro"></p><p data-text="demo"></p></article>
<section class="panel example"><strong data-text="hint"></strong><p data-text="private" class="note"></p>
<div class="buttons">{presets}</div></section>
<div class="workspace"><section class="panel entry">
<p id="hint" data-text="field"></p><p class="note" id="policy" data-text="policy"></p>
<div class="controls">{inputs}</div><button id="run" type="button" data-text="run"></button>
<div id="message" role="status" aria-live="polite"></div></section>
<section class="panel" aria-live="polite" aria-atomic="true" id="result"></section></div>
<article><h2 data-text="rule"></h2><p data-text="ruletext"></p><p data-text="limit"></p></article>
<footer><span data-text="credit"></span><a id="guide" data-text="guide"></a>
<a id="source" data-text="source"></a></footer>
</main><script>{script}</script></body></html>
""".encode("utf-8")


if __name__ == "__main__":
    content = build()
    if sys.argv[1:] == ["--check"]:
        if content != (ROOT / NAME).read_bytes():
            raise SystemExit("Portable copy needs rebuilding")
    elif not sys.argv[1:]:
        (ROOT / NAME).write_bytes(content)
    else:
        raise SystemExit("Run build.py to generate the file, or build.py --check to verify it.")
