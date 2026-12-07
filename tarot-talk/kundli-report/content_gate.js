// CONTENT GATE: a report may never silently lose content. It checks the client's report (Part 1 reading, Part 2 chart and
// calculations) together with Sakshi's private note (client_gate.js checks the report's reading part on its own).
// 1. Must-have checks on test charts (sections, remedies, safety lines, every planet card complete).
// 2. Inventory diff against content_baseline.json: any tracked item that drops to zero fails the gate.
//    If a removal is intended, run with --accept and say why in the commit message.
// Run: node content_gate.js            (must print PASS before any commit, republish or skill rebuild)
const { execFileSync } = require("child_process");
const fs = require("fs"), path = require("path");
const ENGINE = path.join(__dirname, "../astro-engine");
const CHARTS = [   // synthetic test people, not clients
  { name: "Test One", date: "1990-10-22", time: "06:50", place: "Rohtak", gender: "male", extra: ["--relation", "married", "--debt", "yes", "--kids", "yes"] },
  { name: "Test Two", date: "1987-03-21", time: "14:10", place: "Jaipur", gender: "female", extra: ["--relation", "single"] },
  { name: "Test Three", date: "2000-08-15", time: "22:45", place: "Lucknow", gender: "male", extra: [] },
];
const PROBLEMS = "money, debt, career, health, family, marriage, stress";
const run = (c, more = []) => execFileSync("node", [path.join(__dirname, "dist/make_report.js"), "--name", c.name, "--date", c.date, "--time", c.time,
  "--place", c.place, "--scope", "complete", "--problems", PROBLEMS, "--gender", c.gender, "--today", "2026-12-05", "--format", "text",
  "--out", out_(c, more), ...c.extra, ...more], { env: { ...process.env, ASTRO_ENGINE: ENGINE } }) &&
  // one report for the client plus Sakshi's private note: nothing may be lost from the two together
  fs.readFileSync(out_(c, more), "utf8") + "\n" + (fs.existsSync(out_(c, more).replace(/\.txt$/, " (Sakshi guide).txt")) ? fs.readFileSync(out_(c, more).replace(/\.txt$/, " (Sakshi guide).txt"), "utf8") : "");
function out_(c, more) { return "/tmp/gate_" + c.name.replace(/ /g, "_") + (more.length ? "_secular" : "") + ".txt"; }

