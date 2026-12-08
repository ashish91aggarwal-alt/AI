// CLIENT GATE: the short client copy must stay readable, kind and honest (mock-client test, Dec 2026).
// Checks on synthetic people (not clients): length, no jargon or fear words, no repeated sentences across
// answer cards, safety and honesty lines present, every hidden item logged in Sakshi's copy.
// Run: node client_gate.js   (must print PASS before any commit, republish or skill rebuild)
const { execFileSync } = require("child_process"), fs = require("fs"), path = require("path"), { checkGuide, checkWhyNot, checkFullReading, checkNumerology } = require("./guide_gate.js");
const PEOPLE = [
  { name: "Gate Asha", date: "1985-12-14", time: "19:01", place: "Lucknow", gender: "female", problems: "shaadi mein deri, career growth", extra: ["--relation", "single", "--work", "job"] },
  // full report review 8 Dec 2026: a secular client (no prayers anywhere, no Lal Kitab chapter)
  { name: "Gate Secular", date: "1990-03-22", time: "16:40", place: "Chennai", gender: "male", problems: "money not saving, career growth", extra: ["--relation", "single", "--work", "job", "--preference", "secular"] },
  { name: "Gate Meera", date: "1990-02-17", time: "17:41", place: "Pune", gender: "female", problems: "family peace, sasural, health, stress", extra: ["--relation", "married", "--work", "homemaker"] },
  { name: "Gate Ravi", date: "1985-11-27", time: "12:28", place: "Ludhiana", gender: "male", problems: "money not staying, business loss, debt", extra: ["--relation", "married", "--work", "business", "--kids", "yes", "--debt", "yes"] },
  { name: "Gate Om", date: "1990-10-22", time: "06:50", place: "Rohtak", gender: "male", problems: "money, debt, career, health, family, marriage, stress", extra: ["--relation", "married", "--debt", "yes", "--kids", "yes"] },
  // guide v2 (8 Dec): fictional clients with intake forms (intake/fixtures/*.row.json -> intake_to_args.py -> *.profile.json)
  {"name": "Gate Kiran", "date": "1984-06-12", "time": "09:15", "place": "Indore", "gender": "male", "problems": "business loss, loan pressure, career growth, debt", "extra": ["--relation", "married", "--work", "business", "--kids", "yes", "--debt", "yes", "--notes", "business loss loan pressure career growth", "--preference", "both", "--faith", "hindu", "--minutes", "15", "--budget", "small", "--money-control", "yes", "--intake", path.join(__dirname, "intake/fixtures/kiran.profile.json")]},
  {"name": "Gate Pooja", "date": "1993-02-03", "time": "07:40", "place": "Kanpur", "gender": "female", "problems": "sasural tension, money not saving, savings", "extra": ["--relation", "married", "--work", "homemaker", "--kids", "yes", "--debt", "no", "--notes", "sasural tension money not saving", "--preference", "both", "--faith", "hindu", "--minutes", "15", "--budget", "small", "--money-control", "no", "--intake", path.join(__dirname, "intake/fixtures/pooja.profile.json")]},
  {"name": "Gate Neeti", "date": "1995-09-21", "time": "22:10", "place": "Pune", "gender": "female", "problems": "shaadi mein deri, career growth", "extra": ["--relation", "single", "--work", "job", "--kids", "no", "--debt", "no", "--notes", "shaadi mein deri career growth", "--preference", "both", "--faith", "hindu", "--minutes", "15", "--budget", "small", "--money-control", "yes", "--intake", path.join(__dirname, "intake/fixtures/neeti.profile.json")]},
  {"name": "Gate Ritu", "date": "1987-11-30", "time": "14:20", "place": "Delhi", "gender": "female", "problems": "money, peace of mind, debt", "extra": ["--work", "job", "--kids", "yes", "--debt", "yes", "--notes", "money peace of mind", "--preference", "both", "--faith", "hindu", "--minutes", "15", "--budget", "small", "--money-control", "yes", "--intake", path.join(__dirname, "intake/fixtures/ritu.profile.json")]}];
