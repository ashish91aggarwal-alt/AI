// v4 layout gate (owner, 14 Dec 2026): each fact has one home. Fails on a repeated sentence, a missing chapter,
// a planet described outside its card, or a remedy printed twice. Uses fictional charts only.
const K = require("./dist/kundli_engine.js"), { execFileSync } = require("child_process"), path = require("path");
const PEOPLE = [["Test One", "1990-03-21", "05:10", 28.61, 77.21, 5.5], ["Test Two", "1984-08-09", "23:40", 19.07, 72.88, 5.5], ["Test Three", "2001-12-30", "13:05", 13.08, 80.27, 5.5]];
const TODAY = process.argv[2] || "2026-12-14";
let fail = 0; const bad = m => { fail++; console.log("FAIL " + m); };
for (const [name, date, time, lat, lon, tz] of PEOPLE) {
  const pack = JSON.parse(execFileSync("python3", [path.join(__dirname, "..", "astro-engine", "engine", "report_pack.py"), "--date", date, "--time", time, "--lat", String(lat), "--lon", String(lon), "--tz", String(tz), "--today", TODAY], { encoding: "utf8", maxBuffer: 64 << 20 }));
  const R = K.buildReport({ name, date, time, place: { name: "Test", lat, lon, tz: "Asia/Kolkata" }, scope: "complete", today: TODAY, pack });
  const want = ["W", "N", "T", "Y", "A", "L", "R", "X"]; for (const ch of want) if (!R.sections.some(s => s.ch === ch)) bad(name + ": chapter " + ch + " missing");
  const txt = K.renderText ? K.renderText(R) : R.sections.map(s => s.blocks.map(b => JSON.stringify(b)).join("\n")).join("\n");
  // 1. no sentence of 7+ words twice (notes and table headers excepted)
  const seen = new Map();
  for (const s of R.sections) for (const b of s.blocks) { if (b.t === "note") continue;
    const parts = []; const walk = v => { if (typeof v === "string") parts.push(v); else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === "object") for (const k in v) if (!["t", "head", "tone", "kind", "label", "short"].includes(k)) walk(v[k]); }; walk(b);
    for (const p of parts) for (const sen of p.replace(/\*\*/g, "").split(/(?<=[.;:!?])\s+/)) { const k = sen.toLowerCase().replace(/[^a-z ]/g, "").trim(); if (k.split(" ").length < 7) continue;
      if (seen.has(k) && seen.get(k) !== s.id + b.t) bad(name + ": repeated in " + seen.get(k) + " and " + s.id + ": " + sen.slice(0, 90)); else seen.set(k, s.id + b.t); } }
  // 2. planet cards only in Who you are
  for (const s of R.sections) if (s.id !== "w_planets") for (const b of s.blocks) if (b.t === "cards") for (const it of b.items) if (/ · \d+(st|nd|rd|th) house/.test(it.h)) bad(name + ": planet card outside Who you are (" + s.id + ")");
  const pc = R.sections.find(s => s.id === "w_planets"); if (!pc || pc.blocks.find(b => b.t === "cards").items.length !== 9) bad(name + ": not nine planet cards");
  // 3. each remedy once
  const rem = R.sections.find(s => s.id === "r_remedies"), rows = rem ? rem.blocks.filter(b => b.t === "table").flatMap(b => b.rows.map(r => r[0])) : [];
  if (new Set(rows).size !== rows.length) bad(name + ": a remedy printed twice");
  if (!rows.length) bad(name + ": no remedies");
  console.log(name + ": " + R.sections.length + " sections, " + rows.length + " remedies");
}
console.log(fail ? "V4 GATE: FAIL (" + fail + ")" : "V4 GATE: PASS"); process.exit(fail ? 1 : 0);
