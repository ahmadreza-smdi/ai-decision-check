"use strict";
// Input comparisons use the unmodified decoded strings. The ID is metadata.
const Decisions = (() => {
  const limit = 4 * 1024 * 1024;
  function parse(text) {
    if (new TextEncoder().encode(text).length > limit) throw ["size"];
    const list = [], ids = new Set();
    let n = 0;
    for (const line of text.replace(/^\uFEFF/, "").split("\n")) {
      ++n;
      if (!/[^ \t\r]/.test(line)) continue;
      let r;
      try { r = JSON.parse(line); } catch (_) { throw ["json", n]; }
      if (!Array.isArray(r) || ![3,4].includes(r.length) || !r.every(
        x => typeof x === "string" && /[^ \r\n\t]/.test(x) && !/[\ud800-\udfff]/u.test(x)
      )) throw ["form", n];
      if (Array.from(r[0]).length > 80 || Array.from(r[1]).length > 120) throw ["long", n];
      if (ids.has(r[0])) throw ["dup", n];
      if (list.length && list[0].length !== r.length) throw ["width", n];
      if (list.length >= 4096) throw ["many"];
      ids.add(r[0]);
      list.push(r);
    }
    if (!list.length) throw ["empty"];
    return list;
  }
  function group(rows, column) {
    const byText = new Map();
    for (const r of rows) {
      const text = r[column];
      if (!byText.has(text)) byText.set(text, []);
      byText.get(text).push(r);
    }
    return Array.from(byText.values());
  }
  function analyze(groups, required) {
    const conflicts = [];
    let best = 0, pairs = 0, cases = 0, count = 0;
    for (const g of groups) {
      const labels = new Map();
      let seen = 0, top = 0;
      for (const row of g) {
        const same = labels.get(row[1]) || 0;
        pairs += seen - same;
        labels.set(row[1], same+1);
        ++seen;
        top = Math.max(top, same+1);
      }
      count += seen;
      best += top;
      if (labels.size > 1) {
        cases += g.length;
        conflicts.push(g);
      }
    }
    conflicts.sort((a,b) => b.length - a.length);
    return {
      conflicts, stats: {
        distinct_inputs: groups.length, conflict_groups: conflicts.length,
        cases_in_conflict: cases, max_matches: best, min_misses: count - best,
        conflicting_pairs: pairs, shortfall: Math.max(0, required - best)
      }
    };
  }
  function check(rows, target) {
    if (!Number.isInteger(target) || target < 0 || target > 100) throw ["rate"];
    const required = Math.ceil(rows.length * target / 100);
    const a = analyze(group(rows, 2), required);
    const report = {cases:rows.length, target_percent:target, required, original:a.stats};
    const conflicts = [a.conflicts];
    if (rows[0].length === 4) {
      const b = analyze(group(rows, 3), required);
      const both = a.conflicts.flatMap(g => group(g, 3));
      const kept = analyze(both, 0).stats.conflicting_pairs;
      report.revised = b.stats;
      report.pairs = {separated:a.stats.conflicting_pairs - kept,
        still_together:kept, newly_joined:b.stats.conflicting_pairs - kept};
      conflicts.push(b.conflicts);
    }
    return {report, conflicts};
  }
  return {parse, check, limit};
})();
if (typeof module !== "undefined") module.exports = Decisions;
