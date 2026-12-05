// ---------- chart faults and a report-wide remedy picker (Dec 2026) ----------
// Each planet's remedies come from its persona, keyed by the KIND of fault, so different faults give
// different advice, and the picker never prints the same remedy twice in one report.
const FAULT_SEV = ["debilitated", "combust", "afflicted", "hard_lord", "hidden_house", "retrograde", "weak", "overbright"];
const FAULT_ASPECT = { Saturn: [3, 7, 10], Mars: [4, 7, 8], Rahu: [5, 7, 9], Ketu: [5, 7, 9] };
function chartFaults(c, p) {
  const pl = c.planets[p], f = [];
  if (!pl) return f;
  if (pl.dignity === "debilitated") f.push(["debilitated", p + " is debilitated in " + SIGNS[pl.sign]]);
  if (pl.combust) f.push(["combust", p + " is close to the Sun (combust)"]);
  const aff = [];
  for (const m in FAULT_ASPECT) { if (m === p || (m + p).match(/RahuKetu|KetuRahu/)) continue;
    const d = (pl.sign - c.planets[m].sign + 12) % 12 + 1; if (c.planets[m].sign === pl.sign) aff.push("joined by " + m); else if (FAULT_ASPECT[m].includes(d)) aff.push("aspected by " + m); }
  if (aff.length) f.push(["afflicted", p + " is " + aff.join(", ")]);
  if (c.ref === "lagna" && c.houses) {
    const owns = c.houses.filter(h => h.lord === p).map(h => h.n);
    const hard = owns.filter(n => [6, 8, 12].includes(n));
    if (hard.length && !owns.includes(1)) f.push(["hard_lord", p + " rules your " + hard.map(ord).join(", ") + " house"]);
    if ([6, 8, 12].includes(pl.house)) f.push(["hidden_house", p + " sits in your " + ord(pl.house) + " house"]);
  }
  if (pl.retro && !["Sun", "Moon", "Rahu", "Ketu"].includes(p)) f.push(["retrograde", p + " is retrograde"]);
  if (!f.length && c.strength && c.strength[p] && c.strength[p].score < 0) f.push(["weak", p + " is weak (" + (c.strength[p].why.join(", ") || "low strength") + ")"]);
  const known = (PERSONA[p] && PERSONA[p].faults) || {};
  return f.filter(x => known[x[0]]).sort((a, b) => FAULT_SEV.indexOf(a[0]) - FAULT_SEV.indexOf(b[0]));
}
function makePicker(c) {
  const used = new Set();
  const norm = t => t.toLowerCase().replace(/\W+/g, " ").trim();
  // order of a planet's remedies: its own chart faults first (most serious first), then its other faults
  const pool = p => { const P_ = PERSONA[p]; if (!P_) return [];
    const mine = chartFaults(c, p).map(x => x[0]), rest = FAULT_SEV.filter(t => P_.faults[t] && !mine.includes(t));
    return mine.concat(rest).flatMap(t => Object.entries(P_.faults[t].remedies).map(([ax, tx]) => ({ ax, t: tx, fault: t }))); };
  return {
    used,
    next(p, n = 1) { const out = []; for (const r of pool(p)) { if (out.length >= n) break; const k = norm(r.t); if (used.has(k)) continue; used.add(k); out.push(r); } return out; },
    text(p, n = 1) { return this.next(p, n).map(r => r.t.charAt(0).toUpperCase() + r.t.slice(1) + ".").join(" "); },
    once(t) { const k = norm(t); if (used.has(k)) return ""; used.add(k); return t; },
  };
}
