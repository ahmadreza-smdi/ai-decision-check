(() => {
  const byId = id => document.getElementById(id);
  const fields = ["plan", "a", "b"].map(byId);
  const result = byId("result");
  let lang = ["en","fa","ar"].includes(location.hash.slice(1)) ? location.hash.slice(1) : "en";
  let state = null;
  let error = "";
  const number = x => new Intl.NumberFormat(lang).format(x);
  function node(tag, value) {
    const n = document.createElement(tag);
    n.textContent = value;
    return n;
  }
  function draw() {
    const d = words[lang];
    const labels = keys => keys.map(k => d[k]).join(" / ");
    result.replaceChildren();
    byId("message").textContent = error ? d.error + " " + error : state ? "" : d.dirty;
    if (!state) return;
    result.append(node("h2", d.out), node("p", labels(state.possible)));
    const urgent = state.requests.filter(r => r.decisive);
    const msg = !state.requests.length ? d.complete : state.possible.length === 1 ? d.single :
      urgent.length ? d.ask : d.multiple;
    result.append(node("p", msg));
    function group(r) {
      const t = node("p", d[r.supplier.toLowerCase()] + " · " + d[r.type] + " · ");
      const ids = node("bdi", r.ids.join(", "));
      ids.dir = "ltr";
      t.append(ids);
      return t;
    }
    urgent.forEach(r => result.append(group(r)));
    const scores = node("div", "");
    scores.className = "scores";
    for (const id of ["A","B"]) {
      const s = state[id], x = node("div", "");
      x.append(node("h3", d[id.toLowerCase()]), node("p", d.score + " " + number(s.passed)),
        node("p", d.open + " " + number(s.open)), node("p", d.total + " " + number(state.planned)));
      if (s.blocked) x.append(node("strong", d.blocked));
      scores.append(x);
    }
    result.append(scores);
    if (state.requests.length) result.append(node("h3", d.if), node("p", d.explain));
    for (const r of state.requests) {
      const row = node("div", "");
      row.className = "request";
      row.append(group(r), node("p", d.pass + " · " + labels(r.pass)), node("p", d.fail + " · " + labels(r.fail)));
      result.append(row);
    }
  }
  function selectLanguage(next) {
    lang = next;
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "en" ? "ltr" : "rtl";
    document.title = words[lang].title + " · " + words[lang].label;
    document.querySelectorAll("[data-lang]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.lang === lang)));
    document.querySelectorAll("[data-text]").forEach(n => n.textContent = words[lang][n.dataset.text]);
    document.querySelectorAll("[data-case]").forEach(n => n.textContent = words[lang].presets[n.dataset.case]);
    byId("guide").href = "https://a-samadi.com/" + (lang === "en" ? "" : lang + "/") + "tools/ai-pilot-checklist/";
    byId("source").href = source + (lang === "en" ? "README.md" : "README." + lang + ".md");
    draw();
  }
  function run() {
    state = null;
    error = "";
    try {
      state = compare(...fields.map(f => f.value));
    } catch (e) {
      error = e.message;
    }
    draw();
  }
  function sample(i) {
    const values = example.slice();
    if (i === 1) values[1] += "S09 fail\nS10 pass\n";
    if (i === 2) values[1] += "S09 pass\nS10 fail\n";
    if (i === 3) {
      values[1] += "S09 pass\n";
      values[2] = values[2].replace(/^S10[ \t]+pass\n/m, "");
    }
    fields.forEach((f,j) => f.value = values[j]);
    run();
  }
  function invalidate() {
    state = null;
    error = "";
    draw();
  }
  fields.forEach(f => f.addEventListener("input", invalidate));
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", () => selectLanguage(b.dataset.lang)));
  document.querySelectorAll("[data-case]").forEach(b => b.addEventListener("click", () => sample(Number(b.dataset.case))));
  byId("run").addEventListener("click", run);
  window.addEventListener("pageshow", run);
  selectLanguage(lang);
  sample(0);
  byId("app").hidden = false;
})();