const BANNED = [/(?<!\()lagna lord/i, /avastha/i, /argala/i, /tajika/i, /muntha/i, /vedha/i, /bindu/i, /antardasha/i, /debilitat/i, /\bcombust/i, /\bis weak\b|\bweak (planet|sign|in)\b/i, /heavier/i,
  /go steady/i, /\[F\d\]/, /gem(stone)?s?\b/i, /sudden loss/i, /hidden enem/i, /\bdeath\b|\bdie\b/i, /divorce/i, /accident/i, /\bundefined\b|\bnull\b|NaN/, /you will\b/i,
  /presses on this area/i, /Ashraf|JAMA|BMJ|QJE/, /servant crushed/i, /\bsilver\b|\bgold\b/i, /For your astrologer/i, /\bdaughter\b/i];
const MUST = [/Dear \w+/, /Traditional astrological reading for guidance\. Not a guarantee/, /14416/, /70429 07118/, /Never borrow/];
let fail = 0; const bad = m => { console.log("FAIL " + m); fail++; };
for (const p of PEOPLE) {
  const out = "/tmp/cgate_" + p.name.replace(/ /g, "_") + ".txt";
  execFileSync("node", [path.join(__dirname, "dist/make_report.js"), "--name", p.name, "--date", p.date, "--time", p.time, "--place", p.place, "--gender", p.gender,
    "--problems", p.problems, "--today", "2026-12-05", "--format", "text", "--out", out, ...p.extra], { stdio: ["ignore", "ignore", "pipe"], env: Object.assign({}, process.env, { KR_FULL: "1" }) });   // gates test the full report (Part 2 behind KR_FULL until judged)
  const full = fs.readFileSync(out, "utf8"), sk = fs.readFileSync(out.replace(/\.txt$/, " (Sakshi guide).txt"), "utf8");
  // one long report (owner 8 Dec 2026): Part 1 plan (phone-reading rules), Part 2 full reading, Part 3 chart and calculations (data only)
  const c3 = full.indexOf("\n# Part 3: Your chart and calculations"), c2 = full.indexOf("\n# Part 2: Your full reading");
  const t = c2 > 0 ? full.slice(0, c2) : c3 > 0 ? full.slice(0, c3) : full, fr = c2 > 0 ? full.slice(c2, c3 > 0 ? c3 : undefined) : "", p2 = c3 > 0 ? full.slice(c3) : "";
  if (!p2) bad(p.name + ": the report has no Part 3 (chart and calculations)");
  // FULL-READING GATE (Batch 0 of the full-report design, reviewed 8 Dec 2026): guide_gate.checkFullReading
  if (/--preference","secular|"secular"/.test(JSON.stringify(p.extra))) { const fr2 = full.split("# Part 2: Your full reading")[1] || ""; const m = fr2.split("# Part 3")[0].replace(/^.*LEFT OUT.*$/gm, "").replace(/no costly puja\w*/gi, "").match(/\b(prayer|chalisa|mantra|stotra|puja|temple|worship|Shivling|Amavasya|Lal Kitab)\b/i); if (m) bad(p.name + ": secular client gets '" + m[0] + "' in Part 2"); }
  { const r = checkFullReading(full); for (const m of r.fails) bad(p.name + ": " + m); if (r.words) console.log(p.name + ": Part 2 " + r.words + " words"); }
  { const r = checkNumerology(full, { required: true }); for (const m of r.fails) bad(p.name + ": numerology: " + m); }
  for (const h of ["Birth details", "Avakahada chakra", "Birth panchang", "Your kundli", "Moon chart", "Bhava Chalit", "Navamsa chart", "House lords", "Divisional charts", "Ashtakavarga", "KP cusps", "Dasha periods", "Sade Sati dates"])
    if (p2 && !p2.includes("# " + h)) bad(p.name + ": Part 3 lacks " + h);
  if (/\b(will|surely|definitely)\b[^.\n]*\b(happen|get|lose|win)\b/i.test(p2)) bad(p.name + ": a prediction line in Part 2 (data only)");
  { const m = p2.match(/(comfortable|good support|popular belief|works quietly|counted as|favours|lucky|auspicious|tradition reads|remedy|you should)/i); if (m) bad(p.name + ": opinion or advice in Part 2 (data only): '" + m[0] + "'"); }
  { const hl = (p2.split("# House lords")[1] || "").split("\n# ")[0].split("\n").filter(l => /^\d+ \|/.test(l)).length; if (p2 && hl !== 12) bad(p.name + ": House lords table has " + hl + " rows, not 12"); }
  { const pv = (p2.split("# Dasha periods")[1] || "").split("\n# ")[0]; if (p2 && !/\| past|Vimshottari/.test(pv)) bad(p.name + ": Part 2 dasha table does not start from birth"); }
  // GUIDE GATE: Sakshi's consultation guide (the live part, before the reference)
  { const g = sk.split("\n# Reference")[0];
    for (const h of ["Read first: safety", "1. Opener", "2. A look back", "3. Who they are", "4. Where they are now", "5. Their worries", "6. What the chart shows that they did not ask", "7. Remedies walk-through", "8. Closing"])
      if (!g.includes("## " + h)) bad(p.name + ": guide lacks '" + h + "'");
    if (!/Tele-MANAS 14416/.test(g) || !/stop the reading/.test(g)) bad(p.name + ": guide lacks the crisis rule");
    if (!/70429 07118/.test(g)) bad(p.name + ": guide closing lacks the CTA");
    const who = (g.split("## 3. Who they are")[1] || "").split("\n## ")[0];
    if ((who.match(/, strength\)/g) || []).length < 2) bad(p.name + ": guide has fewer than 2 strengths");
    if ((who.match(/, habit to watch\)/g) || []).length < 1) bad(p.name + ": guide has no habit to watch");
    // guide v2 (8 Dec): questions fit the client's life facts; no scripted lines outside the safety box
    for (const m of checkGuide(sk)) bad(p.name + ": guide: " + m);
    const na = (g.split("## 6. What the chart shows")[1] || "").split("\n## ")[0].split("(Note)")[0];
    if ((na.match(/^- /gm) || []).length > 2) bad(p.name + ": more than 2 not-asked items");
    if (/^- [^:]*(divorce|separation|accident|death|safety|addiction|grief|children|fertility|intimacy|legal|inheritance|mental)/im.test(na)) bad(p.name + ": a never-raise area in not-asked");
    if (!/What clients often ask/.test(g) || ((g.split("What clients often ask")[1] || "").split("(their tone")[0].match(/^- /gm) || []).length < 5) bad(p.name + ": guide lacks the common client questions");
    const gw = g.split(/\s+/).length; console.log(p.name + ": guide live part " + gw + " words");
    // cap 3,600 (about 6 A4 pages): raised from 3,200 on 6 Dec because the safety scripts added after mock-call safety failures are fixed text on every chart
    if (gw > 3600) bad(p.name + ": guide live part too long (" + gw + " words; cap 3,600, about 6 A4 pages)"); }
  const words = t.split(/\s+/).length;
  if (words > 2800) bad(p.name + ": Part 1 (the plan) too long (" + words + " words; cap 2,800; owner 8 Dec 2026 dropped the 2,600 booklet cap, the full reading is Part 2)");
  if (words < 700) bad(p.name + ": client copy too thin (" + words + " words)");
  // owner 8 Dec 2026: gems only in the why-not section and only as "no <gem> (" (guide_gate.checkWhyNot); other banned words stay banned
  { const r = checkWhyNot(t); for (const m of r.fails) bad(p.name + ": " + m);
    for (const re of BANNED) { const m = (re.source.includes("gem") ? r.rest : t).match(re); if (m) bad(p.name + ": banned wording '" + m[0] + "'"); } }
  for (const re of MUST) if (!re.test(full)) bad(p.name + ": missing " + re);
  const cards = (t.split("# What your chart shows, worry by worry")[1] || "").split(/\n# /)[0].split(/\n## /).slice(1);
  if (!cards.length) bad(p.name + ": no answer cards");
  for (const c of cards) { const ss = c.split(/(?<=[.!?])\s+|\n/).map(x => x.replace(/^\s*\[ \]\s*|^\(Care\)\s*/, "").trim()).filter(x => x.length > 25); if (new Set(ss.map(x => x.slice(0, 30))).size < ss.length) bad(p.name + ": a sentence repeats inside one card: " + c.split("\n")[0]); }
  if (/Months ahead[\s\S]*?\*\*(Love|Health):/.test(t) || /Months ahead[\s\S]*?\n- (Love|Health):/.test(t)) bad(p.name + ": health or love months in the client copy");
  const skHead = sk.split(/\n# /).slice(0, 2).join("\n"); if (/\bnull\b|\bundefined\b|NaN/.test(skHead)) bad(p.name + ": null or undefined in Sakshi's summary page");
  const seen = {}; for (const c of cards) for (const s of c.split(/(?<=[.!?])\s+|\n/).map(x => x.trim()).filter(x => x.length > 40)) { if (seen[s]) bad(p.name + ": sentence repeated across cards: " + s.slice(0, 70)); seen[s] = 1; }
  for (const c of cards) if (!/\[ \]/.test(c)) bad(p.name + ": a card with no step: " + c.split("\n")[0]);
  const letter = t.split("# What your chart shows, worry by worry")[0], nw = (letter.match(/Start this week with (one|two|three) (?:steps?|remed(?:y|ies)):\n\n((?:- .*\n?)+)/) || []);
  if (nw[1] && (nw[2].match(/^- /gm) || []).length !== { one: 1, two: 2, three: 3 }[nw[1]]) bad(p.name + ": page 1 promises " + nw[1] + " steps but lists " + (nw[2].match(/^- /gm) || []).length);
  if (/(Health|Marriage|Children|Mind)[^\n]*tradition reads the phase/i.test(letter)) bad(p.name + ": timing line for health, marriage, children or mind on page 1");
  if (!/not a date when things improve|a reading for guidance, not a guarantee/.test(letter)) bad(p.name + ": page 1 lacks the 'guidance, not a guarantee' line");
  // remedy kinds in Sakshi's copy must also reach the client copy
  for (const [k, reA, reB] of [["Vastu", /Vastu/, /# \d. Your home and Vastu/], ["tree remedy", /Tree remedy/, /Tree remedy/], ["Lal Kitab rin", /Lal Kitab family debt \(rin\)/, /Family debt \(Lal Kitab rin\)/], ["good days to begin", /Good days to begin/, /Good days to begin/], ["Lal Kitab remedy", /Lal Kitab/, /Lal Kitab/]])
    if (reA.test(sk) && !reB.test(t)) bad(p.name + ": " + k + " is in Sakshi's copy but missing from the client copy");
  if (!/Reference: what the report told the client/.test(sk) || !/Left out of the client copy/.test(sk)) bad(p.name + ": Sakshi copy guide lacks the reference summary or the left-out log");
  console.log(p.name + ": " + words + " words, " + cards.length + " answer cards");
}
console.log(fail ? "CLIENT GATE: FAIL (" + fail + ")" : "CLIENT GATE: PASS"); process.exit(fail ? 1 : 0);