// item -> regex; counted in every report
const TRACK = {
  "section: snapshot": /# Your snapshot/, "section: questions": /# Your questions/, "section: period": /## The period you are in/,
  "section: month": /## This month/, "section: next year": /## Next year/, "section: life areas": /# Your life areas/,
  "section: remedies": /# (Simple|Home and family) remedies/, "section: who you are": /# Who you are/, "section: numbers": /## Your numbers/,
  "section: kundli": /#+ Your kundli/, "section: houses": /## Planets in your houses/, "section: strength": /## Planet strength/,
  "section: yogas": /## Yogas and patterns/, "section: panchang": /#+ Birth panchang/, "section: mahadasha": /## Mahadasha timeline/,
  "section: sade sati": /## Sade Sati/, "section: about": /# About this report/,
  "questions: at a glance": /at a glance/, "questions: planet cards": /\[F1\]/, "questions: plan daily": /Every day/,
  "questions: fallback plan": /If things do not improve/, "questions: whole-life reference": /Your whole life, part by part/,
  "questions: evidence": /The research behind your steps/, "questions: gems to avoid": /Gems to avoid/,
  "card: who": /1\. Who /, "card: in your chart": /2\. In your chart/, "card: strategy": /3\. Strategy/, "card: what to do": /4\. What to do/,
  "card: daan": /Daan: /, "card: seva for lagna lord": /Seva \(instead of daan/, "card: worship": /Worship: /, "card: lal kitab": /Lal Kitab \(folk tradition\)/,
  "card: day-30 check": /Day-30 check/,
  "practice: traditional per question": /Traditional practice \(optional\)/, "practice: Rin Mochan for debt": /Rin Mochan/,
  "practice: Sri Suktam / Lakshmi": /Sri Suktam|Lakshmi/, "practice: Hanuman Chalisa": /Hanuman Chalisa/,
  "remedies: vastu home tip": /home \(Vastu, |Home \(Vastu, /, "remedies: lal kitab family ties": /Lal Kitab ties /, "remedies: pakka ghar note": /pakka ghar/,
  "safety: never borrow for a remedy": /Never borrow money for a remedy/, "safety: no gemstone from a report": /No gemstone/,
  "safety: doctor first": /doctor/i, "safety: Tele-MANAS": /14416/, "safety: lawyer or CA": /lawyer or CA/,
  "transits: next-year transits": /Transits of \d{4}/, "calendar: Moon days": /Your Moon days/,
  "cta: WhatsApp": /70429 07118/, "cta: price": /₹99/,
  "deep: house lords": /## Where your house lords sit/, "deep: strength helper": /Your strongest helper/, "deep: strength pressure": /Your strongest pressure/,
  "deep: yogas weighed": /· (strong|moderate|mild|general pattern)/, "deep: Tajika year chart": /Tajika varshaphal/, "deep: Yogini dasha": /Yogini dasha/,
  "deep: work direction": /Work direction/, "deep: marriage chapter": /Marriage and partnership \(7th house\)/, "deep: birth-time check": /Birth-time check/,
  "deep: start dates": /Good days to begin/, "deep: astrologer appendix": /#+ For your astrologer/, "deep: cancelled yogas": /formed but cancelled/,
  "deep: children chapter": /Children \(5th house\)/, "deep: festivals": /Festivals and vrat days/, "deep: tree remedy": /Tree remedy/,
  "deep: Lal Kitab notes": /Lal Kitab (notes|cycle)|sleeping houses/, "deep: conditional dashas": /Kalachakra dasha/, "deep: house strength": /House strength \(bhava bala\)/,
};
const count = t => Object.fromEntries(Object.entries(TRACK).map(([k, rx]) => [k, (t.match(new RegExp(rx.source, rx.flags.includes("g") ? rx.flags : rx.flags + "g")) || []).length]));

const fails = [], inv = {};
for (const c of CHARTS) {
  const t = run(c), n = count(t);
  for (const [k, v] of Object.entries(n)) inv[k] = (inv[k] || 0) + v;
  // every planet card must carry all four steps and a daan or seva line
  const cards = t.split(/\n(?=\[F\d\])/).filter(x => /^\[F\d\]/.test(x)).map(x => x.split(/\n#/)[0]);
  cards.forEach(x => { const id = x.slice(0, 4);
    ["1. Who ", "2. In your chart", "3. Strategy", "4. What to do"].forEach(s => { if (!x.includes(s)) fails.push(c.name + " " + id + ": missing '" + s + "'"); });
    if (!/Daan: |Seva \(instead of daan|No daan for this planet/.test(x)) fails.push(c.name + " " + id + ": no daan or seva"); });
  if (!/Traditional practice/.test(t)) fails.push(c.name + ": no traditional practice on any question");
  // one engine, one verdict: a life area and the same question may never show different tones
  const lifeT = {}; for (const m of t.matchAll(/^- [^\[\n]+\[([^\]]+)\][^\n]*All factors together \(([^)]+)\)/gm)) lifeT[m[2]] = m[1];
  for (const m of t.matchAll(/^- ([^\[\n]+?) \[([^\]]+)\]: /gm)) { const k = m[1].trim().toLowerCase(); if (lifeT[k] && lifeT[k] !== m[2]) fails.push(c.name + ": '" + k + "' is " + lifeT[k] + " in Life areas but " + m[2] + " in Your questions"); }
  if (!Object.keys(lifeT).length) fails.push(c.name + ": life areas not read by the deep model");
  // secular plan hides ritual and nothing else
  const s = run(c, ["--preference", "secular"]);
  if (/Daan: |Rin Mochan Mangal/.test(s.replace(/Left out for you:[^\n]*/g, "").replace(/# Reference: what the report told the client[\s\S]*?(?=\n# )/, ""))) fails.push(c.name + ": secular plan still shows ritual");
  if (!/Never borrow money for a remedy/.test(s) || !/Your whole life, part by part/.test(s)) fails.push(c.name + ": secular plan lost non-ritual content");
}
const basePath = path.join(__dirname, "content_baseline.json");
const base = fs.existsSync(basePath) ? JSON.parse(fs.readFileSync(basePath, "utf8")) : {};
for (const [k, v] of Object.entries(base)) {
  if (v > 0 && !(inv[k] > 0)) fails.push("LOST since baseline: " + k + " (" + v + " -> 0)");
  else if (v >= 6 && inv[k] < v / 2) fails.push("HALVED since baseline: " + k + " (" + v + " -> " + inv[k] + ")");
}
for (const [k, v] of Object.entries(inv)) if (!v && !(k in base && base[k] === 0)) fails.push("never present: " + k);
if (process.argv.includes("--accept")) { fs.writeFileSync(basePath, JSON.stringify(inv, null, 1)); console.log("baseline written (" + Object.keys(inv).length + " items)"); }
if (fails.length) { console.log("FAIL\n- " + fails.join("\n- ")); process.exit(1); }
console.log("PASS: " + Object.keys(TRACK).length + " items tracked on " + CHARTS.length + " charts, every card complete, secular mode checked");
