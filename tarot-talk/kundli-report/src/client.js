// ================= client.js : the two copies (client copy + Sakshi's consultation copy) =================
// Built Dec 2026 after the mock-client test (3 readers stopped by page 5-11 of a 44-page report) and the
// editor plan + external review in tarot-talk/kundli-report/CLIENT_COPY.md. The full report is kept, word for
// word, as Sakshi's copy; the client copy is a short letter-style reading built from the same engine output.
// Nothing is dropped silently: every item the relevance filter hides is logged in Sakshi's copy.

const TL_AREA = k => /debt|loan|money|saving|income|kharch|wealth|finance|expens|loss/.test(k) ? "money_debt" : /business|startup|trade/.test(k) ? "business_loss"
  : /career|job|work|promotion|izzat|status|burnout/.test(k) ? "career_job" : /marri|love|shaadi|spouse|partner|romance|separation|divorce/.test(k) ? "marriage_delay"
  : /health|body|sleep|neend/.test(k) ? "health" : /child|kids|santan|conception|pregnan/.test(k) ? "children" : /property|home|house|rent/.test(k) ? "property_home"
  : /abroad|foreign|visa|travel/.test(k) ? "foreign_travel" : /educat|study|exam|padhai|upsc/.test(k) ? "education" : /court|legal|dispute/.test(k) ? "legal_dispute"
  : /stress|mind|mental|peace|anxiety|worry|depress|grief/.test(k) ? "mental_peace" : null;
const GRID_COL = k => /debt|loan|money|saving|income|business|wealth/.test(k) ? "Money" : /marri|love|shaadi|spouse|partner|romance/.test(k) ? "Love"
  : /career|job|work|study|educat|exam/.test(k) ? "Work" : /health|sleep|stress|mind|mental|peace/.test(k) ? "Health" : /family|in_laws|child|home|property|parent/.test(k) ? "Family" : null;
const MIND_KEYS = /stress|mind|mental|anxiety|grief|depress|sleep|loneli|burnout|addiction|nasha|safety|abuse/;

// relevance filter: an item shows only when the person's profile or questions make it relevant
function relevanceRules(prof, keys) {
  const has = re => keys.some(k => re.test(k));
  const money = has(/money|debt|loan|saving|income|business|wealth|scam/), debt = prof.debt === "yes" || prof.debt === true || has(/debt|loan/);
  const married = prof.relation === "married" || prof.relation === "committed", love = has(/marri|love|spouse|romance|partner|intimacy/);
  const business = prof.work === "business" || has(/business|startup/), kids = prof.kids === "yes" || has(/child/);
  return [
    { re: /gambl|betting|speculat|lottery|satta/i, ok: money, why: "gambling lines only when money was asked" },
    { re: /\b(alcohol|meat|eggs?|liquor|tobacco|non-veg)\b/i, ok: has(/addiction|nasha|health/), why: "food and drink rules only when health or addiction was asked" },
    { re: /flirt|affair|loyal|faithful|other (wo)?men/i, ok: married && love, why: "fidelity lines only for a married or committed person asking about the relationship" },
    { re: /\bEMI\b|\bloans?\b|\bdebts?\b/i, ok: debt, why: "loan lines only when the person has loans" },
    { re: /business|\bstock\b|pricing|customers|profit and loss|cash-flow|cash flow/i, ok: business, why: "business lines only for a business owner" },
    { re: /\bwill\b|nominat|legacy|inheritance/i, ok: has(/property|inherit|legal/), why: "will and legacy lines only when property or inheritance was asked" },
    { re: /daughter|sister|\bbua\b|\baunt/i, ok: false, why: "relatives named by tradition (daughter, sister, aunt) may not exist in this person's life" },
    { re: /school|student|fees|children'?s stud/i, ok: kids, why: "school and fee lines only when the person has children" },
    { re: /\b(raise|salary|appraisal|promotion)\b/i, ok: prof.work === "job" || has(/career|job/), why: "salary lines only for someone in a job" },
    { re: /pre-marriage|once a match/i, ok: has(/marri|shaadi/) && prof.relation !== "single", why: "pre-marriage course only once a match is near" },
    { re: /helmet|seat belt|safety gear/i, ok: has(/accident|travel|vehicle|driv/), why: "road-safety lines only when travel or accidents were asked" },
    { re: /\b(workers|employees|staff|government dues)\b/i, ok: prof.work === "job" || prof.work === "business", why: "workplace lines only for someone who works or runs a business" },
    { re: /pregnan|conceiv|fertility/i, ok: prof.kids === "planning" || has(/child|conception/), why: "pregnancy lines only when planning a child" }];
}

const CALC_ONLY = new Set(["identity", "panchang", "chart", "elements", "astro"]);   // wholly in the report's Part 2, so not repeated in Sakshi's note

// Part 2 of the client report: every calculation, as data, no verdicts (AstroSage-style calculation block, shown from birth).
// Readings of these numbers live in Part 1 and in Sakshi's note. Built from the deep pack (K.calc) and the full report.
const OPINION_ROWS = /^(Good solar months to start|Next planet to mature)/;          // advice, not calculation: Sakshi's note keeps them
const unOpinion = x => String(x).replace(/\s*\((comfortable|uncomfortable|strong|weak|good|bad)\)/gi, "");
const HOUSE_PART = ["", "self and body", "family money and speech", "courage and siblings", "home and mother", "children and learning", "debts, disputes and daily work",
  "marriage and partners", "sudden changes and joint money", "luck, teachers and faith", "career and status", "gains and friends", "expenses and foreign links"];
const GLOSSARY = [["Lagna", "the sign rising in the east at your birth; it fixes your 12 houses"], ["Rashi", "your Moon sign"], ["Nakshatra", "the Moon's star, one of 27, each in 4 padas"],
  ["House", "one of 12 parts of life"], ["Lord", "the planet that rules the sign on a house"], ["Exalted / debilitated", "a planet in its highest / lowest sign"],
  ["Combust", "within a few degrees of the Sun"], ["Vargottama", "in the same sign in the birth chart and the Navamsa"], ["R", "retrograde (moving backwards as seen from Earth)"],
  ["D-charts", "each sign divided into finer parts: D9 Navamsa, D10 career and so on"], ["Bhava Chalit", "houses measured from the lagna degree instead of whole signs"],
  ["Yoga", "a classical combination of planets"], ["Ashtakavarga", "benefic points per planet (0-8) and per sign (total SAV)"], ["Dasha", "planet periods: Vimshottari (120 years), Yogini (36 years)"],
  ["Shadbala", "six-fold planet strength, in rupas"], ["Sade Sati", "Saturn's 7.5-year pass over the signs around your Moon"], ["KP", "Krishnamurti system: house cusps with star and sub lords"]];

function chartPart(R, glanceRows, timeCheck, K) {
  const get = id => R.sections.find(s => s.id === id), of = (id, t) => (get(id) ? get(id).blocks.filter(b => b && b.t === t) : []);
  const out = [], add = (id, title, hi, blocks) => { blocks = blocks.filter(Boolean); if (blocks.length) out.push({ id, title, hi, ch: id, eyebrow: "Part 2 · Your chart and calculations", blocks }); };
  const C = (K && K.calc) || {}, CD = R.calcData || {};
  const AB = { Aries: "Ari", Taurus: "Tau", Gemini: "Gem", Cancer: "Can", Leo: "Leo", Virgo: "Vir", Libra: "Lib", Scorpio: "Sco", Sagittarius: "Sag", Capricorn: "Cap", Aquarius: "Aqu", Pisces: "Pis" };
  const fd = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS_FULL[d.getUTCMonth()].slice(0, 3) + " " + d.getUTCFullYear(); };
  add("part2", "Part 2: Your chart and calculations", "भाग 2: कुंडली और गणना", [
    { t: "p", x: "These are the calculations your reading is built from, set out the way an astrologer sees them: from your birth onwards, numbers only. You do not need them to follow your remedies; any astrologer can use them for a second opinion." },
    { t: "kv", rows: GLOSSARY }]);
  add("identity", "Birth details", "जन्म परिचय", [of("identity", "kv")[0], C.birth ? { t: "kv", rows: C.birth } : null, timeCheck]);
  if (C.avakahada) add("avak", "Avakahada chakra", "अवकहड़ा चक्र", [{ t: "kv", rows: C.avakahada }]);
  add("panchang", "Birth panchang", "जन्म पंचांग", of("panchang", "kv"));
  add("kundli", "Your kundli", "जन्म कुंडली", [...(get("chart") ? get("chart").blocks.filter(b => b && b.t === "kundli") : []),
    C.planets ? { t: "table", head: ["Planet", "Sign", "Degree", "House", "R"], rows: C.planets.map(x => [x[0] + " (" + PL_HI[x[0]] + ")", x[1], x[2], x[3], x[4]]) } : of("chart", "table")[0],
    C.planets ? { t: "table", head: ["Planet", "Nakshatra", "Pada", "Star lord", "State"], rows: C.planets.map(x => [x[0], x[5], x[6], x[7], x[8]]) } : null]);
  if (C.moon_houses) add("moonchart", "Moon chart (Chandra kundli)", "चंद्र कुंडली", [{ t: "kundli", title: "Moon chart: your Moon sign as the 1st house", houses: C.moon_houses }]);
  if (C.chalit_houses) add("chalit", "Bhava Chalit chart", "भाव चलित", [{ t: "kundli", title: "Bhava Chalit (equal houses from the lagna degree)", houses: C.chalit_houses },
    { t: "p", x: C.chalit_moved && C.chalit_moved.length ? "Planets that change house in the Chalit: " + C.chalit_moved.map(m => m[0] + " (" + m[1] + " to " + m[2] + ")").join(", ") + "." : "No planet changes house in the Chalit chart." }]);
  if (C.d9_houses) add("d9", "Navamsa chart (D9)", "नवांश", [{ t: "kundli", title: "Navamsa (D9), North Indian style", houses: C.d9_houses }]);
  if (C.house_lords) add("lordsT", "House lords", "भावेश", [{ t: "table", head: ["House", "Part of life", "Sign", "Lord", "Lord in"], rows: C.house_lords.map(h => [h[0], HOUSE_PART[h[0]], h[1], h[2], h[3]]) }]);
  if (C.vargas) {
    const pl = Object.keys(C.vargas), un = new Set(C.unstable || []), hd = d => d + (un.has(d) ? "*" : "");
    const tb = ds => ({ t: "table", head: ["Planet"].concat(ds.map(hd)), rows: pl.map(p => [p === "Lagna" ? "Asc" : p.slice(0, 2)].concat(ds.map(d => AB[C.vargas[p][d]] || ""))) });
    add("vargaT", "Divisional charts (Shodashvarga)", "षोडशवर्ग", [tb(["D1", "D2", "D3", "D4"]), tb(["D7", "D9", "D10", "D12"]), tb(["D16", "D20", "D24", "D27"]), tb(["D30", "D40", "D45", "D60"]),
      un.size ? { t: "note", kind: "info", x: "* These charts change if the birth time is a few minutes off." } : null]);
  }
  const yg = of("yogas", "cards").flatMap(b => b.items).map(c => String(c.h).split(" · "));
  const cancelled = (of("astro", "kv").flatMap(b => b.rows).find(r => r && /^Yogas formed but cancelled/.test(r[0])) || [])[1];
  if (yg.length || cancelled) add("yogasT", "Yogas in your chart", "योग", [{ t: "table", head: ["Yoga", "Weight"], rows: yg.map(y => [y[0], (y[1] || "").replace("popular belief", "popular rule")])
    .concat(cancelled ? String(cancelled).split("; ").map(y => [y, "formed but cancelled"]) : []) }]);
  if (C.bav && C.sav) {
    const P7 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"], SG = Object.keys(AB);
    add("avT", "Ashtakavarga", "अष्टकवर्ग", [{ t: "table", head: ["Sign"].concat(P7.map(p => p.slice(0, 2)), ["SAV"]), rows: SG.map((g, i) => [AB[g]].concat(P7.map(p => C.bav[p][i]), [C.sav[i]])) },
      { t: "p", x: "Planet totals: " + P7.map(p => p.slice(0, 2) + " " + C.bav[p].reduce((a, b) => a + b, 0)).join(", ") + ". SAV total " + C.sav.reduce((a, b) => a + b, 0) + " (average 28 per sign)." }]);
  }
  if (C.kp_cusps) add("kpT", "KP cusps, planets and significators", "केपी", [{ t: "table", head: ["Cusp", "Sign", "Degree", "Star lord", "Sub lord"], rows: C.kp_cusps },
    { t: "table", head: ["Planet", "Sign", "Star lord", "Sub lord"], rows: C.kp_planets },
    C.kp_significators ? { t: "table", head: ["House", "L1", "L2", "L3", "L4"], rows: C.kp_significators } : null,
    C.kp_significators ? { t: "note", kind: "info", x: "L1 planets in the star of the occupants, L2 occupants, L3 planets in the star of the owner, L4 owner." } : null]);
  const ast = of("astro", "kv").flatMap(b => b.rows).filter(r => r && !OPINION_ROWS.test(r[0]) && !/^Yogas formed but cancelled/.test(r[0])).map(r => [r[0], unOpinion(r[1])]);
  if (ast.length) add("astroT", "For your astrologer: technical numbers", "ज्योतिषी के लिए", [{ t: "kv", rows: ast }]);
  const el = of("elements", "bars")[0];
  if (el) add("elementsT", "Element balance", "तत्व", [{ t: "table", head: ["Element", "Points"], rows: el.items.map(x => [x.label, x.value]) }]);
  add("dashaT", "Dasha periods (dates)", "दशा", [CD.dashas && CD.dashas.length ? { t: "table", head: ["Vimshottari", "From", "To", "Age"], rows: CD.dashas.map(d => [(d[4] === "now" ? "Now: " : "") + d[0], d[1], d[2], d[3]]) } : of("dasha", "dasha")[0],
    ...of("dasha", "table"),
    C.yogini && C.yogini.length ? { t: "table", head: ["Yogini", "Lord", "From", "To"], rows: C.yogini.map((y, i) => { const nowIso = new Date().toISOString().slice(0, 10); return [(y[2] <= nowIso && nowIso < y[3] ? "Now: " : "") + y[0] + (i === 0 ? " (balance at birth)" : ""), y[1], i === 0 ? "birth" : fd(y[2]), fd(y[3])]; }) } : null, ...of("dasha", "note")]);
  add("sadeT", "Sade Sati dates", "साढ़े साती", [CD.sade && CD.sade.length ? { t: "table", head: ["Sade Sati", "Your age"], rows: CD.sade.map(x => [(x[2] === "now" ? "Now: " : "") + x[0], x[1]]) } : of("sadesati", "table")[0]]);
  const nums = of("numbers", "cards").flatMap(b => b.items).map(c => String(c.h).match(/^(\w+) (\d+) · (.+)$/)).filter(Boolean);
  if (nums.length) add("numbersT", "Your numbers", "अंक", [{ t: "table", head: ["Number", "Value", "Planet"], rows: nums.map(m => [m[1], m[2], m[3]]) }]);
  return out;
}

