"use strict";

function compare(planText, aText, bText) {
  function parse(text, name) {
    const rows = new Map(), seen = new Set();
    if (new TextEncoder().encode(text).length > 65536) throw new Error(name);
    const body = text.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n").replace(/\n$/, "");
    if (body === "" && name === "plan") throw new Error(name);
    if (body === "") return rows;
    const valid = name === "plan" ? ["standard", "must"] : ["pass", "fail"];
    for (const [i, line] of body.split("\n").entries()) {
      const row = /^([a-zA-Z0-9][a-zA-Z0-9_-]{0,39})[ \t]+([a-z]+)$/.exec(line);
      if (i >= 1000 || !row || !valid.includes(row[2]) || seen.has(row[1].toLowerCase())) {
        throw new Error(name + " · " + (i + 1));
      }
      seen.add(row[1].toLowerCase());
      rows.set(row[1], row[2]);
    }
    return rows;
  }
  const plan = parse(planText, "plan");
  function inspect(text, label) {
    const report = parse(text, label);
    let passed = 0, blocked = false;
    const must = [], standard = [];
    for (const id of report.keys()) if (!plan.has(id)) throw new Error(label + " · " + id);
    for (const [id, rule] of plan) {
      if (!report.has(id)) (rule === "must" ? must : standard).push(id);
      else if (report.get(id) === "pass") passed++;
      else if (rule === "must") blocked = true;
    }
    return {must, standard, count: {passed, blocked, open: must.length + standard.length, must_open: must.length}};
  }
  function options(x, y) {
    const possible = new Set();
    for (const a of [true, false]) {
      if (a ? x.blocked : !(x.blocked || x.must_open)) continue;
      for (const b of [true, false]) {
        if (b ? y.blocked : !(y.blocked || y.must_open)) continue;
        if (!a || !b) {
          possible.add(a ? "A" : b ? "B" : "neither");
          continue;
        }
        const loA = x.passed + x.must_open, hiA = x.passed + x.open;
        const loB = y.passed + y.must_open, hiB = y.passed + y.open;
        if (hiA > loB) possible.add("A");
        if (hiB > loA) possible.add("B");
        if (hiA >= loB && hiB >= loA) possible.add("tie");
      }
    }
    return ["A","B","tie","neither"].filter(key => possible.has(key));
  }
  const both = [inspect(aText, "A"), inspect(bText, "B")];
  const counts = both.map(x => x.count);
  const possible = options(...counts), requests = [];
  both.forEach((side, i) => {
    for (const type of ["must","standard"]) {
      if (!side[type].length) continue;
      const request = {supplier: "AB"[i], type, ids: side[type]};
      for (const result of ["pass","fail"]) {
        const updated = counts.map(c => ({...c}));
        const t = updated[i];
        t.open--;
        if (type === "must") {
          t.must_open--;
          if (result === "fail") t.blocked = true;
        }
        if (result === "pass") t.passed++;
        request[result] = options(...updated);
      }
      request.decisive = possible.length > 1 && request.pass.length === 1 && request.fail.length === 1;
      requests.push(request);
    }
  });
  return {planned: plan.size, A: counts[0], B: counts[1], possible, requests};
}

if (typeof module !== "undefined" && module.exports) module.exports = compare;
