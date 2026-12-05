// ---------- chart faults and a report-wide remedy picker (Dec 2026) ----------
// Each planet's remedies come from its persona, keyed by the KIND of fault, so different faults give
// different advice, and the picker never prints the same remedy twice in one report.
const FAULT_SEV = ["debilitated", "combust", "afflicted", "hard_lord", "hidden_house", "retrograde", "weak", "overbright"];
const FAULT_ASPECT = { Saturn: [3, 7, 10], Mars: [4, 7, 8], Rahu: [5, 7, 9], Ketu: [5, 7, 9] };
function chartFaults(c, p, given) {
  // when the Python engine has already read this planet (the question cards), use its exact fault list
  if (given && given[p]) return given[p];
  const pl = c.planets[p], f = [];
  if (!pl) return f;
  const owns = c.ref === "lagna" && c.houses ? c.houses.filter(h => h.lord === p).map(h => h.n) : [];
  const yk = q => { const o = c.houses ? c.houses.filter(h => h.lord === q).map(h => h.n) : []; return o.some(n => [4, 7, 10].includes(n)) && o.some(n => [5, 9].includes(n)); };
  const hard = owns.filter(n => [6, 8, 12].includes(n) && !(n === 8 && (p === "Sun" || p === "Moon")));
  const viparita = hard.length > 0 && [6, 8, 12].includes(pl.house) && !owns.includes(1);
  if (pl.dignity === "debilitated") f.push(["debilitated", p + " is debilitated in " + SIGNS[pl.sign] + (pl.retro ? " (retrograde: tradition reads this as lifting the fall)" : "")]);
  if (pl.combust) f.push(["combust", p + " is close to the Sun (combust)"]);
  const aff = [];
  for (const m in FAULT_ASPECT) { if (m === p || (m + p).match(/RahuKetu|KetuRahu/) || yk(m)) continue;
    const d = (pl.sign - c.planets[m].sign + 12) % 12 + 1;
    if (c.planets[m].sign === pl.sign) aff.push("joined by " + m); else if (!["Rahu", "Ketu"].includes(m) && FAULT_ASPECT[m].includes(d)) aff.push("aspected by " + m); }
  if (aff.length) f.push(["afflicted", p + " is " + aff.join(", ")]);
  if (hard.length && !owns.includes(1) && !owns.some(n => n === 5 || n === 9) && !viparita) f.push(["hard_lord", p + " rules your " + hard.map(ord).join(", ") + " house"]);
  if (pl.house && [6, 8, 12].includes(pl.house) && !viparita) f.push(["hidden_house", p + " sits in your " + ord(pl.house) + " house"]);
  if (pl.retro && !["Sun", "Moon", "Rahu", "Ketu"].includes(p) && pl.dignity !== "debilitated") f.push(["retrograde", p + " is retrograde"]);
  if (!f.length && c.strength && c.strength[p] && c.strength[p].score < 0) f.push(["weak", p + " is weak (" + (c.strength[p].why.join(", ") || "low strength") + ")"]);
  const known = (PERSONA[p] && PERSONA[p].faults) || {};
  return f.filter(x => known[x[0]]).sort((a, b) => FAULT_SEV.indexOf(a[0]) - FAULT_SEV.indexOf(b[0]));
}
const THEME_RX = { screens: /screen|social media|news|phone|app-free|notification/, writing: /in writing|written|writing|term sheet|document/,
  exercise: /exercise|sport|running|\brun\b|walk|strength training|sweat|stretching|yoga/, finish: /finish|half-done|backlog|pending/,
  northeast: /north-east/, sleep: /sleep|bedtime|bedroom/, checkup: /check-up|checkups|check of/, sunlight: /sunlight|daylight/,
  silence: /silence|meditation|breathing/, elders: /elder|senior|father/ };
const themesOf = t => Object.keys(THEME_RX).filter(k => THEME_RX[k].test(t.toLowerCase()));
function makePicker(c, given) {
  const used = new Set(), usedTheme = new Set();
  const norm = t => t.toLowerCase().replace(/\W+/g, " ").trim();
  // only remedies for faults this chart really has: a transit of a planet without faults gets no borrowed advice
  const pool = p => { const P_ = PERSONA[p]; if (!P_) return [];
    return chartFaults(c, p, given).map(x => x[0]).flatMap(t => Object.entries(P_.faults[t].remedies).map(([ax, tx]) => ({ ax, t: tx, fault: t }))); };
  const fresh = t => { const k = norm(t), th = themesOf(t); if (used.has(k) || th.some(x => usedTheme.has(x))) return false; used.add(k); th.forEach(x => usedTheme.add(x)); return true; };
  return {
    used,
    next(p, n = 1) { const out = []; for (const r of pool(p)) { if (out.length >= n) break; if (fresh(r.t)) out.push(r); } return out; },
    text(p, n = 1) { return this.next(p, n).map(r => r.t.charAt(0).toUpperCase() + r.t.slice(1) + ".").join(" "); },
    once(t) { return t && fresh(t) ? t : ""; },
  };
}