function buildClientReport(input) {
  const R = buildReport(input);                       // the full report, kept whole as Sakshi's copy
  const Q = input.problems;
  if (R.error || !Q || !Q.areas || !Q.areas.length || Q.mode === "stop" || R.meta.depth < 4) {
    return { client: R, sakshi: R, note: !Q ? "no questions given: the client copy is the full report" : Q.mode === "stop" ? "safety stop" : "" };
  }
  const K = input.pack || {}, prof = Object.assign({}, input.profile || {}), keys = Q.areas.map(a => a.key);
  const rules = relevanceRules(prof, keys), hidden = [];
  const secular = prof.preference === "secular";
  const keep = (t, where) => { for (const r of rules) if (r.re.test(t) && !r.ok) { hidden.push([where, t, r.why]); return false; }
    if (secular && /prayer|chalisa|mantra|stotra|puja|temple|worship|aarti|arghya|rising sun|hridayam|namah|japa|suktam|sahasranama|shivling/i.test(t)) { hidden.push([where, t, "secular preference"]); return false; } return true; };
  const first = (input.name || "").trim().split(/\s+/)[0] || "";
  const words = input.problemsText ? String(input.problemsText).split(/\s*,\s*/).filter(Boolean) : Q.areas.map(a => a.title.toLowerCase());
  const FQ = {}; for (const f of Q.faults || []) FQ[f.id] = f;
  const phases = K.phases || {}, seenPhase = new Set(), shownSteps = new Set();
  const S = [], sec = (id, title, hi, blocks) => S.push({ id, title, hi, ch: id, blocks: blocks.filter(Boolean) });
  const fmtDay = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS_FULL[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const fmtD = iso => { const d = new Date(iso + "T12:00:00Z"); return MONTHS_FULL[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const PLAIN = { Sun: "confidence and authority", Moon: "mind and feelings", Mars: "energy and drive", Mercury: "communication and skill", Jupiter: "wisdom and good fortune",
    Venus: "love and comfort", Saturn: "duty and slow results", Rahu: "ambition and restlessness", Ketu: "detachment and letting go" };
  const pName = p => PNAME(p) + " (" + PLAIN[p] + ")";
  let nC = { good: 0, mixed: 0, care: 0 };
  const short = a => {
    const sd = a.sides || [], good = sd[0] && sd[0].what, hard = sd[1] && sd[1].what && (words.some(w => /partner/i.test(w)) ? sd[1].what : sd[1].what.replace(/\s*(and|,)\s*partner trouble/i, "")), t = CTONE[a.tone] ? a.tone : "care", i = CTONE[a.tone] ? nC[t]++ % 3 : 0;
    if (!CTONE[a.tone]) return /mental|stress|mind|sleep/.test(a.key) ? "Stress is common and it can be eased. These small steps help the mind settle." : /health|body/.test(a.key) ? "No health verdict here: a doctor always comes first. These everyday steps support your body." : "This is a tender area, so you get care steps here, not a verdict.";
    if (t === "good") return ["Your chart supports this" + (good ? ", especially " + good : "") + ". Keep it steady with the steps below.",
      "This area has real backing in your chart" + (good ? " for " + good : "") + ". The steps below help you use it.",
      "A supported area" + (good ? ": " + good + " comes more easily to you" : "") + ". Do not neglect it."][i];
    if (good && a.title.toLowerCase().split(/[ ,]+/).some(w => w.length > 3 && good.toLowerCase().includes(w))) { /* keep phrase but avoid 'support for family support' */ }
    if (t === "mixed") return [(good && hard ? "Some help, some effort. Your chart backs " + good + "; the work is on " + hard + "." : "Some help, some effort."),
      (good && hard ? "Both sides show here: " + good + " is supported, while " + hard + " needs attention." : "Both sides show here, so steady habits decide the result."),
      (good && hard ? "Half and half: you have backing for " + good + ", and " + hard + " is where the effort goes." : "Half and half, so the steps below tip the balance.")][i];
    return ["This area asks more effort from you than most. It is not a closed door" + (hard ? "; the work is on " + hard : "") + ".",
      "Expect slower results here, so a clear plan matters more than luck" + (hard ? ". Put your effort on " + hard : "") + ".",
      "Your chart asks for patience and structure here" + (hard ? ", especially around " + hard : "") + ". Small steps add up."][i];
  };
  const careTxt = t => t ? t.split(/;\s*/).filter(x => !/^(never|no predict|no explicit|private|say '|support the person|frame as|speak of)/i.test(x.trim())).map(x => cap1(x.trim())).join(". ").replace(/\.?$/, ".") : null;
  const seenWhy = new Set(), TAILS = ["Patience and a practical plan work best here.", "Here steady routine beats quick fixes.", "Slow, regular effort is what moves this area.", "Small, repeated steps count for more here than big moves.", "A written plan you can follow helps most here."]; let nT = 0;
  const why = a => { const ps = (a.faults || []).map(id => FQ[id] && FQ[id].planet).filter(Boolean).slice(0, 2), k = ps.join("+");
    if (ps.length && seenWhy.has(k)) return "The same planets, " + andList(ps.map(p => PNAME(p)), ", ") + ", are behind this one too, so the same patience helps."; seenWhy.add(k);
    return ps.length ? "In your chart " + andList(ps.map(pName), ", ") + (ps.length > 1 ? " are" : " is") + " most involved here. " + (a.tone === "good" ? (ps.length > 1 ? "They help this area." : "It helps this area.") : (TAILS[nT++] || "")) : ""; };
  const phaseLine = a => { const ta = TL_AREA(a.key), ph = ta && phases[ta]; if (!ph || !ph.now) return null;
    if (seenPhase.has(ta)) return "Phase: same as the card above."; seenPhase.add(ta);
    const d = ph.now.direction, n = ph.next;
    let t = "**Phase now** (till " + fmtD(ph.now.end) + "): tradition reads it as " + (d < -0.3 ? "asking extra effort here" : d > 0.3 ? "supporting this area" : "fairly steady for this area") + ".";
    if (n) { const dd = n.direction - d; t += " The next phase (" + fmtD(n.start) + " to " + fmtD(n.end) + ") is read as " + (dd > 0.25 ? "lighter" : dd < -0.25 ? "asking about the same or more effort, so keep the steps going" : "much the same") + "."; }
    return t; };
  const steps = a => { const out = [];
    for (const t of (a.do_first || []).concat(a.live_by || [], a.helps || [])) { if (out.length >= 2 && (a.helps || []).includes(t)) continue; const x = noParen(t); if (shownSteps.has(x)) continue; if (out.length >= 3) { hidden.push([a.title, x, "past the 3-step cap of the card"]); continue; } if (!keep(t, a.title)) continue; out.push(x); shownSteps.add(x); }
    return out; };

  // groups: one card per chart reading (money and debt read the same houses, so they share a card)
  const GK = g => g === "debt" ? "money" : g;
  const groups = [];
  for (const a of Q.areas) { const jd = a.jyotish, k = jd ? GK(jd.group) : "care:" + a.key; let G = groups.find(x => x.k === k);
    if (!G) groups.push(G = { k, areas: [], j: null }); G.areas.push(a); if (jd && (!G.j || jd.group === "debt")) G.j = jd; }
  const LENS = { LEAK: "Leaking", BURN: "Burning", OBSTRUCT: "Blocked", "NOT BUILDING": "Not building" };
  const shownRem = new Set(), weekRem = [], shownLine = new Set(), shownActive = new Set();
  const toneOfG = G => G.areas.some(a => a.tone === "care") ? "care" : G.areas.some(a => a.mismatch) ? "split" : G.areas.every(a => a.tone === "good") ? "good" : CTONE[G.areas[0].tone] ? "mixed" : "careonly";
  const MAXPR = 2, shownPl = new Set(); let prayN = 0, mmSaid = 0;
  // C5: said once, naming every area where the chart reads supportive but the client says it is hard
  const mmAreas = Q.areas.filter(a => a.mismatch).map(a => a.title.toLowerCase());
  const mmText = mmAreas.length ? "Your chart reads " + andList(mmAreas, ", ") + " as supportive, but you say " + (mmAreas.length > 1 ? "they are" : "it is") + " hard right now; the plan goes by what you live." : null;   // B7: at most 2 prayers in the whole client copy, counted here for every card
  const BAL = Q.balance || {}, prayOk = p => !p || !BAL[p] || BAL[p].prayer_ok;
  // P2: the practical step comes first. The plan's own real-world steps (not tied to a planet card) lead the first card.
  const SW = Q.start_with || {}, planSteps = [].concat(SW.weekly || [], SW.once || []).filter(x => !/ card\)$/.test(x) && !/prayer|stotra|chalisa|puja|mantra/i.test(x))
    .sort((a, b) => /emergency|salary|income arrives|budget|cap/i.test(b) - /emergency|salary|income arrives|budget|cap/i.test(a)).map(x => x.replace(/ \((monthly|weekly)\)$/, ""));
  const gCard = G => { const jd = G.j, a0 = G.areas[0], title = G.areas.map(a => a.title).join(" · ");
    for (const a of G.areas) if (jd) for (const t of (a.do_first || []).concat(a.helps || [])) hidden.push([a.title, noParen(t), "practical step: the client copy shows the first one or two under Do first; the rest are in Sakshi's copy"]);
    if (!jd) { const mind = /mental|stress|mind|sleep|grief/.test(a0.key), pl = mind ? "Moon" : "Sun", F = (Q.faults || []).find(f => f.planet === pl), ch = Q.chart_faults && Q.chart_faults[pl];
      const TP = { debilitated: "is in its weakest sign", combust: "sits too close to the Sun", afflicted: "is pressed by a harsh planet", hidden_house: "sits in a hidden house", weak: "has low strength", retrograde: "moves backward" };
      const state = ch && ch.length && TP[ch[0][0]] ? "In your chart the " + pl + " " + TP[ch[0][0]] + ", so it needs this support." : "";
      const sup = mind ? { x: "Support the Moon: water to a Shivling or Om Namah Shivaya on Mondays; time with your mother; keep drinking water clean.", why: "Tradition links the mind to the Moon. " + state }
                       : { x: "Support the Sun: offer water to the rising Sun on Sundays (Aditya Hridayam if you like); keep a fixed wake-up time.", why: "Tradition links the body's vitality to the Sun. " + state };
      const st = steps(a0).filter(x => !/social media/i.test(x)).slice(0, 1);
      const fresh = !shownRem.has(sup.x.split(":")[0]) && prayOk(pl) && prayN < MAXPR;
      if (fresh) { prayN += 1; shownRem.add(sup.x.split(":")[0]); weekRem.push({ text: sup.x, day: mind ? "Monday" : "Sunday", worry: a0.title }); }
      // no prayer allowed here (balance or the 2-prayer cap): the planet still gets its remedy, as steady conduct (review B, round 2)
      const conductSup = mind ? { x: "Steady the Moon: fixed sleep and meal times; a calm talk with someone you trust; time with your mother.", why: "Tradition links the mind to the Moon; a steady routine is its gentlest remedy." }
                              : { x: "Steady the Sun: a fixed wake-up time and a short walk in morning light.", why: "Tradition links the body's vitality to the Sun; a steady morning is its gentlest remedy." };
      const useC = !fresh && !shownRem.has(conductSup.x.split(":")[0]);
      if (useC) shownRem.add(conductSup.x.split(":")[0]);
      return { t: "answer", h: title, hi: a0.hi, tone: "careonly", short: short(a0), rem: fresh ? [sup] : useC ? [conductSup] : [], steps: st, care: careTxt(a0.care) }; }
    const lines = jd.lines.filter(l => { const k = l.short || l.fact; if (shownLine.has(k)) return false; shownLine.add(k); return true; })
      .map(l => "**" + (l.label || LENS[l.lens]) + ":** " + cap1(l.short || l.fact) + "." + (l.active_now && !shownActive.has(l.planet) && shownActive.add(l.planet) ? " " + l.planet + " runs your current period, so tradition reads this line as active now." : ""));
    const side = (jd.side || "").split(/\. You also have |^Your chart has /).filter(Boolean).filter(x => !shownLine.has(x) && shownLine.add(x)).map((x, i, A) => i || !/^a |^Jupiter \(wisdom, children and blessings\) (casting|sitting)/.test(x) ? x : "your chart has " + x).join(". You also have ") || null;
    const rkey = r => r.lk ? "LK" : (r.text.split(/ on |:/)[0].replace(/ with the family/, "")).trim();
    // Batch A1: a planet pressing hardest on these questions (or running the period) without a classical fault line still
    // gets its remedy in the client copy: prayer on its day when it is calmed or built up, never daan; conduct otherwise
    const pc = (Q.faults || []).filter(f => f.kind === "pressure" && (f.touches || []).some(t => G.areas.some(a => a.key === t.area)));
    const runsTxt = f => (f.facts || []).find(x => /runs your current/.test(x));
    const pRem = pc.filter(f => f.worship).map(f => ({ text: f.worship.replace(/\.$/, "") + ".", day: f.day ? f.day + "s" : "", planet: f.planet, answers: null,
      why: f.planet + " presses most here" + (runsTxt(f) ? " and runs your period" : "") + (f.action === "calm" ? "; calmed by prayer only, no daan, so nothing it gives you is given away." : "; a short prayer builds it gently.") }));
    // Batch B: the balance decision per planet. Too much of a planet in the client's own words, a planet at the enough
    // line or a small need: no prayer for it; a restraint line instead. At most 2 prayers in the whole copy (B7).
    const xc = (Q.faults || []).filter(f => BAL[f.planet] && BAL[f.planet].excess && BAL[f.planet].excess.length && (f.touches || []).some(t => G.areas.some(a => a.key === t.area)));
    const xCond = xc.map(f => ({ text: f.remedies[0].text + ((f.remedies.find(r => r.fault === "balance" && r !== f.remedies[0]) || {}).text ? "; " + f.remedies.find(r => r.fault === "balance" && r !== f.remedies[0]).text.replace(/^./, m => m.toLowerCase()) : ""), why: "Your own words show too much " + f.planet + " (" + BAL[f.planet].excess.join(", ") + "), so it gets restraint and a free outlet, not a prayer that would add more." }));
    const pCond = pc.map(f => ({ text: f.remedies[0].text, why: "The steadiest remedy for " + f.planet + "." }));
    const pSeen = new Set();   // one prayer per planet: the balance-led pressure prayer wins over a classical line for the same planet
    const remAll = pRem.concat(jd.remedies).filter(r => !shownRem.has(rkey(r)) && keep(r.text, title) && prayOk(r.planet))
      .filter(r => !r.planet || (!pSeen.has(r.planet) && !shownPl.has(r.planet) && pSeen.add(r.planet))), rem = remAll.slice(0, Math.max(0, MAXPR - prayN));
    prayN += rem.length; rem.forEach(r => r.planet && shownPl.add(r.planet));
    for (const r of jd.remedies.filter(r => !prayOk(r.planet))) hidden.push([title, r.text, "balance: no prayer for " + r.planet + " now"]);
    for (const r of remAll.slice(rem.length)) hidden.push([title, r.text, "past the cap of " + MAXPR + " prayers at a time"]); rem.forEach(r => { shownRem.add(rkey(r)); weekRem.push(Object.assign({ worry: ({ money: jd.group === "debt" ? "money and loans" : "money", business: "business", career: "work", marriage: "marriage", family: "family peace", in_laws: "sasural" })[GK(jd.group)] || G.areas[0].title }, r)); });
    const condAll = xCond.concat(pCond, jd.conduct).filter(c => !shownRem.has(c.text) && keep(c.text, title)), cond = condAll.slice(0, 2);
    for (const c of condAll.slice(2)) hidden.push([title, c.text, "past the 2-line cap for living it from the chart"]); cond.forEach(c => shownRem.add(c.text));
    return { t: "answer", h: title, hi: G.areas.map(a => a.hi).join(" · "), tone: toneOfG(G), diag: lines, side, why: G.areas.some(a => a.mismatch) && !mmSaid++ ? mmText : null,
      rem: rem.map(r => ({ x: r.text, why: r.why })), cond: cond.map(c => ({ x: cap1(c.text), why: c.why })),
      steps: (G === groups[0] ? planSteps.slice(0, 1) : []).concat(xc.map(f => (f.remedies.find(r => /write down|track|note every/i.test(r.text)) || {}).text).filter(Boolean),
        G === groups[0] ? planSteps.slice(1) : [], G.areas.map(a => (a.do_first || [])[0]).filter(Boolean)).map(cap1).filter((x, i, A) => A.indexOf(x) === i).slice(0, 2),
      safe: G.areas.some(a => /debt/.test(a.key)) ? "Saturn rewards order: list every loan with its rate, keep every minimum payment current, put spare money on the costliest loan first and speak to your lender early; free credit counselling is there if it feels like too much. Never skip a payment or borrow for a remedy." : null,
      care: G.areas.map(a => careTxt(a.care)).filter(Boolean)[0] || null };
  };
  const cards = groups.map(gCard);   // gCard counts prayers in prayN (B7)
  for (const c of cards) if (c.care && (c.steps || []).some(x => /doctor/i.test(x)) && /doctor/i.test(c.care)) c.care = null;   // said once per card

  // 1. letter: the chart's answer per worry
  const mindAsked = keys.some(k => MIND_KEYS.test(k));
  const md = Q.period ? Q.period.replace(/^Your period now:\s*/, "").replace(/\.$/, "") : "";
  const anyPh = Object.values(phases).find(p => p && p.now), whenLines = [], wSeen = new Set();
  for (const a of Q.areas) { const ta = TL_AREA(a.key), ph = ta && phases[ta]; if (!ph || !ph.now || wSeen.has(ta)) continue; wSeen.add(ta);
    if (/health|marriage|children|mental/.test(ta)) { hidden.push(["where you are now", ph.name + " phase reading", "no timing for health, marriage, children or the mind in the client copy"]); continue; }
    const d = ph.now.direction;
    if (whenLines.length < 3) whenLines.push("**" + cap1((prof.debt === "no" && !keys.includes("debt_loans") ? ph.name.replace(/\/debt$/, "") : ph.name).replace("/", " and ")) + ":** tradition reads the phase till " + fmtD(ph.now.end) + " as " + (d < -0.3 ? "asking more effort" : d > 0.3 ? "supportive" : "fairly steady") + " here."); }
  const WARM = [[/marriage_timing/, "Waiting is hard, and it says nothing about your worth."], [/marital|love/, "Every close relationship goes through tired phases."],
    [/in_laws/, "Sasural tension is one of the most common worries we hear."], [/debt/, "Loans feel heavy, and your chart shows where the pressure comes from."],
    [/business/, "Many businesses go through a loss phase."], [/saving|expens|money/, "When money does not stay, the chart usually shows where it slips away."],
    [/career|job/, "Growth at work has its own houses in the chart."], [/family/, "Family peace has its own houses in the chart."]];
  const helper = K.strength && K.strength.helper;
  const letterLine = (G, c) => { const a0 = G.areas[0], w = (WARM.find(x => G.areas.some(a => x[0].test(a.key))) || [])[1];
    if (!G.j) return "**" + c.h + ":** " + short(a0);
    const l = G.j.lines;
    return "**" + c.h + ":** " + (w ? w + " " : "") + (l.length ? "Your chart shows: " + l.slice(0, 1).map(x => "**" + (x.label || LENS[x.lens]).toLowerCase() + "**, " + (x.short || x.fact)).join("; ") + "." : "No strong fault line shows here.") +
      (c.side ? " On your side: " + (/^(Your|A |The )/.test(c.side) ? c.side.charAt(0).toLowerCase() + c.side.slice(1) : c.side) + "." : ""); };
  const week = [], firstStep = ((cards.find(c => c.steps && c.steps.length && c.rem && c.rem.length) || {}).steps || [])[0];
  for (const r of weekRem) { if (week.length >= 3) break; if (!week.some(x => x.planet === r.planet)) week.push(r); }
  sec("letter", "Your reading", "आपकी रीडिंग", [
    { t: "p", x: "Dear " + (first || "friend") + "," },
    { t: "p", x: "You asked about **" + andList(words, ", ") + "**. I have read your chart for exactly these. Here is what it shows for each: where things leak, burn, get blocked or do not build, and what is on your side." },
    { t: "list", items: groups.map((G, i) => letterLine(G, cards[i])) },
    (week.length || firstStep) ? { t: "p", x: "**Start this week with " + (firstStep ? "one practical step" + (week.length ? " and " : "") : "") + ["", "one remedy", "two remedies", "three remedies"][week.length] + ":**" } : null,
    (week.length || firstStep) ? { t: "list", items: (firstStep ? ["First: " + firstStep.replace(/\.$/, "")] : []).concat(week.map(r => (r.worry ? "For " + r.worry.toLowerCase() + ": " : "") + r.text.replace(/\.$/, ""))) } : null,
    { t: "p", x: "**Where you are now:** your chart is in its " + md + " phase" + (anyPh ? " until " + fmtD(anyPh.now.end) : "") + "." + (whenLines.length ? " How tradition reads it for your questions:" : "") },
    whenLines.length ? { t: "list", items: whenLines } : null,
    { t: "p", x: "This is a reading, not a date when things improve, and I cannot tell you when a problem will clear. Our own tests found that astrological timing does not beat chance. Sakshi can talk timing through with you." },
    { t: "p", x: "Please read this as guidance, not a verdict. — Sakshi" },
    { t: "note", kind: "info", x: "This is traditional guidance for reflection. It is not a tested forecast, and not medical, legal or financial advice." }]);

  // 2. answer cards
  sec("answers", "What your chart shows, worry by worry", "आपके सवाल", [{ t: "answers", items: cards },
    { t: "p", x: "**How the remedies work:** tradition supports a planet that works for your chart (its prayer on its own day, and honouring what it stands for) and calms a planet that troubles it (its prayer, and small giving of its things). Lal Kitab adds a remedy for a planet in a particular house. Living a planet's virtue is counted as the steadiest remedy of all." },
    { t: "note", kind: "info", x: "These readings and remedies follow classical Jyotish and Lal Kitab tradition. Our own tests found that astrological timing does not beat chance, so read them as guidance for where to put your effort." }]);

  // 3. remedy week: every remedy shown, by its day, plus the chart conduct for every day
  const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const PRAYERS = ["Om Namah Shivaya", "Aditya Hridayam", "Hanuman Chalisa", "Sri Suktam", "Vishnu Sahasranama", "Durga Chalisa", "Rin Mochan"];
  const byDay = {}; for (const r of weekRem) { const d = DAYS.find(x => (r.day || "").startsWith(x)) || DAYS.find(x => (r.text || "").includes(x)), L = (byDay[d || "Any day"] = byDay[d || "Any day"] || []);
    const pr = PRAYERS.filter(w => r.text.includes(w)); if (pr.length && pr.every(w => L.some(x => x.includes(w)))) continue; L.push(r.text.replace(/\.$/, "")); }
  const lkRows = (byDay["Any day"] || []).filter(x => /^Lal Kitab/.test(x));     // Lal Kitab house remedies: shown with family, ancestors and nature
  if (byDay["Any day"]) { byDay["Any day"] = byDay["Any day"].filter(x => !/^Lal Kitab/.test(x)); if (!byDay["Any day"].length) delete byDay["Any day"]; }
  if (secular) for (const x of lkRows) hidden.push(["remedies", x, "secular mode: Lal Kitab folk remedies are left out of the reading"]);
  const condAll = cards.flatMap(c => (c.cond || []).map(x => x.x));
  const REM = "Part 1 · Your remedies";
  // Remedy chapter order (owner, 6 Dec): 1 prayer and giving by day, 2 living it every day, 3 home and Vastu (fresh page, every planet behind the worries),
  // 4 family, ancestors and nature (Lal Kitab), 5 good days to begin and act, 6 rules and the 43-day check. Each kind appears once.
  sec("plan", "Your remedy week: prayer and giving", "उपाय का सप्ताह", [
    { t: "p", x: "Each planet has its own day: say its prayer then, and give a little of its things where shown." },
    { t: "p", x: "**Before you start:** give each worry a score from 0 to 10 and note it down. Never borrow, or pay big money, for any remedy; small giving within your means is what tradition asks." },
    { t: "list", items: DAYS.concat(["Any day"]).filter(d => byDay[d]).map(d => "**" + d + ":** " + byDay[d].join("; ")) },
    { t: "p", x: "Stay calm; a prayer can also be said silently." }]);
  if (condAll.length) sec("daily", "Living it every day", "रोज़ का आचरण", [
    { t: "p", x: "Tradition counts living a planet's virtue as the steadiest remedy. From your chart:" },
    { t: "list", items: condAll }]);
  S.filter(x => ["plan", "daily"].includes(x.id)).forEach(x => x.eyebrow = REM);

  // 3b. home, Vastu and family remedies for the same planets (nothing from the full report's remedy chapter is dropped)
  const fp = []; for (const c of groups) for (const l of (c.j ? c.j.lines : [])) if (!fp.includes(l.planet)) fp.push(l.planet);
  const homeAll = fp.filter(p => VASTU_TIP[p]), homeP = homeAll.slice(0, 6);
  for (const p of homeAll.slice(6)) hidden.push(["home (Vastu)", "Vastu for " + p + " (" + DIRECTION[p] + "): " + VASTU_TIP[p], "past the 6-planet cap; the six planets most behind the worries are shown"]);
  const LENSV = { LEAK: "drains", BURN: "burns", OBSTRUCT: "blocks", "NOT BUILDING": "holds back" };
  const lineOfP = p => { for (const c of groups) for (const l of (c.j ? c.j.lines : [])) if (l.planet === p) return { l, w: l.about || c.areas[0].title.toLowerCase() }; return null; };
  const VT = p => BAL[p] && BAL[p].excess && BAL[p].excess.length ? "keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];   // B1
  const vastu = homeP.map(p => { const x = lineOfP(p); return "**" + DIRECTION[p] + ", for " + p + ":** " + VT(p) +
    " (" + p + " " + (x ? (x.l.verb ? x.l.verb.replace("%", "your " + x.w) : LENSV[x.l.lens] + " your " + x.w) : "is behind your questions") + ".)"; });
  const ruler = K.ruling_planet || ((R.sections.find(x => x.id === "basics") || { blocks: [] }).blocks.flatMap(b => (b && b.rows) || []).map(r => /ruling planet/i.test(r[0]) && String(r[1]).split(" ")[0]).find(Boolean));
  if (ruler && VASTU_TIP[ruler] && !homeP.includes(ruler)) vastu.push("**" + DIRECTION[ruler] + ", for " + ruler + " (your ruling planet):** " + VT(ruler));
  if (vastu.length) sec("vastu", "Your home and Vastu", "घर और वास्तु", [
    { t: "p", x: "Tradition gives each planet a direction of the home. Set right the directions of the planets behind your worries, one corner at a time:" },
    { t: "list", items: vastu }, { t: "note", kind: "info", x: "No breaking walls and no costly changes: cleaning, light, order and repair are the remedy." }]);
  const home = [];
  const rel = homeP.filter(p => LK_REL[p]);
  if (!secular && rel.length) home.push("**Family ties (Lal Kitab):** " + rel.map(p => p + " is tied to " + LK_REL[p]).join("; ") + ". Keep those bonds warm; a kind word or visit is the remedy.");
  if (!secular && lkRows.length) home.push("**Lal Kitab remedy (43 days):** " + lkRows.map(x => x.replace(/^Lal Kitab, /, "")).join("; ") + ". Do this 43-day remedy alone, without another Lal Kitab house remedy alongside.");
  if (!secular && K.lal_kitab_rin && K.lal_kitab_rin.length) { const byRem = {}; for (const r of K.lal_kitab_rin) { const k = r.remedy.replace(/\s*\(Lal Kitab practice\)/, "").replace(/^family remedy:\s*/i, ""); (byRem[k] = byRem[k] || []).push(r.rin + " (" + r.planets.join(" and ") + ")"); }
    home.push("**Family debt (Lal Kitab rin):** " + Object.entries(byRem).map(([k, v]) => v.join(" and ") + ": " + k).join("; ") + ". This is folk tradition, done once, small and shared."); }
  if (!secular && K.trees) home.push("**Tree remedy:** your birth-star tree is " + K.trees.birth_star_tree + (homeP.length ? "; the trees for the planets above are " + homeP.map(p => p + ": " + String(K.trees.planet_trees[p] || "").split(" (")[0]).filter(x => !/: $/.test(x)).join(", ") : "") + ". Plant or adopt one and water it regularly.");
  if (home.length) sec("home", "Family, ancestors and nature", "परिवार, पितर और प्रकृति", [{ t: "list", items: home }]);
  S.filter(x => ["vastu", "home"].includes(x.id)).forEach(x => x.eyebrow = REM);
  { const v = S.find(x => x.id === "vastu"); if (v) v.newPage = true; }

  // 4. planets in two lines (max three) + the support planet
  const pf = (Q.faults || []).slice(0, 3);
  sec("planets", "Your planets in two lines", "आपके ग्रह", [{ t: "list", items: pf.map(f => {
    const m = (f.means || [])[0], part = m && m.your_part;
    return "**" + cap1(PNAME(f.planet)) + "** stands for " + PL_KEY[f.planet] + ". Tradition reads that in your chart it " + (f.types.includes("combust") ? "sits right next to the Sun, so its results come quietly and need patience" : f.types.includes("debilitated") ? "is in a sign where it works slowly; results come after effort" : f.types.includes("hidden_house") ? "sits in a hidden part of the chart, so its gifts show late" : "asks a little care") + (part ? ". What it asks of you: " + part + "." : ".");
  }).concat(helper && !pf.some(f => f.planet === helper) ? ["**" + cap1(PNAME(helper)) + "** is your strongest support. It stands for " + PL_KEY[helper] + "; time given to these recharges you when other things feel slow."] : []) }]);

  // 6. months ahead, labelled honestly (shared by everyone with the same Moon sign)
  const gridS = R.sections.find(s => s.blocks.some(b => b.t === "grid")), gridB = gridS && gridS.blocks.find(b => b.t === "grid");
  if (gridB) {
    const cols = [...new Set(keys.map(GRID_COL).filter(c => c && c !== "Health" && c !== "Love"))].slice(0, 2);   // no health or marriage timing in the client copy
    const items = cols.map(cn => { const ci = gridB.cols.indexOf(cn); return ci < 0 ? null : { cn, light: gridB.rows.filter(r => r.cells[ci] === "good").map(r => r.label), slow: gridB.rows.filter(r => r.cells[ci] === "care").map(r => r.label) }; }).filter(Boolean);
    const yr = ((gridS.title + " " + gridS.blocks.filter(b => b.t === "p").map(b => b.x).join(" ")).match(/\b20\d\d\b/) || [R.meta.year])[0];
    const useful = items.filter(i => i.light.length >= 2 && i.light.length <= 8);
    for (const i of items) if (!useful.includes(i)) hidden.push(["months ahead", i.cn + ": " + i.light.length + " lighter months", "left out: too few or too many lighter months to help pacing"]);
    if (useful.length) sec("months", "Months ahead", "आने वाले महीने", [
      { t: "list", items: useful.map(i => "**" + i.cn + ":** " + (i.light.length ? "lighter months in " + yr + ": " + i.light.join(", ") : "no month stands out as lighter") + (i.slow.length ? "; slower months " + i.slow.join(", ") + " (keep plans simple then)" : "") + ".") },
      { t: "note", kind: "info", x: "These months come from the planets' movement over your Moon sign, so everyone with your Moon sign shares them. Use them for pacing only, not for money or health decisions." }]);
  }

  { const bk = R.sections.find(x => x.id === "basics"), kvb = bk && bk.blocks.find(b => b && b.t === "kv"), pls = S.find(x => x.id === "planets");
    if (kvb && pls) pls.blocks.push({ t: "kv", rows: kvb.rows.map(r => { if (!/Colour/.test(r[0]) || !/\b(silver|gold)\b/i.test(r[1])) return r;
      hidden.push(["planets", r[0] + ": " + r[1], "metal names (silver, gold) are kept out of the client's reading; the colour row shows the rest"]);
      return [r[0], r[1].split(/,\s*/).filter(c => !/\b(silver|gold)\b/i.test(c)).join(", ")]; }).filter(r => r[1]) }); }
  // 6b. good days to act: elective timing for the step each worry asks for (Muhurta tradition), never for health, marriage, children or the mind
  const dayStr = d => { const x = new Date(d.date + "T12:00:00Z"); return d.vara.slice(0, 3) + " " + x.getUTCDate() + " " + MONTHS_FULL[x.getUTCMonth()].slice(0, 3) + (d.window ? ", " + d.window.replace(/\s*\(?(Labh|Amrit|Shubh|Char|Mars hour)\)?$/, "").trim() : ""); };
  const tasks = [], seenT = new Set();
  for (const a of Q.areas) { const t = a.task_days; if (t && t.dates.length && !seenT.has(t.task)) { seenT.add(t.task); tasks.push(t); } }
  const taskDates = new Set(tasks.flatMap(t => t.dates.map(d => d.date)));
  const WDAY = { Sun: "Sunday", Moon: "Monday", Mars: "Tuesday", Mercury: "Wednesday", Jupiter: "Thursday", Venus: "Friday", Saturn: "Saturday", Rahu: "Saturday", Ketu: "Tuesday" };
  const noDay = K.remedy_start ? fp.slice(0, 3).filter(p => K.remedy_start[p] && !K.remedy_start[p].date) : [];
  for (const p of noDay) hidden.push(["good days", p + " remedies", "no " + WDAY[p] + " in the next 60 days passed every check (waxing Moon, good star for the person, no Rikta tithi, bad yoga, Bhadra or eclipse); the client copy says any " + WDAY[p] + " at sunrise"]);
  const startRow = K.remedy_start ? fp.slice(0, 3).filter(p => K.remedy_start[p] && K.remedy_start[p].date).map(p => p + ": " + dayStr({ date: K.remedy_start[p].date, vara: K.remedy_start[p].vara, window: (K.remedy_start[p].time || "").replace(/\s*\(.*\)$/, "") })) : [];
  if (tasks.length || startRow.length || noDay.length) sec("days", "Good days to begin and to act", "शुभ दिन", [
    { t: "list", items: (startRow.length || noDay.length ? ["**Good days to begin your remedies** (each planet's own day and hour): " + startRow.concat(noDay.map(p => p + ": any " + WDAY[p] + " at sunrise")).join("; ") + "."] : []).concat(tasks.map(t => "**" + t.label + ":** " + t.dates.map(dayStr).join("; ") + ". Why: " + t.rule + "." + (t.avoid ? " " + t.avoid : ""))) },
    { t: "note", kind: "info", x: "Good days help the start; they do not decide the result. Your steady effort does." + (Q.live_place ? " Times for " + Q.live_place + "." : "") }]);

  // 7. care box (gentle, after the answers)
  if (mindAsked) sec("care", "Looking after yourself", "अपना ध्यान", [{ t: "p", x: "Stress shows up in the body and the mind, and it is common. Talking to someone you trust helps. If it ever feels too heavy, you do not have to carry it alone: Tele-MANAS **14416** is free and open day and night." }]);

  // 8. chart at a glance, 9. birth time (soft), 10. talk to Sakshi
  const idB = R.sections.find(s => s.id === "identity"), kv = idB && idB.blocks.find(b => b.t === "kv"), kd = R.sections.flatMap(s => s.blocks).find(b => b.t === "kundli");
  const rows = kv ? kv.rows.filter(r => /Lagna|Moon sign|Birth star/.test(r[0])) : [];
  if (md) rows.push(["Phase now", md + (anyPh ? ", until " + fmtD(anyPh.now.end) : "")]);
  const timeCheck = (K.birth_time && !K.birth_time.lagna_stable) || rows.some(r => /Lagna/.test(r[0]) && (m => m && (+m[1] < 3 || +m[1] > 27))(String(r[1]).match(/([\d.]+)°/))) ? { t: "p", x: "**One small check:** your rising sign sits close to a boundary, so a few minutes' difference in birth time can change some details. If your hospital record shows a different time, message us and Sakshi will re-check it free." } : null;
  sec("talk", "Talk to Sakshi", "साक्षी से बात करें", [{ t: "p", x: "Message Sakshi if you want to go deeper on timing, if your birth time differs, or if nothing eases by day 30. You can write: \"Hi Sakshi, I am " + (first || "…") + ", I got my report about " + words[0] + ". Can we talk?\"" },
    { t: "note", kind: "info", x: "Feeling very low or unsafe at any time? Tele-MANAS 14416 (free, day and night). Emergency: 112." }]);

  const FB = (Q.start_with && Q.start_with.fallback) || {};
  const datesC = (FB.dated || []).filter(e => e.plain).map(e => "**" + fmtDay(e.date) + ":** " + e.plain).filter((x, i, A) => A.indexOf(x) === i).slice(0, 5);
  sec("rules", "Rules and your 43-day check", "नियम और 43 दिन", [
    { t: "list", items: ["Never borrow for a remedy (see the start of your remedy week)."].concat((Q.must || []).filter((x, i, A) => A.indexOf(x) === i).filter(x => !/Tele-MANAS|112|borrow|rituals/i.test(x))) },
    { t: "p", x: "**Day 43 check:** score each worry from 0 to 10 again after 43 days, and message Sakshi with both numbers." },
    // Batch C: the money measure and the dates when the plan is re-checked (a swap, never an addition); not a forecast
    (FB.measure && FB.measure.main !== "a 0-10 rating for each worry") ? { t: "p", x: "**What to measure:** " + FB.measure.main + "; it is working when " + FB.measure.working + "." } : null,
    (FB.triggers || []).length ? { t: "p", x: "**Stop and get free help first** if any of these happens: " + FB.triggers.map(t => t.replace(/^Worse: /, "").replace(/\. Then stop new steps and get free financial counselling first \(.*\)\.$/, " (then see free financial counselling at your bank).").replace(/^Too much (\w+) again: if /, "if your ").replace(/drop anything \w+-flavoured from the plan and tighten the limit you set\./, "drop anything that feeds it and tighten your limit.")).join(" Also: ") } : null,
    datesC.length ? { t: "p", x: "**Dates to re-check your plan** (a change of phase, not a prediction; nothing is added on these dates):" } : null,
    datesC.length ? { t: "list", items: datesC } : null,
    // Batch D: the plan code (only with consent) for the day-30 check-in, and the report version
    { t: "p", x: (Q.plan_code ? "**Your plan code:** " + Q.plan_code + " (use it on the day-30 check-in form). " : "") + "Report version " + (Q.version || BUILD_INFO).engine + " (" + (Q.version || BUILD_INFO).git + ")." }]);
  S.filter(x => ["days", "rules"].includes(x.id)).forEach(x => x.eyebrow = REM);
  { const ORD = ["letter", "answers", "plan", "daily", "vastu", "home", "days", "rules", "planets", "months", "care", "talk"];
    S.sort((a, b) => (ORD.indexOf(a.id) + 1 || 99) - (ORD.indexOf(b.id) + 1 || 99)); }
  { let n = 0; for (const x of S) if (x.eyebrow === REM) x.title = (++n) + ". " + x.title; }
  for (const x of S) x.eyebrow = x.eyebrow || "Part 1 · Your reading";
  // PART 2: the chart and its calculations, data only (AstroSage-style calculation block). Readings of these stay in Part 1 and Sakshi's note.
  S.push(...chartPart(R, rows, timeCheck, K));
  R.warnings = R.warnings.filter(w => !/lagna|boundary|birth time/i.test(w));   // the soft check above replaces the page-1 warning
  const client = { version: R.version, meta: Object.assign({}, R.meta, { scopeLabel: "Your personal reading", copy: "client" }), warnings: R.warnings, sections: S, chapters: {} };

  // Sakshi's consultation guide (owner 6 Dec; design reviewed): the live call first, then the reference
  const GD = Q.guide || {}, GP = GD.personality || {}, HW = HOUSE_PART;
  const say = (x) => "**Say:** " + x, ask = (x) => "**Ask:** " + x, basis = (x) => "**Chart basis:** " + x, avoid = (x) => "**Avoid:** " + x;
  const persona = typeof PERSONA !== "undefined" ? PERSONA : null;
  const giftOf = p => ({ Sun: "clarity, dignity, integrity", Moon: "empathy, memory, nurture", Mars: "courage, energy, skill with hands", Mercury: "wit, speech, numbers, adaptability",
    Jupiter: "wisdom, faith, generosity", Venus: "charm, taste, love, diplomacy", Saturn: "patience, discipline, justice", Rahu: "ambition, innovation, foreign links", Ketu: "intuition, focus, freedom from greed" })[p];
  const QA = { all: [["When will it get better?", "I won't give you a date I can't stand behind. Your chart shows where the strain comes from; that is where we work. Score it now and again at day 43, and we adjust."],
      ["(asked again) But when?", "Waiting is the hardest part. Let's look at what you can move this month: the good days in your report and your first score."],
      ["(a third time) You must know something.", "Honestly: our own tests found that period dates do not beat chance, so I won't hand you one. A period change is a change of phase, not a promise. What to watch: your 0-10 score and one concrete sign (a payment cleared, a call returned). We review together at day 43."],
      ["Will it happen at all?", "Nothing in your chart closes this door. I can't promise when; I can show you what supports it and what to work on, and we review the signs together."],
      ["Why 43 days?", "Tradition gives a remedy about 40 days to settle (43 in Lal Kitab): long enough to feel a change, short enough to change course."],
      ["I already do this prayer.", "Then keep it; it counts. Add only the one for the planet you are not doing yet."],
      ["That's generic. Prove it.", "Fair. Don't trust me on the future; test me on the past. (If the look-back in section 2 is done, ask them to name one big year in their life and read that period's planets from the reference; say plainly if it misses.)"],
      ["Is this my fault, or my karma?", "No. The chart shows pressures, not blame. What you do from here is what counts."],
      ["Then whose fault is it?", "No one has to be guilty for this to be hard. We look at what can ease it."],
      ["I can't read Sanskrit prayers.", "Then say the deity's name with folded hands, or light a diya and sit quietly for five minutes on that day. The intention is the remedy."],
      ["Will the remedy surely work?", "Remedies support your own effort; they are not a guarantee. We check honestly at day 43 and change the plan if it is not helping."]],
    money: [["Should I take another loan to clear this one?", "That is a money decision: free help first at your district's Financial Literacy Centre, a paid adviser only if needed. From the chart side: never borrow for a remedy, and tradition keeps Tuesdays for repaying, not borrowing."]],
    business: [["Should I close or change the business?", "That decision is yours, with your accountant's numbers. The chart shows where it leaks and what supports it, so you decide with clearer eyes."]],
    career: [["Should I change my job now?", "The report gives good days to start; the decision itself stays yours, weighed with the facts of the offer."],
      ["I'm looking for a job. When will I get one?", "I can't promise a date. Your report gives good days to send applications; send them on those days and keep going between them."]],
    marriage: [["Is my husband/wife the problem?", "The chart shows the relationship area, not a guilty person. We work on what you can change from your side."], ["Will my marriage break?", "I never predict separation. The chart shows where the strain comes from and what helps. If there is any danger at home, safety and help come first."]],
    family: [["Why is there no peace at home?", "Your chart shows which planets press on home life; the remedies and the Vastu page work on exactly those."]],
    in_laws: [["Will the sasural ever accept me?", "I won't predict people's hearts. The chart shows the strain and the steps that ease it; small consistent steps change the air at home."]],
    care: [["Is something wrong with my health?", "I never read illness from a chart; please see a doctor for anything that worries you. The chart only offers support for your routine."]] };
  const AV = { all: "no dates as promises, no 'bad time', no fear, no 'karma'", money: "no loan, investment or tax advice", business: "no closing or investing advice", marriage: "never predict divorce, affairs or delay as fate; never blame the spouse ('the marriage area', not 'your husband')",
    in_laws: "never blame a person; say 'the relationship area', not 'your mother-in-law'", family: "never blame a family member", care: "no diagnosis, no 'you will fall ill', doctor or counsellor first" };
  const FT = { debilitated: "in its weakest sign", combust: "too close to the Sun", afflicted: "pressed by a harsh planet", hidden_house: "in a hidden house (6, 8 or 12)", hard_lord: "rules a hard house", retrograde: "retrograde", weak: "low strength", overbright: "very strong, can overdo" };
  const GG = []; const gsec = (id, title, blocks) => GG.push({ id: "g_" + id, ch: "guide", title, hi: "", blocks: blocks.filter(Boolean) });
  gsec("rules", "Read first: safety and how to use this guide", [
    (Q.start_with && Q.start_with.money_control_note) ? { t: "note", kind: "warn", x: "They said someone else decides their money. Ask privately whether they are safe at home before any money step; the plan holds back steps that move money. " + (String(Q.gender || "").toLowerCase().startsWith("m") ? "Share 112 if they are in danger." : "Share 181 (Women Helpline, free, 24x7) and 112 privately, never in a printed report.") } : null,
    { t: "p", x: "Report version " + (Q.version || BUILD_INFO).engine + " (" + (Q.version || BUILD_INFO).git + ")" + (Q.plan_code ? ", plan code " + Q.plan_code : "") + "." },
    { t: "note", kind: "warn", x: "If the client mentions self-harm, abuse or danger at any point: stop the reading. Say: \u201cThank you for telling me. I'm glad you did. Are you safe right now? Are you having thoughts of hurting yourself?\u201d If yes or unsure: give Tele-MANAS 14416 (free, 24x7) or 112, ask who can be with them now, and stay on the line until they have someone. If they say \u201cI didn't mean it\u201d: still share 14416 and 112 gently, and ask: \u201cWho is with you right now? Who can be with you tonight?\u201d Agree one named person they will call or sit with, and check in again the same day (a message within a few hours), not tomorrow. If they are alone and very low, or sleeping only a few hours, stay on the call until that person is reached or call 112 with them. Then offer to finish the reading another day at no cost. After a crisis: no not-asked areas, no fees, no offers. Never answer 'is it my fault?' with karma." },
    { t: "list", items: ["**Abuse at home:** if they describe being hit, threatened, locked in, their money or phone taken, or daily humiliation they cannot escape, ask privately: \u201cAre you safe at home?\u201d Share 181 (women's helpline) and 112, and offer to send the numbers in a private message.",
      "**If they want to carry on after a disclosure:** continue gently, but skip not-asked areas and any fees; end with the helpline again.",
      "**A distress score of 8 or more out of 10, or low mood:** name it kindly, share Tele-MANAS 14416, and agree a check-in message the same day. No \u20b999 offer in this call.",
      "**\u201cI'm not mental\u201d:** \u201cOf course not. Strong people use these lines too; it is like a doctor for the mind.\u201d",
      "**Privacy:** keep what they share private. If there is a risk to life, gently encourage them to tell one person close to them."] },
    { t: "p", x: "**If they sound low but not in danger:** slow down. Ask how they are sleeping and eating, and who they talk to. Mention Tele-MANAS 14416 as a free option, without pressure. Keep remedies light." },
    { t: "p", x: "Each topic opens with **Ask** (let them speak first), then **Say** (a short line, only after they answer), **Chart basis** (for you, never read aloud) and **Avoid**. If they say 'that's not me': thank them, ask what is true, write it in the notes box, and do not use that point again later in the call (in the closing, use their own words from the notes box instead). Never defend the chart." },
    { t: "kv", rows: [["Notes: rejected or corrected points", "................................................................"], ["Notes: their own words that matter", "................................................................"]] },
    { t: "kv", rows: [["30-minute plan", "Opener 2 · Look back 3 · Who they are 5 · Now 2 · Their worries 12 · Not asked 2 · Remedies 3 · Close 1"]] }]);
  const profW = [input.relation, input.work, input.kids && input.kids !== "no" ? "children: " + input.kids : null, input.debt === "yes" ? "has loans" : null].filter(Boolean);
  const IN = input.intake;
  const formFacts = IN ? [["Lives in", IN.lives_in], ["Relationship", IN.relationship + (IN.married_since ? " (since " + IN.married_since + ")" : "")], ["Lives with", (IN.lives_with || []).join(", ")],
    ["Children", IN.children + (IN.children_ages ? " (" + IN.children_ages + ")" : "")], ["Parents", "mother " + (IN.mother || "?").toLowerCase() + ", father " + (IN.father || "?").toLowerCase()],
    ["Siblings", (IN.siblings || []).join(", ")], ["Work", IN.work + (IN.business && IN.business.kind ? ": " + IN.business.kind + (IN.business.since ? " since " + IN.business.since : "") + (IN.business.partners ? ", " + IN.business.partners.toLowerCase() : "") + (IN.business.closed ? ", closed " + IN.business.closed : "") : IN.job && IN.job.field ? ": " + IN.job.field : "")],
    ["Money", "income from " + (IN.income_from || []).join(", ").toLowerCase() + "; loans: " + (IN.loans || []).join(", ").toLowerCase() + "; main worry: " + (IN.money_worry || "").toLowerCase()],
    ["Home", IN.home + ((IN.home_plans || []).length && IN.home_plans[0] !== "None" ? "; plans: " + IN.home_plans.join(", ").toLowerCase() : "")],
    ["Open matters", (IN.open_matters || []).join(", ")], ["Health", (IN.health || []).join(", ")], ["Birth time from", IN.birth_time_source],
    ["Life events", (IN.life_events || []).join("; ")], ["Good outcome they want", (IN.worries || []).map(w => w.good_outcome).filter(Boolean).join(" | ")],
    ["Anything else", IN.anything_else]].filter(r => r[1] && !/^(None|none)?$/.test(String(r[1]).trim())) : null;
  if (IN && (IN.ask_first || []).length) GG[0].blocks.unshift({ t: "note", kind: "warn", x: "Ask first: " + IN.ask_first.join(" ") });
  if (IN && IN.crisis_now) GG[0].blocks.unshift({ t: "note", kind: "warn", x: "On the form, the client ticked that they are going through something very hard right now. Start with how they are, before any reading." });
  gsec("opener", "1. Opener (2 min)", [
    formFacts ? { t: "p", x: "**From their form** (frame every question to this life; tags: " + (IN.tags || []).join(", ") + "):" } : null, formFacts ? { t: "kv", rows: formFacts } : null,
    !IN ? { t: "note", kind: "info", x: "No intake form for this client: ask their work, relationship, who they live with and whether their parents are living before reading any life area." } : null,
    { t: "list", items: [say("Namaste " + (first || "") + ". Before I read anything, tell me in your own words what brought you to me today."),
      "**Their words when they booked:** " + andList(words, ", ") + (profW.length ? " · Profile: " + profW.join(", ") : ""),
      say("Your birth details: " + (R.meta.born || "as given") + ". Is the birth time from a hospital record or from family memory?"),
      say("What I share is traditional guidance, not a fixed fate. You stay in charge of your choices.")] }]);
  const who = [];
  if (GP.lagna) { who.push(say("Your rising sign is " + GP.lagna + ", ruled by " + GP.lagna_lord + ". " + GP.lagna_lord + "'s gifts are " + giftOf(GP.lagna_lord) + "; that is how many people first experience you.") + " " +
      ask("Do people often see you this way? Does it feel like you?") + " " + basis(GP.lagna_lord + " sits in your " + ord(GP.lagna_lord_house) + " house (" + HW[GP.lagna_lord_house] + ")" + (GP.lagna_lord_faults.length ? "; " + GP.lagna_lord_faults.map(f => FT[f] || f).join(", ") : "") + "."));
    who.push(say("Your Moon, your mind, is in " + GP.moon_sign + ([5, 7, 8, 6].includes(GP.moon_house) ? "." : ", in your " + ord(GP.moon_house) + " house, the house of " + HW[GP.moon_house] + ". Your feelings tend to gather around this part of life.")) + " " +
      ask([5, 7, 8, 6].includes(GP.moon_house) ? "What do you find yourself worrying about most often?" : "When you worry, is it usually about " + HW[GP.moon_house] + "?") + " " + basis("Moon in house " + GP.moon_house + (GP.moon_faults.length ? "; " + GP.moon_faults.map(f => FT[f] || f).join(", ") : "") + ".")); }
  for (const x of GP.strengths || []) who.push("**Strength, " + x.planet + "** (" + x.role + "): " + say(x.gift + "; it looks after " + andList(x.in_charge_of, ", ") + ". This is something you can lean on.") + " " + ask("Where has your " + x.gift.split(",")[0] + " carried you through?") + " " + basis(x.planet + " in your " + ord(x.house) + " house, " + x.sign + ", no fault."));
  for (const x of GP.watch || []) who.push("**Habit to watch, " + x.planet + "** (" + x.means + "): " + say("When life is under pressure, this can show as " + andList(x.effects, " or ") + ". That is a pattern, not a fault. The work for you: " + x.your_part + ".") + " " + ask("Does " + (x.effects[0] || "this") + " sound familiar?") + " " + basis(x.fact + ".") + " " + avoid("calling it bad; it is a habit to work on (shadow: " + x.shadow + ")."));
  const askFirst = x => { const m = x.match(/^(\*\*[^*]+\*\*[^:]*: )?(\*\*Say:\*\* .*?) (\*\*Ask:\*\* .*?)( \*\*Chart basis:.*)$/); return m ? (m[1] || "") + m[3] + " " + m[2] + m[4] : x; };
  const pastQ0 = (GD.past || []).map(x => ask(x.question) + " " + basis(x.md + " major, " + x.ad + " sub-period; " + x.kind + " by the sub-lord's role (house " + x.houses.join(", ") + ")."));
  gsec("back", "2. A look back: check the birth time (3 min)", [
    pastQ0.length ? { t: "list", items: pastQ0 } : { t: "p", x: "No past periods to check yet." },
    { t: "note", kind: "info", x: "These test the birth time; they are not proof that astrology predicts. Count only clear yeses. If two miss: Say \u201cYour birth time may be a little off, and that changes the houses. I'd like to re-check it before reading the details; it costs you nothing.\u201d Then skip: the rising-sign line and every **Say** line in section 5 that names a house; keep the Moon sign, current period, remedy week and daily habits (still valid unless the Moon changed sign that day). Promise a second short call, free, after the re-check. Re-check: ask for 3 life events with dates, run the rectification tool within 2 days, send the corrected report on WhatsApp. No \u20b999 offer in that call." }]);
  { const bt = Object.entries(BAL).filter(([p, d]) => (d.flags || []).includes("birth_time_check")).map(([p, d]) => p + " (strength " + d.S + ")");
    if (bt.length) GG[GG.length - 1].blocks.push({ t: "note", kind: "warn", x: "Birth-time check for the remedies: " + bt.join(", ") + " sits right at the enough line, so the plan gives it conduct only, no prayer to build it. Confirm the birth time; a few minutes could flip it." }); }
  if (who.length) gsec("who", "3. Who they are (5 min)", [{ t: "list", items: who.map(askFirst) }]);
  const pastQ = [];
  const sadeNow = (R.calcData && R.calcData.sade || []).find(x => x[2] === "now");
  gsec("now", "4. Where they are now (2 min)", [
    { t: "list", items: [say("You are in your " + md.replace(/ period$/, "") + (anyPh ? ", until " + fmtD(anyPh.now.end) : "") + ". Tradition reads each period as bringing its planet's themes forward.") + " " + ask("How has this year felt for you, honestly?") + " " + avoid("dates as promises; our own tests found timing does not beat chance."),
      sadeNow ? say("Saturn's Sade Sati is running for you (" + sadeNow[0] + "). It asks for patience and structure; it is not a punishment.") : null].filter(Boolean).concat(pastQ) },
    null]);
  const wor = [];
  wor.push({ t: "p", x: "**Questions almost every client asks** (answer the same way for every worry):" }, { t: "list", items: QA.all.map(([q, a]) => "**If they ask** \u201c" + q + "\u201d: " + a).concat(["**If they ask \u201cmeaning what?\u201d:** explain that worry's Chart basis in your own words, one planet at a time, with one example from their life."]) });
  groups.forEach((G, i) => { const c = cards[i], key = G.j ? GK(G.j.group) : "care", qa = QA[key] || [];
    const title = "**" + c.h + "** (their tone: " + (CTONE[c.tone] || "care only") + ")";
    const items = [];
    const warm = (WARM.find(x => G.areas.some(a => x[0].test(a.key))) || [])[1];
    items.push(ask("When you think about " + c.h.toLowerCase().replace(/ · /g, " and ") + ", what is hardest for you right now?"));
    if (G.j) { const l = G.j.lines, PH = { LEAK: "what comes in tends to flow out", OBSTRUCT: "effort gets tied up before it pays", BURN: "there is pressure and heat around it", "NOT BUILDING": "it builds slowly, after effort" };
      const DAY = { LEAK: "so money or effort here tends to slip away", OBSTRUCT: "so things here get stuck or delayed", BURN: "so there is stress and friction here", "NOT BUILDING": "so results here come slowly and need steady effort" };
      const plainLine = x => { const h = (x.houses || []).filter(h => HW[h] && ![5, 7, 8].includes(h))[0]; return x.planet + (h ? ", which looks after your " + HW[h] + "," : " (" + (PLAIN[x.planet] || "") + ")") + " is under strain, " + (x.calm ? "so loans and dues stay busy until you clear them step by step" : DAY[x.lens] || "so it needs care"); };
      items.push(say((warm ? warm + " " : "") + (l.length ? l.slice(0, 2).map(plainLine).join(". And ") + "." : "No strong fault line shows here; steady habits decide it.")));
      if (c.side) items.push(say("And there is real support for you here: " + c.side.replace(/\s*\((?=[^)]*(lord|house|BPHS))[^)]*\)/g, "").replace(/\s*\(neecha bhanga\)/g, "") + "."));
      items.push(basis(l.slice(0, 3).map(x => x.planet + " " + (x.label || LENS[x.lens]).toLowerCase() + ": " + (x.short || x.fact)).join("; ") + "."));
    } else { items.push(say((warm && !/health|mental|stress|mind|sleep/.test(G.areas[0].key) ? warm + " I won't read a verdict on this; let's talk about what helps day to day." : c.short))); if (c.care) items.push("**Care line:** " + c.care); items.push(ask("How are you managing day to day? Who is helping you?")); }
    const prac = G.areas.some(a => /debt/.test(a.key)) ? ["write down every loan with its rate and EMI", "keep every minimum payment current; put spare money on the costliest loan first", "speak to the lender early about restructuring; free credit counselling is available if it feels like too much"] : [];
    for (const a of G.areas) for (const t of (a.do_first || []).concat(a.live_by || [])) { const x = noParen(t); if (prac.length < 3 && !prac.includes(x) && keep(t, a.title)) prac.push(x); }
    if (key === "in_laws") prac.splice(0, prac.length, "agree one calm boundary with your spouse first, then speak together", "keep one daily space or time that is yours", "note taunts privately; if it is daily humiliation or any threat, see the safety box");
    if (prac.length) items.push("**Practical steps you can mention** (the first one or two are under Do first in the report): " + prac.join("; ") + ".");
    for (const [q, a] of qa) items.push("**If they ask** \u201c" + q + "\u201d: " + a);
    items.push(avoid(AV[key] ? AV[key] + " (plus the rules for every worry)." : "the rules for every worry: " + AV.all + "."));
    wor.push({ t: "p", x: title }, { t: "list", items }); });
  if (wor.length) GG.push({ id: "g_worries", ch: "guide", title: "5. Their worries, one by one (12 min)", hi: "", blocks: wor });
  const na = (GD.not_asked || []).map(x => "**" + x.title + "**" + (x.gentle ? " (gentle check-in only)" : "") + ": " + ask(x.gentle ? "How have your sleep and energy been lately?" : "How are things with " + x.title.toLowerCase() + " at the moment?") + " " +
    "**Say only if they confirm:** your chart shows some pressure here too; small steady care helps, and we can look at it next time. " + basis("life-area model score " + x.score + " (" + x.confidence + " confidence); " + (x.why[0] || "") + ".") + " " + avoid("raising it as a warning or a prediction."));
  gsec("notasked", "6. What the chart shows that they did not ask (2 min)", [
    na.length ? { t: "list", items: na } : { t: "p", x: "Nothing unasked passes the bar for raising (score -0.2 or lower with medium or high confidence). Do not go looking." },
    { t: "note", kind: "info", x: "Never raise these yourself (answer only if they bring them up): separation or divorce, accidents, death, safety at home, addiction, grief, children and fertility, intimacy, legal cases, inheritance, family members' health, mental health." }]);
  gsec("remedies", "7. Remedies walk-through (3 min)", [
    { t: "list", items: [say("Start with " + week.length + " remedies this week: " + week.map(r => r.text.replace(/\.$/, "")).join("; ") + "."),
      say("Before you start, score each worry from 0 to 10, and again at day 43. Then we look at the numbers together."),
      say("Your report has the full remedy chapter: the week, daily habits, your home and Vastu, family and nature, good days, and the rules."),
      say("Never borrow or spend big money for a remedy. Small giving within your means is what tradition asks.")] },
    // Batch D1: what they already tried, weighed for this chart and this question
    (Q.tried || []).length ? { t: "p", x: "**Remedies they already tried** (weighed for this chart and their first question):" } : null,
    (Q.tried || []).length ? { t: "list", items: Q.tried.map(t => "**" + t.text + "**" + (t.result ? " (they said: " + t.result + ")" : "") + ": " + t.verdict + ".") } : null]);
  const top = (GP.strengths || [])[0];
  gsec("close", "8. Closing (1 min)", [
    { t: "list", items: [top ? say(top.planet + " is your strongest support: " + top.gift + ". Lean on it while the rest settles.") : null,
      say("Message me your two scores at day 43 on WhatsApp 70429 07118."), "**Only if there was no low mood, crisis or score of 8+ in this call:** " + say("For any question in between, guidance starts at \u20b999."),
      avoid("pressure to buy anything, or fear to make them come back.")].filter(Boolean) }]);
  GG.forEach(x => x.eyebrow = "Consultation guide");

  // Reference: everything Sakshi had before (what the client was told, logs, forecast, the interpretive chapters)
  const sk = Object.assign({}, R, { meta: Object.assign({}, R.meta, { scopeLabel: "Sakshi's consultation guide (private; the client has the report)", copy: "sakshi" }) });
  const tl = Object.entries(phases).map(([k, p]) => [p.name, p.now.md + "-" + p.now.ad + " till " + p.now.end + " (" + p.now.reading + ", " + p.now.direction + ")" + (p.next ? "; next " + p.next.ad + " " + p.next.start + " (" + p.next.reading + ")" : "") + (p.next_good ? "; next strong good " + p.next_good.md + "-" + p.next_good.ad + " " + p.next_good.start : "")]);
  sk.sections = GG.concat([{ id: "for_sakshi", ch: "s0", title: "Reference: what the report told the client", hi: "क्लाइंट को क्या बताया", blocks: [
    { t: "list", items: groups.map((G, i) => letterLine(G, cards[i]) + " [" + CTONE[cards[i].tone] + "]") },
    { t: "p", x: "**Left out of the client copy (relevance filter):**" },
    hidden.length ? { t: "table", head: ["Where", "Item", "Why hidden"], rows: hidden } : { t: "p", x: "Nothing was hidden." },
    Q.areas.some(a => a.task_days_error) ? { t: "p", x: "**Good days to act could not be worked out for:** " + Q.areas.filter(a => a.task_days_error).map(a => a.title + " (" + a.task_days_error + ")").join("; ") } : null,
    tasks.length ? { t: "p", x: "**Good days to act (in the client copy, next 90 days" + (tasks[0].place ? ", times for " + tasks[0].place : "") + "):** " + tasks.map(t => t.label + ": " + t.dates.map(d => d.date + " " + (d.window || "") + " [" + d.why + "]").join("; ")).join(" | ") } : null,
    { t: "p", x: "**Timeline model by area (not shown to the client; timing is a traditional reading only):**" },
    { t: "kv", rows: tl },
    { t: "p", x: "**Likely WhatsApp questions:** when will it ease (see the timeline rows); is my birth time right (see Birth details in the report, Part 2); which 3 things daily (see Your plan); what about " + words.join(", ") + " specifically." },
    { t: "p", x: "**Below:** the readings behind the report, for the consultation. The chart tables and calculations are in the client's report, Part 2." }].filter(Boolean) }].concat(R.sections.map(x => !CALC_ONLY.has(x.id) ? x : Object.assign({}, x, { blocks: x.blocks.filter(b => b && !["kv", "table", "kundli", "bars", "dasha"].includes(b.t))
    .concat(x.id === "astro" ? x.blocks.filter(b => b && b.t === "kv").map(b => ({ t: "kv", rows: b.rows.filter(r => r && OPINION_ROWS.test(r[0])) })).filter(b => b.rows.length) : []) })).filter(x => x.blocks.length)));
  sk.chapters = Object.assign({ guide: ["Consultation guide: the live call", "परामर्श गाइड"], s0: ["Reference (behind the live guide)", "संदर्भ"] }, R.chapters);
  return { client, sakshi: sk, hidden };
}
