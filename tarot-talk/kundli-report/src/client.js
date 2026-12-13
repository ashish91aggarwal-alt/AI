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
function relevanceRules(prof, keys, input_intake_tags) {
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
    { re: /locked or separate account|fixed share to|the day income arrives/i, ok: !(input_intake_tags && input_intake_tags.includes("money_control:no")), why: "someone else decides this client's money: no account or transfer step (Sakshi gets a private note)" },
    { re: /job search|job applications?|applications (a|per) week/i, ok: prof.work !== "business", why: "job-search lines not for a business owner" },
    { re: /partner terms|business partners?/i, ok: !(input_intake_tags && !input_intake_tags.includes("business:partners")), why: "partner lines only when the form does not rule out business partners" },
    { re: /pregnan|conceiv|fertility/i, ok: prof.kids === "planning" || has(/child|conception/), why: "pregnancy lines only when planning a child" }];
}

// owner 8 Dec 2026 (full-report design, reviewed): the disclaimer on page 1, in Part 2's opening and under every prediction chapter
const DISCLAIMER = "Traditional astrological reading for guidance. Not a guarantee, and not medical, legal or financial advice. Results depend on your own actions. Remedies are optional.";
const PRED_FOOT = "Traditional reading for guidance; not a guarantee. Results depend on your own actions.";
// Part 2 "Your full reading": the engine's reading chapters, moved from Sakshi's note into the client report (Batch A)
const FULL_READING = ["signature", "placements", "lords", "strength", "yogas", "life", "nowperiod", "dasha", "sadesati", "numbers", "basics"];
const PRED_CHAPTERS = new Set(["nowperiod", "dasha", "sadesati"]);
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
  const out = [], add = (id, title, hi, blocks) => { blocks = blocks.filter(Boolean); if (blocks.length) out.push({ id, title, hi, ch: id, eyebrow: "Part 3 · Your chart and calculations", blocks }); };
  const C = (K && K.calc) || {}, CD = R.calcData || {};
  const AB = { Aries: "Ari", Taurus: "Tau", Gemini: "Gem", Cancer: "Can", Leo: "Leo", Virgo: "Vir", Libra: "Lib", Scorpio: "Sco", Sagittarius: "Sag", Capricorn: "Cap", Aquarius: "Aqu", Pisces: "Pis" };
  const fd = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS_FULL[d.getUTCMonth()].slice(0, 3) + " " + d.getUTCFullYear(); };
  add("part2", "Part 3: Your chart and calculations", "भाग 3: कुंडली और गणना", [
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
  const nums = of("numbers", "cards").flatMap(b => b.items).map(c => String(c.h).match(/^([\w ]+?) (\d+) · (.+)$/)).filter(Boolean);
  if (nums.length) add("numbersT", "Your numbers", "अंक", [{ t: "table", head: ["Number", "Value", "Planet"], rows: nums.map(m => [m[1], m[2], m[3]]) }]);
  return out;
}

const REMEDY_KEEP = new Set(["letter", "answers", "plan", "daily", "vastu", "home", "rules", "fr_periodplan", "fr_mechanism", "fr_doshas", "fr_lalkitab", "fr_numbers", "fr_catalogue"]);
function buildClientReport(input) {
  // scope "remedy" (owner 9 Dec 2026): the full engine runs, then only the plan, the periods and each planet's working are kept
  // scope "phal" (owner 9 Dec 2026): the direct Kundli Phal report, English or Hindi (input.lang)
  if (input.scope === "phal") { const X = buildClientReport(Object.assign({}, input, { scope: "complete" })), ph = X.phal;
    const L = input.lang === "hi" ? "hi" : "en";
    if (!ph || ph.error || !ph[L]) return Object.assign({}, X, { client: Object.assign({}, X.client, { error: "Kundli Phal could not be built" + (ph && ph.error ? ": " + ph.error.split("\n")[0] : "") }) });
    const U = PH_UI[L], hm = t => L === "hi" && t ? String(t).replace(/\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/g, x => HI_MONTH[MONTHS.indexOf(x)]) : t;
    const m = Object.assign({}, X.client.meta, { scope: "phal", copy: "client", lang: L, scopeLabel: L === "hi" ? "कुंडली फल" : "Kundli Phal", born: hm(X.client.meta.born), generated: hm(X.client.meta.generated),
      ui: { born: U.born, made: U.made, toc: U.toc, ctaHead: U.ctaHead, foot: U.foot, cta: L === "hi" ? "साक्षी के साथ यह रिपोर्ट पढ़ना चाहते हैं? व्यक्तिगत मार्गदर्शन ₹99 से, व्हाट्सऐप पर।" : null } });
    return Object.assign({}, X, { client: Object.assign({}, X.client, { meta: m, sections: ph[L], chapters: {}, warnings: L === "hi" && (X.client.warnings || []).length ? ["आपकी कुंडली में कुछ बातें जन्म समय पर बहुत निर्भर हैं; कृपया अपना जन्म समय पक्का कर लें।"] : (X.client.warnings || []) }) }); }
  if (input.scope === "remedy") { const X = buildClientReport(Object.assign({}, input, { scope: "complete" }));
    if (X.client && X.client.meta && X.client.meta.copy === "client") X.client = Object.assign({}, X.client, { meta: Object.assign({}, X.client.meta, { scope: "remedy", scopeLabel: "Your remedy plan" }), sections: X.client.sections.filter(x => REMEDY_KEEP.has(x.id)) });
    { let n = 0; if (X.client.meta.scope === "remedy") X.client.sections = X.client.sections.map(x => /^\d+\. /.test(x.title) ? Object.assign({}, x, { title: (++n) + ". " + x.title.replace(/^\d+\. /, "") }) : x); }
    return X; }
  const R = buildReport(input);                       // the full report, kept whole as Sakshi's copy
  const Q = input.problems;
  if (R.error || !Q || !Q.areas || !Q.areas.length || Q.mode === "stop" || R.meta.depth < 4) {
    return { client: R, sakshi: R, note: !Q ? "no questions given: the client copy is the full report" : Q.mode === "stop" ? "safety stop" : "" };
  }
  const K = input.pack || {}, prof = Object.assign({}, input.profile || {}), keys = Q.areas.map(a => a.key);
  const rules = relevanceRules(prof, keys, input.intake ? input.intake.tags || [] : null), hidden = [];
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
  const MC = !!(Q.start_with && Q.start_with.money_control_note) || !!(input.intake && (input.intake.tags || []).includes("money_control:no"));
  const SW = Q.start_with || {}, planSteps = [].concat(SW.weekly || [], SW.once || []).filter(x => !/ card\)$/.test(x) && !/prayer|stotra|chalisa|puja|mantra/i.test(x) && !(MC && /account|transfer|income arrives|salary|fixed share|emergency fund/i.test(x)) && keep(x, "Do first"))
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
    const remAll = pRem.concat(jd.remedies).filter(r => !shownRem.has(rkey(r)) && keep(r.text, title) && (prayOk(r.planet) || r.role === "area_practice"))   // Batch F: the worry's own stotra stays
      .filter(r => !r.planet || (!pSeen.has(r.planet) && !shownPl.has(r.planet) && pSeen.add(r.planet))), rem = remAll.slice(0, Math.max(0, MAXPR - prayN));
    prayN += rem.length; rem.forEach(r => r.planet && shownPl.add(r.planet));
    for (const r of jd.remedies.filter(r => !prayOk(r.planet) && r.role !== "area_practice")) hidden.push([title, r.text, "balance: no prayer for " + r.planet + " now"]);
    for (const h of (jd.held_back || [])) hidden.push([title, h.text, h.reason || "balance check"]);   // Batch F: what reconcile removed
    for (const r of remAll.slice(rem.length)) hidden.push([title, r.text, "past the cap of " + MAXPR + " prayers at a time"]); rem.forEach(r => { shownRem.add(rkey(r)); weekRem.push(Object.assign({ worry: ({ money: jd.group === "debt" ? "money and loans" : "money", business: "business", career: "work", marriage: "marriage", family: "family peace", in_laws: "sasural" })[GK(jd.group)] || G.areas[0].title }, r)); });
    const condAll = xCond.concat(pCond, jd.conduct).filter(c => !shownRem.has(c.text) && keep(c.text, title)), cond = condAll.slice(0, 2);
    for (const c of condAll.slice(2)) hidden.push([title, c.text, "past the 2-line cap for living it from the chart"]); cond.forEach(c => shownRem.add(c.text));
    return { t: "answer", h: title, hi: G.areas.map(a => a.hi).join(" · "), tone: toneOfG(G), diag: lines, side, why: G.areas.some(a => a.mismatch) && !mmSaid++ ? mmText : null,
      rem: rem.map(r => ({ x: r.text, why: r.why })), cond: cond.map(c => ({ x: cap1(c.text), why: c.why })),
      steps: (G === groups[0] ? planSteps.slice(0, 1) : []).concat(xc.map(f => (f.remedies.find(r => /write down|track|note every/i.test(r.text)) || {}).text).filter(Boolean),
        G === groups[0] ? planSteps.slice(1) : [], G.areas.map(a => (a.do_first || [])[0]).filter(Boolean)).filter(x => keep(x, title))
          .filter(x => !(/job search|growth plan|job applications/i.test(x) && !G.areas.some(a => /career|job|business|earning/.test(a.key)) && hidden.push([title, x, "a work step filed under a non-work worry (judges 8 Dec 2026)"]))).map(cap1).filter((x, i, A) => A.indexOf(x) === i).slice(0, 2),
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
    { t: "note", kind: "info", x: DISCLAIMER },
    { t: "p", x: "Dear " + (first || "friend") + "," },
    { t: "p", x: "You asked about **" + andList(words, ", ") + "**. Here is what your chart shows for each, and what is on your side." },
    { t: "list", items: groups.map((G, i) => letterLine(G, cards[i])) },
    (week.length || firstStep) ? { t: "p", x: "**Start this week with " + (firstStep ? "one practical step" + (week.length ? " and " : "") : "") + ["", "one remedy", "two remedies", "three remedies"][week.length] + ":**" } : null,
    (week.length || firstStep) ? { t: "list", items: (firstStep ? ["First: " + firstStep.replace(/\.$/, "")] : []).concat(week.map(r => (r.worry ? "For " + r.worry.toLowerCase() + ": " : "") + r.text.replace(/\.$/, ""))) } : null,
    { t: "p", x: "**Where you are now:** your chart is in its " + md + " phase" + (anyPh ? " until " + fmtD(anyPh.now.end) : "") + "." + (whenLines.length ? " How tradition reads it for your questions:" : "") },
    whenLines.length ? { t: "list", items: whenLines } : null,
    { t: "p", x: "This is a reading for guidance, not a guarantee; your own steps decide the result." },
    { t: "p", x: "Read this as guidance, not a verdict. — Sakshi" },
    // the end note moved to the page-1 disclaimer (owner 8 Dec 2026)
  ]);

  // 2. answer cards
  sec("answers", "What your chart shows, worry by worry", "आपके सवाल", [{ t: "answers", items: cards },
    // "How the remedies work" moved into the "why these remedies" section (owner 8 Dec 2026)
    { t: "note", kind: "info", x: "These readings and remedies follow classical Jyotish and Lal Kitab tradition. Read them as guidance for where to put your effort." }]);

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
    DAYS.concat(["Any day"]).some(d => byDay[d]) ? { t: "list", items: DAYS.concat(["Any day"]).filter(d => byDay[d]).map(d => "**" + d + ":** " + byDay[d].join("; ")) }
      : { t: "p", x: "**No prayer is needed this month.** The planets behind your questions sit right at the enough line, so building them could tip them over. Your remedies now are the everyday steps below and your first practical step; Sakshi re-checks this at day 43." },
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
  const VT = p => BAL[p] && ((BAL[p].excess && BAL[p].excess.length) || BAL[p].action !== "strengthen") ? "keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];   // B1
  const vastu = homeP.map(p => { const x = lineOfP(p); return "**" + DIRECTION[p] + ", for " + p + ":** " + VT(p) +
    " (" + p + " " + (x ? (x.l.verb ? x.l.verb.replace("%", "your " + x.w) : LENSV[x.l.lens] + " your " + x.w) : "is behind your questions") + ".)"; });
  const ruler = K.ruling_planet || ((R.sections.find(x => x.id === "basics") || { blocks: [] }).blocks.flatMap(b => (b && b.rows) || []).map(r => /ruling planet/i.test(r[0]) && String(r[1]).split(" ")[0]).find(Boolean));
  if (ruler && VASTU_TIP[ruler] && !homeP.includes(ruler)) vastu.push("**" + DIRECTION[ruler] + ", for " + ruler + " (your ruling planet):** " + VT(ruler));
  if (vastu.length) sec("vastu", "Your home and Vastu", "घर और वास्तु", [
    { t: "p", x: "Tradition gives each planet a direction of the home. Set right the directions of the planets behind your worries, one corner at a time:" },
    { t: "list", items: vastu }, { t: "note", kind: "info", x: "No breaking walls and no costly changes: cleaning, light, order and repair are the remedy." }]);
  const home = [];
  // relatives named by tradition are shown only when they can exist in this life (daughter, sister, aunt never; spouse only if married)
  const relOf = p => { const all = String(LK_REL[p] || "").split(/,\s*|\s+and\s+/), ok = all.filter(x => x && !/daughter|sister|\bbua\b|aunt/i.test(x) && !(/spouse|wife|husband/i.test(x) && prof.relation !== "married"));
    return ok.length === all.length ? String(LK_REL[p] || "") : ok.length > 1 ? ok.slice(0, -1).join(", ") + " and " + ok[ok.length - 1] : ok.join(""); };
  for (const p of homeP.filter(p => LK_REL[p] && relOf(p) !== LK_REL[p])) hidden.push(["Family ties (Lal Kitab)", p + " is tied to " + LK_REL[p], "relatives named by tradition shown only when they can exist in this person's life"]);
  const rel = homeP.filter(p => relOf(p));
  if (!secular && rel.length) home.push("**Family ties (Lal Kitab):** " + rel.map(p => p + " is tied to " + relOf(p)).join("; ") + ". Keep those bonds warm; a kind word or visit is the remedy.");
  if (!secular && lkRows.length) home.push("**Lal Kitab remedy (43 days):** " + lkRows.map(x => x.replace(/^Lal Kitab, /, "")).join("; ") + ". Do this 43-day remedy alone, without another Lal Kitab house remedy alongside.");
  if (!secular && K.lal_kitab_rin && K.lal_kitab_rin.length) { const byRem = {}; for (const r of K.lal_kitab_rin) { const k = r.remedy.replace(/\s*\(Lal Kitab practice\)/, "").replace(/^family remedy:\s*/i, ""); (byRem[k] = byRem[k] || []).push(r.rin.replace(/\s*\(daughter\/sister\)/i, " (the girls of the family)") + " (" + r.planets.join(" and ") + ")"); }
    home.push("**Family debt (Lal Kitab rin):** " + Object.entries(byRem).map(([k, v]) => v.join(" and ") + ": " + k).join("; ") + ". This is folk tradition, done once, small and shared, only if family members wish to join; never ask anyone for money."); }
  if (!secular && K.trees) home.push("**Tree remedy:** your birth-star tree is " + K.trees.birth_star_tree + (homeP.length ? "; the trees for the planets above are " + homeP.map(p => p + ": " + String(K.trees.planet_trees[p] || "").split(" (")[0]).filter(x => !/: $/.test(x)).join(", ") : "") + ". Plant or adopt one and water it regularly.");
  if (home.length) sec("home", "Family, ancestors and nature", "परिवार, पितर और प्रकृति", [{ t: "list", items: home }]);
  S.filter(x => ["vastu", "home"].includes(x.id)).forEach(x => x.eyebrow = REM);
  { const v = S.find(x => x.id === "vastu"); if (v) v.newPage = true; }

  // 4. planets in two lines (max three) + the support planet
  const pf = (Q.faults || []).slice(0, 3);
  sec("planets", "Your planets in two lines", "आपके ग्रह", [{ t: "list", items: pf.map(f => {
    const m = (f.means || [])[0], part = m && m.your_part;
    return "**" + cap1(PNAME(f.planet)) + "** stands for " + PL_KEY[f.planet] + ". In your chart it " + (f.types.includes("combust") ? "sits right next to the Sun, so its results come quietly and need patience" : f.types.includes("debilitated") ? "is in a sign where it works slowly; results come after effort" : f.types.includes("hidden_house") ? "sits in a hidden part of the chart, so its gifts show late" : "asks a little care") + (part ? ". What it asks of you: " + part + "." : ".");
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
  const remPl = new Set([...week.map(r => r.planet), ...shownPl].filter(Boolean)); for (const cd of cards) for (const r of (cd.rem || [])) { const m = String(r.x || r.text || "").match(/^(?:Support|Calm|Strengthen)(?: the)? (Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b/); if (m) remPl.add(m[1]); }
  const fpR = fp.filter(p => remPl.has(p));
  const noDay = K.remedy_start ? fpR.slice(0, 3).filter(p => K.remedy_start[p] && !K.remedy_start[p].date) : [];
  for (const p of noDay) hidden.push(["good days", p + " remedies", "no " + WDAY[p] + " in the next 60 days passed every check (waxing Moon, good star for the person, no Rikta tithi, bad yoga, Bhadra or eclipse); the client copy says any " + WDAY[p] + " at sunrise"]);
  const startRow = K.remedy_start ? fpR.slice(0, 3).filter(p => K.remedy_start[p] && K.remedy_start[p].date).map(p => p + ": " + dayStr({ date: K.remedy_start[p].date, vara: K.remedy_start[p].vara, window: (K.remedy_start[p].time || "").replace(/\s*\(.*\)$/, "") })) : [];
  if (tasks.length || startRow.length || noDay.length) sec("days", "Good days to begin and to act", "शुभ दिन", [
    { t: "list", items: (startRow.length || noDay.length ? ["**Good days to begin your remedies** (each planet's own day and hour): " + startRow.concat(noDay.map(p => p + ": any " + WDAY[p] + " at sunrise")).join("; ") + "."] : []).concat(tasks.map(t => "**" + t.label + ":** " + t.dates.map(dayStr).join("; ") + ". Why: " + t.rule + "." + (t.avoid ? " " + t.avoid : ""))) },
    { t: "note", kind: "info", x: "Good days help the start; they do not decide the result. Your steady effort does. Never delay a payment that is due to wait for one of these dates." + (Q.live_place ? " Times are for " + Q.live_place + ", where you live." : "") }]);

  // 7. care box (gentle, after the answers)
  if (mindAsked) sec("care", "Looking after yourself", "अपना ध्यान", [{ t: "p", x: "Stress shows up in the body and the mind, and it is common. Talking to someone you trust helps. If it ever feels too heavy, you do not have to carry it alone: Tele-MANAS **14416** is free and open day and night." }]);

  // 8. chart at a glance, 9. birth time (soft), 10. talk to Sakshi
  const idB = R.sections.find(s => s.id === "identity"), kv = idB && idB.blocks.find(b => b.t === "kv"), kd = R.sections.flatMap(s => s.blocks).find(b => b.t === "kundli");
  const rows = kv ? kv.rows.filter(r => /Lagna|Moon sign|Birth star/.test(r[0])) : [];
  if (md) rows.push(["Phase now", md + (anyPh ? ", until " + fmtD(anyPh.now.end) : "")]);
  const timeCheck = (K.birth_time && !K.birth_time.lagna_stable) || rows.some(r => /Lagna/.test(r[0]) && (m => m && (+m[1] < 3 || +m[1] > 27))(String(r[1]).match(/([\d.]+)°/))) ? { t: "p", x: "**One small check:** your rising sign sits close to a boundary, so a few minutes' difference in birth time can change some details. If your hospital record shows a different time, message us and Sakshi will re-check it free." } : null;
  sec("talk", "Talk to Sakshi", "साक्षी से बात करें", [{ t: "p", x: "Message Sakshi if you want to go deeper on timing, if your birth time differs, or if nothing eases by day 30. You can write: \"Hi Sakshi, I am " + (first || "…") + ", I got my report about " + words[0] + ". Can we talk?\"" },
    { t: "note", kind: "info", x: "Feeling very low or unsafe at any time? Tele-MANAS 14416 (free, day and night). Emergency: 112." }]);

  // Why these remedies, and not the usual ones (owner 8 Dec 2026): engine/remedy_why.py + the balance layer + the plan itself
  const WN0 = Q.why_not && !Q.why_not.error ? Q.why_not : null, weekP = new Set(week.map(r => r.planet));
  const OWN_DAY = { Sun: "Sundays", Moon: "Mondays", Mars: "Tuesdays", Mercury: "Wednesdays", Jupiter: "Thursdays", Venus: "Fridays", Saturn: "Saturdays", Rahu: "Saturdays", Ketu: "Tuesdays" };
  // the plan decides: a planet whose prayer is in the remedy week is never told "build it later" or "do not calm it"
  const WN = WN0 ? Object.assign({}, WN0, { planets: WN0.planets.map(x => !weekP.has(x.planet) ? x : Object.assign({}, x, { doing: "its prayer on " + OWN_DAY[x.planet],
    not: x.not.filter(n => !/^prayer to build|^calming rituals/.test(n[0])).map((n, k) => k === 0 ? [n[0], "the prayer in your plan does this gently; a gem cannot be dosed or stopped like a prayer, and could overshoot", "the prayer is gentler"] : n) })) }) : null;
  const LLW = ((Q.guide || {}).personality || {}).lagna_lord, wnTop = WN ? WN.planets.filter(y => y.state === "strong" && !weekP.has(y.planet)).sort((a, b) => (b.S || 0) - (a.S || 0))[0] : null;
  const wnPl = WN ? WN.planets.filter(x => weekP.has(x.planet)).concat(WN.planets.filter(x => !weekP.has(x.planet) && x.planet === LLW), wnTop ? [wnTop] : []).filter((x, i, A) => A.indexOf(x) === i).slice(0, 4) : [];
  const wnName = t => t.replace(/ \([^)]*\)/g, "").replace(/^daan of ([^,]+), ([^,]+),.*$/, "daan of $1 or $2").replace(/^daan of ([^,]+), ([^,]+)$/, "daan of $1 or $2").toLowerCase();
  const wnShort = x => x.not.filter(n => !/^prayer to build|^calming rituals|^Lal Kitab giving/.test(n[0])).map(n => "no " + wnName(n[0]) + " (" + n[2] + ")").join(", ");
  if (WN && wnPl.length) sec("whynot", "Why these remedies, and not the usual ones", "ये उपाय क्यों, और बाक़ी क्यों नहीं", [
    { t: "p", x: "We give each planet only what it needs, so these common remedies are left out:" },
    { t: "list", items: wnPl.map(x => "**" + x.planet + "**, " + x.doing + ": " + wnShort(x) + ".") },
    { t: "p", x: "**For every planet:** no gems, costly pujas, paid jaap, yantras or rudraksha (no added benefit over your steady prayer). Feeding animals, oil to Shani or offerings in flowing water count as daan." }]);
  // the strongest helper is already explained here, so its line in "Your planets" is not repeated
  if (wnTop && wnPl.includes(wnTop)) { const ps = S.find(x => x.id === "planets"), lst = ps && ps.blocks.find(b => b.t === "list"); if (lst) lst.items = lst.items.filter(it => !it.startsWith("**" + cap1(PNAME(wnTop.planet)) + "** is your strongest support")); }
  const FB = (Q.start_with && Q.start_with.fallback) || {};
  const datesC = (FB.dated || []).filter(e => e.plain).map(e => "**" + fmtDay(e.date) + ":** " + e.plain).filter((x, i, A) => A.indexOf(x) === i).slice(0, 5);
  sec("rules", "Rules and your 43-day check", "नियम और 43 दिन", [
    { t: "list", items: ["Never borrow for a remedy."].concat((Q.must || []).filter((x, i, A) => A.indexOf(x) === i).filter(x => !/Tele-MANAS|112|borrow|rituals/i.test(x))) },
    { t: "p", x: "**Day 43 check:** score each worry from 0 to 10 again after 43 days, and message Sakshi with both numbers." },
    // Batch C: the money measure and the dates when the plan is re-checked (a swap, never an addition); not a forecast
    (FB.measure && FB.measure.main !== "a 0-10 rating for each worry" && !(MC && /income|saved|salary/i.test(FB.measure.main))) ? { t: "p", x: "**What to measure:** " + FB.measure.main + "; it is working when " + FB.measure.working + "." } : null,
    MC ? { t: "p", x: "**If you feel unsafe or controlled about money:** free, confidential help: 181 (women's helpline), 112 in an emergency. Sakshi can talk this through privately." } : null,
    (FB.triggers || []).length ? { t: "p", x: "**Stop and get free help first** if any of these happens: " + FB.triggers.map(t => MC ? t.replace(/, a credit-card balance carried over/, "") : t).map(t => t.replace(/^Worse: /, "").replace(/\. Then stop new steps and get free financial counselling first \(.*\)\.$/, " (then see free financial counselling at your bank).").replace(/\. Then stop new steps and get free help first: .*$/, ". Then stop new steps; your district's Financial Literacy Centre (run by the lead bank) counsels on debt free.").replace(/^Too much (\w+) again: if /, "if your ").replace(/drop anything \w+-flavoured from the plan and tighten the limit you set\./, "drop anything that feeds it and tighten your limit.")).join(" Also: ") } : null,
    datesC.length ? { t: "p", x: "**Dates to re-check your plan** (a change of phase, not a prediction):" } : null,
    datesC.length ? { t: "list", items: datesC } : null,
    // Batch D: the plan code (only with consent) for the day-30 check-in, and the report version
    { t: "p", x: (Q.plan_code ? "**Your plan code:** " + Q.plan_code + " (use it on the day-30 check-in form). " : "") + "Report version " + (Q.version || BUILD_INFO).engine + " (" + (Q.version || BUILD_INFO).git + ")." }]);
  S.filter(x => ["days", "whynot", "rules"].includes(x.id)).forEach(x => x.eyebrow = REM);
  { const ORD = ["letter", "answers", "plan", "daily", "vastu", "home", "days", "whynot", "rules", "planets", "months", "care", "talk"];
    S.sort((a, b) => (ORD.indexOf(a.id) + 1 || 99) - (ORD.indexOf(b.id) + 1 || 99)); }
  { let n = 0; for (const x of S) if (x.eyebrow === REM) x.title = (++n) + ". " + x.title; }
  for (const x of S) x.eyebrow = x.eyebrow || "Part 1 · Your reading";
  // PART 2: the full reading (owner 8 Dec 2026: one long report, like AstroSage). Engine chapters, in reading order.
  // PART 2: the full reading (owner 8 Dec 2026: one long report, like AstroSage): src/fullread.js; behind KR_FULL until judged
  if (input.full !== false && !(typeof process !== "undefined" && process.env && process.env.KR_FULL === "0"))
    S.push(...fullReading({ R, Q, K, prof, cards, groups, week, BAL, hidden, IN: input.intake || null, helper, planPl: new Set([...week.map(r => r.planet), ...shownPl].filter(Boolean)), secular, numbersIn: input.numbers || null, planDates: (typeof tasks !== "undefined" ? tasks : []).flatMap(t => (t.dates || []).map(d => d.date)) }));
  // PART 3: the chart and its calculations, data only (AstroSage-style calculation block).
  S.push(...chartPart(R, rows, timeCheck, K));
  for (let i = 0; i < S.length; i++) if (/Daridra/.test(JSON.stringify(S[i]))) S[i] = JSON.parse(JSON.stringify(S[i]).replace(/Daridra tendency/g, "Money-planning pattern"));   // judges: the name frightens; same meaning
  R.warnings = R.warnings.filter(w => !/lagna|boundary|birth time/i.test(w));   // the soft check above replaces the page-1 warning
  const client = { version: R.version, meta: Object.assign({}, R.meta, { scopeLabel: "Your personal reading", copy: "client" }), warnings: R.warnings, sections: S, chapters: {} };

  // Sakshi's consultation guide (owner 6 Dec; design reviewed): the live call first, then the reference
  const GD = Q.guide || {}, GP = GD.personality || {}, HW = HOUSE_PART;
  const say = (x) => "**Say:** " + x, ask = (x) => "**Ask:** " + x, basis = (x) => "**Chart basis:** " + x, avoid = (x) => "**Avoid:** " + x;
  const persona = typeof PERSONA !== "undefined" ? PERSONA : null;
  const giftOf = p => ({ Sun: "clarity, dignity, integrity", Moon: "empathy, memory, nurture", Mars: "courage, energy, skill with hands", Mercury: "wit, speech, numbers, adaptability",
    Jupiter: "wisdom, faith, generosity", Venus: "charm, taste, love, diplomacy", Saturn: "patience, discipline, justice", Rahu: "ambition, innovation, foreign links", Ketu: "intuition, focus, freedom from greed" })[p];
  // v2 (owner 8 Dec 2026): questions, not scripts. Design: reviews/2026-12-consult-guide/DESIGN_v2_questions.md
  const CX = guideContext(input, keys), GW = guideWords(CX), IN = input.intake;
  const QA = [["When will it get better?", "no date; the plan, the 0-10 score and the check-in date are what you track together"],
    ["(again) You must know something.", "our own tests found period dates do not beat chance; a period change is a change of phase, not a promise"],
    ["Will it happen at all?", "nothing in the chart closes the door; show what supports it and what to work on"],
    ["Is this my fault, or karma?", "no; the chart shows pressures, not blame"], ["Will the remedy surely work?", "it supports their own effort, no guarantee; you check and change course"],
    ["That's generic. Prove it.", "test it on the past (section 2), not the future; say so plainly if it misses"],
    ["Should I take a loan, close the business or quit the job?", "their decision, with free help first (district Financial Literacy Centre) or their accountant; never borrow for a remedy"],
    ["Should I split from my partner or my family business?", "their decision, with written numbers and free help first; the chart shows the area, not a verdict or a date"],
    ["Is something wrong with my health? Is my spouse the problem?", "no health or person verdicts; a doctor for health; the chart shows an area, not a guilty person"]];
  const GG = []; const gsec = (id, title, blocks) => GG.push({ id: "g_" + id, ch: "guide", title, hi: "", blocks: blocks.filter(Boolean) });
  gsec("rules", "Read first: safety and how to use this guide", [
    (Q.start_with && Q.start_with.money_control_note) ? { t: "note", kind: "warn", x: "They said someone else decides their money. Ask privately whether they are safe at home before any money step; the plan holds back steps that move money. " + (String(Q.gender || "").toLowerCase().startsWith("m") ? "Share 112 if they are in danger." : "Share 181 (Women Helpline, free, 24x7) and 112 privately, never in a printed report.") } : null,
    { t: "p", x: "Report version " + (Q.version || BUILD_INFO).engine + " (" + (Q.version || BUILD_INFO).git + ")" + (Q.plan_code ? ", plan code " + Q.plan_code : "") + "." },
    { t: "note", kind: "warn", x: "If the client mentions self-harm, abuse or danger at any point: stop the reading. Say: \u201cThank you for telling me. I'm glad you did. Are you safe right now? Are you having thoughts of hurting yourself?\u201d If yes or unsure: give Tele-MANAS 14416 (free, 24x7) or 112, ask who can be with them now, and stay on the line until they have someone. If they say \u201cI didn't mean it\u201d: still share 14416 and 112 gently, and ask: \u201cWho is with you right now? Who can be with you tonight?\u201d Agree one named person they will call or sit with, and check in again the same day (a message within a few hours), not tomorrow. If they are alone and very low, or sleeping only a few hours, stay on the call until that person is reached or call 112 with them. Then offer to finish the reading another day at no cost. After a crisis: no not-asked areas, no fees, no offers. Never answer 'is it my fault?' with karma." },
    { t: "list", items: ["**Abuse at home:** if they describe being hit, threatened, locked in, their money or phone taken, or daily humiliation they cannot escape, ask privately: \u201cAre you safe at home?\u201d Share 181 (women's helpline) and 112, and offer to send the numbers in a private message. **If their phone may be checked** (someone else controls money, or they say so): send nothing; say the numbers aloud once (181, 112, 14416) and agree a neutral check-in word instead of a written message.",
      "**If they want to carry on after a disclosure:** continue gently, but skip not-asked areas and any fees; end with the helpline again.",
      "**They rate how they feel (not a worry score) 8 or more out of 10 for distress, or low mood:** name it kindly, share Tele-MANAS 14416, and agree a check-in message the same day. No \u20b999 offer in this call.",
      "**\u201cI'm not mental\u201d:** \u201cOf course not. Strong people use these lines too; it is like a doctor for the mind.\u201d",
      "**Privacy:** keep what they share private. If there is a risk to life, gently encourage them to tell one person close to them."] },
    { t: "p", x: "**If they sound low but not in danger:** slow down. Ask how they are sleeping and eating, and who they talk to. Mention Tele-MANAS 14416 as a free option, without pressure. Keep remedies light." },
    { t: "p", x: "No lines are written for you to say, except in the safety box above. Every chart point is a question: **Ask** first and listen. **If yes:** do what the point says. **If partly:** follow their version and use the nearest step in their report. **If no or unsure:** drop it, write it in the notes box, never defend the chart; two misses in one worry = check the birth time (section 2). A yes is never proof the chart was right. After a yes, one follow-up makes it concrete: which one, how much, which day. **Chart basis** is for you, never read aloud." },
    { t: "kv", rows: [["Notes: rejected or corrected points", "................................................................"], ["Notes: their own words that matter", "................................................................"]] },
    { t: "kv", rows: [["30-minute plan", "Opener 2 · Look back 3 · Who they are 5 · Now 2 · Their worries 12 · Not asked 2 · Remedies 3 · Close 1"]] }]);
  const FT = { debilitated: "in its weakest sign", combust: "too close to the Sun", afflicted: "pressed by a harsh planet", hidden_house: "in a hidden house (6, 8 or 12)", hard_lord: "rules a hard house", retrograde: "retrograde", weak: "low strength", overbright: "very strong, can overdo" };
  const LENSW = { LEAK: "leaking", BURN: "burning", OBSTRUCT: "blocked", "NOT BUILDING": "not building" };
  GG[0].blocks.splice(1, 0, { t: "p", x: "**" + guideFactsLine(CX) + "** Questions never assume a fact marked unknown." });
  { const af = IN ? (IN.ask_first || []).filter(x => !(Q.start_with && Q.start_with.money_control_note && /someone else decides/.test(x))) : [];
    if (af.length) GG[0].blocks.unshift({ t: "note", kind: "warn", x: "Ask first: " + af.join(" ") }); }
  if (IN && IN.crisis_now) GG[0].blocks.unshift({ t: "note", kind: "warn", x: "On the form, the client ticked that they are going through something very hard right now. Start with how they are, before any reading." });
  // steps the "If yes" may point to: the plan's own steps, never one that clashes with the life or moves money when someone else decides it
  const stepPool = planSteps.slice(0, 2).concat(cards.flatMap(c => c.steps || [])).map(noParen).filter((x, i, A) => x && A.indexOf(x) === i)
    .filter(x => !(CX.work !== "job" && /salary|boss|office|colleague/i.test(x)) && !(CX.work !== "business" && /customer|stock|business/i.test(x)) && !(CX.loans !== "yes" && /\bloan|EMI|lender|debt/i.test(x)) && !(CX.partners !== "yes" && /partner/i.test(x))
      && !(CX.moneyControl === "no" && /transfer|salary day|put .* aside|save \d|savings account/i.test(x)) && keep(x, "guide"));
  const ifYes = (p, key, fb) => { const r = week.find(w => w.planet === p), parts = [];
    if (r) parts.push("their " + (r.day ? r.day.replace(/s\b/g, "") + " " : "") + "remedy is for " + p + "; check it fits (section 7)");
    else if (BAL[p] && (BAL[p].excess || []).length) parts.push("their own words already show too much " + p + ", so the report gives restraint, not a prayer");
    const st = (key && stepPool.find(x => key.test(x))) || (fb && stepPool.includes(fb) ? fb : null); if (st) parts.push("point to the step in their report: " + st.replace(/\.$/, ""));
    parts.push("what they can work on: " + G_PART[p]);
    return cap1(parts.join("; ")) + "."; };
  const CONF = { leaking: "money or effort slipping away here", blocked: "things stuck or delayed here", burning: "friction or pressure here", "not building": "slow results after real effort", strength: "a real example from their life" };
  const chartPoint = (p, label, q, yes, basisTxt) => "**Chart point (" + p + ", " + label + "):** " + ask(q) + " **If yes** (their answer shows " + (CONF[label] || "strain here") + "): " + yes + " " + basis(basisTxt);
  // 1. Opener
  const outcomeOf = G => IN && (IN.worries || []).find(w => w.good_outcome && G.areas.some(a => a.title.toLowerCase().split(/[ ,]+/).some(t => t.length > 3 && String(w.text).toLowerCase().includes(t))));
  const formFacts = IN ? [["Lives in", IN.lives_in], ["Relationship", IN.relationship + (IN.married_since ? " (since " + IN.married_since + ")" : "")], ["Lives with", (IN.lives_with || []).join(", ")],
    ["Children", IN.children + (IN.children_ages ? " (" + IN.children_ages + ")" : "")], ["Parents", "mother " + (IN.mother || "?").toLowerCase() + ", father " + (IN.father || "?").toLowerCase()],
    ["Siblings", (IN.siblings || []).join(", ")], ["Work", IN.work + (IN.business && IN.business.kind ? ": " + IN.business.kind + (IN.business.since ? " since " + IN.business.since : "") + (IN.business.partners ? ", " + IN.business.partners.toLowerCase() : "") + (IN.business.closed ? ", closed " + IN.business.closed : "") : IN.job && IN.job.field ? ": " + IN.job.field : "")],
    ["Money", "income from " + (IN.income_from || []).join(", ").toLowerCase() + "; loans: " + (IN.loans || []).join(", ").toLowerCase() + "; main worry: " + (IN.money_worry || "").toLowerCase()],
    ["Home", IN.home + ((IN.home_plans || []).length && IN.home_plans[0] !== "None" ? "; plans: " + IN.home_plans.join(", ").toLowerCase() : "")],
    ["Open matters", (IN.open_matters || []).join(", ")], ["Health", (IN.health || []).join(", ")], ["Birth time from", IN.birth_time_source],
    ["Life events", (IN.life_events || []).join("; ")], ["Good outcome they want", (IN.worries || []).map(w => w.good_outcome).filter(Boolean).join(" | ")],
    ["Remedy fit", [IN.remedy_style, IN.faith, IN.minutes ? IN.minutes + " min a day" : "", IN.budget].filter(Boolean).join(", ")], ["Anything else", IN.anything_else]].filter(r => r[1] && !/^(None|none)?$/.test(String(r[1]).trim())) : null;
  gsec("opener", "1. Opener (2 min)", [
    formFacts ? { t: "kv", rows: formFacts } : null,
    CX.privacy ? { t: "note", kind: "warn", x: "Before anything personal, ask whether they can talk freely where they are now. If not, keep to the remedies and offer another time." } : null,
    { t: "list", items: [ask("What brought you to me today, in your own words?") + " **Their words when they booked:** " + andList(words, ", ") + ".",
      !IN ? ask("Tell me a little about your life now: your work, who you live with.") + " **Then:** the questions below are worded for " + (CX.work === "unknown" ? "an unknown work life" : CX.work) + "; if they say otherwise, swap the words (boss for a job, customers for a business, elders at home for a homemaker) and never assume parents, children, loans or a spouse they did not mention." : null,
      ask("Where does your birth time come from: a hospital record or family memory?") + (IN && IN.birth_time_source ? " (Form: " + IN.birth_time_source + "; only confirm.)" : ""),
      "**Cover once:** this is traditional guidance, not a fixed fate; they stay in charge of their choices."].filter(Boolean) }]);
  // 2. Look back: open questions about past periods (never "did it feel heavy"), plus their own events from the form
  const SENS_EV = ["separated", "widowed"].includes(CX.relation) ? /separat|divorce|died|death|passed|miscarr|accident|loss|abuse|hospital|court|case|jail|fired|marri|wedding/i : /separat|divorce|died|death|passed|miscarr|accident|loss|abuse|hospital|court|case|jail|fired/i, sensYears = IN ? (IN.life_events || []).filter(e => SENS_EV.test(e)).map(e => +((String(e).match(/\b(19|20)\d\d\b/) || [])[0])).filter(Boolean) : [];
  const pastQ = (GD.past || []).filter(x => !sensYears.some(y => y >= +x.from.slice(0, 4) && y <= +x.to.slice(0, 4))).map(x => { const th = guideHouse(x.houses[0], CX);
    return ask("What was happening in your life between " + x.from.slice(0, 4) + " and " + x.to.slice(0, 4) + "?") + " **Count a hit only if they name it unprompted:** " + (x.kind === "hard" ? "strain" : "a good run") + (th ? " around " + th : "") + ". " + basis(x.md + " major, " + x.ad + " sub-period; " + x.kind + " by the sub-lord's role (house " + x.houses.join(", ") + ")."); });
  gsec("back", "2. A look back: check the birth time (3 min)", [
    pastQ.length ? { t: "list", items: pastQ } : { t: "p", x: "No past periods to check yet." },
    IN && (IN.life_events || []).length ? { t: "p", x: "**Also:** check the life events on their form against the period table in the reference, silently." + ((IN.life_events || []).some(e => SENS_EV.test(e)) ? " **Never ask about:** " + IN.life_events.filter(e => SENS_EV.test(e)).join("; ") + " (a never-raise topic); if a look-back year falls on it, skip that question." : "") } : null,
    { t: "note", kind: "info", x: "These test the birth time; they are not proof that astrology predicts. A miss is only a clear opposite (a good run where the chart reads strain, or the reverse); “nothing special” is neutral, not a miss. If two miss: tell them the birth time may be a little off, which changes the houses, and offer a free re-check (3 life events with dates, rectification within 2 days, corrected report on WhatsApp or, if their phone may be checked, the private way you agreed; a second short call). Until then keep every question below (they ask about life, not houses) but do not explain any house in Chart basis, and keep the remedy week and daily habits. A question that does not fit their life (they have no partner, no boss) is not a miss for the birth time. No ₹99 offer in that call." }]);
  { const bt = Object.entries(BAL).filter(([p, d]) => (d.flags || []).includes("birth_time_check")).map(([p, d]) => p + " (strength " + d.S + ")");
    if (bt.length) GG[GG.length - 1].blocks.push({ t: "note", kind: "warn", x: "Birth-time check for the remedies: " + bt.join(", ") + " sits right at the enough line, so the plan gives it conduct only, no prayer to build it. Confirm the birth time; a few minutes could flip it." }); }
  // 3. Who they are: questions only; persona effects worded for this life, dropped if they need a fact we do not have
  const who = [];
  if (GP.lagna) { who.push(ask("How would the people closest to you describe you, in a few words?") + " **If it matches** " + giftOf(GP.lagna_lord) + ": use it as their strength in the close. " + basis("rising " + GP.lagna + ", ruled by " + GP.lagna_lord + " in the " + ord(GP.lagna_lord_house) + " house (" + HW[GP.lagna_lord_house] + ")" + (GP.lagna_lord_faults.length ? "; " + GP.lagna_lord_faults.map(f => FT[f] || f).join(", ") : "") + "."));
    who.push(ask("When you worry, what is it usually about?") + ([5, 7, 8, 6].includes(GP.moon_house) ? "" : " **If it is " + HW[GP.moon_house] + ":** link it to the worry it touches; the Moon remedy or routine in their report is for this.") + " " + basis("Moon in " + GP.moon_sign + ", house " + GP.moon_house + (GP.moon_faults.length ? "; " + GP.moon_faults.map(f => FT[f] || f).join(", ") : "") + ".")); }
  for (const x of GP.strengths || []) who.push(chartPoint(x.planet, "strength", "Where has your " + x.gift.split(",")[0].trim() + " carried you through" + (CX.work === "homemaker" || CX.work === "unknown" ? "" : ", " + GW.atwork + " or at home") + "?", "use their own example in the close; the plan leans on it.", x.planet + " in the " + ord(x.house) + " house, " + x.sign + ", no fault; looks after " + andList(x.in_charge_of.filter(t => guideFit(t, CX) === t && !(/father/i.test(t) && CX.father !== "living") && !(/mother/i.test(t) && CX.mother !== "living") && !(/marriage|spouse/i.test(t) && CX.relation !== "married")), ", ") + "."));
  const watchL = (GP.watch || []).map(x => [x, (x.effects || []).map(e => guideFit(e, CX)).filter(Boolean)[0]]).filter(x => x[1]);
  if (watchL.length) { who.push(ask("When life gets hard, what do you notice in yourself: how you think, feel or act?") + " Listen, then check their answer against the points below; never read the list out.");
    for (const [x, eff] of watchL) who.push("**Chart point (" + x.planet + ", habit to watch):** **Listen for:** " + eff + ". **If yes** (they name it themselves): " + ifYes(x.planet) + " " + basis(x.fact + " (" + x.means + "); a pattern, not a fault.")); }
  if (who.length) gsec("who", "3. Who they are (5 min)", [{ t: "list", items: who }]);
  // 4. Now
  const sadeNow = (R.calcData && R.calcData.sade || []).find(x => x[2] === "now"), mdLord = (md.match(/^(\w+)/) || [])[1];
  gsec("now", "4. Where they are now (2 min)", [
    { t: "list", items: [ask("How has this past year felt for you, honestly?") + " **If hard:** link it to the worry where " + (mdLord || "the period lord") + " presses; still no date. " + basis(md + (anyPh ? ", until " + fmtD(anyPh.now.end) : "") + "; our own tests found timing does not beat chance."),
      sadeNow ? ask("Where has life asked more patience and duty from you lately?") + " **If yes:** the Saturn conduct in their plan (steady routine, duty without bitterness) is the answer, not fear. " + basis("Sade Sati running (" + sadeNow[0] + ").") : null].filter(Boolean) }]);
  // 5. Worries: an open question, then up to 2 chart points worded for the life, then support, then what they may ask
  const wor = [{ t: "p", x: "**What clients often ask (points to cover in your own words):**" }, { t: "list", items: QA.map(([q, a]) => "**" + q + "** " + cap1(a) + ".") }];
  groups.forEach((G, i) => { const c = cards[i], title = "**" + c.h + "** (their tone: " + (CTONE[c.tone] || "care only") + ")", items = [], oc = outcomeOf(G);
    items.push(ask("When you think about " + c.h.toLowerCase().replace(/ · /g, " and ") + ", what is hardest for you right now?") + (oc ? " **Their good outcome (form):** " + oc.good_outcome + "; aim every step at it." : ""));
    if (G.j) { const bank = guideBank(G.areas, G.j.group, CX), seenP = new Set();
      for (const l of G.j.lines) { if (seenP.has(l.planet) || seenP.size >= 2) continue; const gq = guideQuestion(bank, l.planet, CX); if (!gq) continue; seenP.add(l.planet);
        const fb = ["family", "in_laws", "marriage"].includes(G.j.group) ? G.areas.map(a => noParen((a.do_first || [])[0] || "")).find(x => stepPool.includes(x)) : null;
        items.push(chartPoint(l.planet, LENSW[l.lens] || "pressure", gq.q, ifYes(l.planet, gq.key, fb), (l.label || LENS[l.lens]) + ": " + (l.short || l.fact) + ".")); }
      if (c.side) items.push(ask("What has been working for you here, even a little?") + " **If it matches the chart's support** (" + c.side.replace(/\s*\((?=[^)]*(lord|house|BPHS))[^)]*\)/g, "") + "): build the plan on it and say so in the close.");
    } else { if (c.care) items.push("**Care line (cover it):** " + c.care); items.push(ask("How are you managing day to day? Who is helping you?") + " **No verdict here:** care steps and the doctor or counsellor line only."); }
    items.push("**Avoid:** dates as promises, fear, karma, blaming a person" + (G.j && GK(G.j.group) === "money" ? "; loan, investment or tax advice" : "") + (G.j && G.j.group === "business" ? "; closing or investing advice" : "") + (!G.j ? "; any diagnosis" : "") + ".");
    wor.push({ t: "p", x: title }, { t: "list", items }); });
  GG.push({ id: "g_worries", ch: "guide", title: "5. Their worries, one by one (12 min)", hi: "", blocks: wor });
  // 6. Not asked: only areas whose facts fit this life, max 2
  const na = (GD.not_asked || []).filter(x => !G_NA_NEEDS[x.domain] || G_NA_NEEDS[x.domain](CX)).slice(0, 2).map(x => "**" + x.title + "**" + (x.gentle ? " (gentle check-in only)" : "") + ": " + ask(x.gentle ? "How have your sleep and energy been lately?" : "How are things with " + x.title.toLowerCase() + " at the moment?") + " **If they raise a problem:** note it, offer to look at it next time; no new remedy now (2 at a time). " + basis("life-area model score " + x.score + " (" + x.confidence + " confidence); " + (x.why[0] || "") + "."));
  gsec("notasked", "6. What the chart shows that they did not ask (2 min)", [
    na.length ? { t: "list", items: na } : { t: "p", x: "Nothing unasked passes the bar for raising (score -0.2 or lower with medium or high confidence, and fitting their life). Do not go looking." },
    { t: "note", kind: "info", x: "Never raise these yourself (answer only if they bring them up; the private safety question in Read first is the one exception): separation or divorce, accidents, death, safety at home, addiction, grief, children and fertility, intimacy, legal cases, inheritance, family members' health, mental health." }]);
  // 7. Remedies: what to cover, then fit questions (the form's answers are only confirmed, not asked again)
  const secularC = prof.preference === "secular", fitForm = IN ? [IN.minutes ? IN.minutes + " min a day" : "", IN.remedy_style, IN.faith, IN.budget].filter(Boolean).join(", ") : "";
  gsec("remedies", "7. Remedies walk-through (3 min)", [
    { t: "list", items: ["**Cover:** " + (week.length ? "the " + (week.length === 1 ? "one remedy" : week.length + " remedies") + " to start this week (" + week.map(r => r.text.replace(/\.$/, "")).join("; ") + "), " : "no prayer this week (the plan gives conduct only), ") + "the practical step that comes first, and the 0-10 score now and at day 43. Never borrow or spend big for a remedy.",
      (week.length ? ask("Which day and time can you really keep for " + (week.length > 1 ? "each one" : "it") + "?") : ask("Which day can you keep for the first step?")) + " **If it does not fit:** keep the weekday, any time that day, five minutes is enough; if a whole remedy does not fit, keep the practical step and one remedy only.",
      secularC || !week.length ? null : ask("How would you like to say the prayer: the full text, the deity's name, or silently?") + " **If not the full text:** the name with folded hands, or said silently, counts the same.",
      fitForm ? "**Confirm from the form, do not ask again:** " + fitForm + "." : ask("How many minutes a day can you give, and is a small weekly giving within your means?") + " **If money is tight:** service instead of giving; never borrow."].filter(Boolean) },
    (Q.tried || []).length ? { t: "p", x: "**Remedies they already tried** (weighed for this chart and their first question):" } : null,
    (Q.tried || []).length ? { t: "list", items: Q.tried.map(t => "**" + t.text + "**" + (t.result ? " (they said: " + t.result + ")" : "") + ": " + t.verdict + ".") } : null]);
  // Batch F: other traditions' pointers (Jaimini, KP, eclipses, extra free practices), for Sakshi only, all already balance-checked
  { const TR = Q.traditions || {}, J = TR.jaimini || {}, it = [];
    if (J.ishta_planet) it.push("**Jaimini:** soul planet (Atmakaraka) " + J.atmakaraka + " (" + J.ak_deity + "); chosen deity (ishta) " + J.ishta_deity + " via " + J.ishta_planet + " (" + J.how + ")" + (BAL[J.ishta_planet] && !BAL[J.ishta_planet].prayer_ok ? "; balance: no prayer for " + J.ishta_planet + " now, so mention only" : "") + ".");
    for (const k of TR.kp || []) it.push("**KP (" + k.event.replace(/_/g, " ") + "):** deciding planet " + k.planet + ", deity " + k.deity + (k.prayer_ok ? "" : " (balance: no prayer for this planet now, so mention only)") + "; " + (k.label || "a KP reader's custom") + ".");
    for (const e of TR.eclipses || []) it.push("**" + e.kind[0].toUpperCase() + e.kind.slice(1) + " eclipse " + e.date + ":** " + e.practice.join("; ") + ".");
    if ((TR.extra_practice || []).length && !secularC) it.push("**Extra free practices that fit this chart:** " + TR.extra_practice.join("; ") + ".");
    if (it.length) gsec("traditions", "7b. Other traditions, if they ask (reference)", [{ t: "list", items: it }]); }
  const top = (GP.strengths || [])[0], outs = IN ? (IN.worries || []).map(w => w.good_outcome).filter(Boolean) : [];
  gsec("close", "8. Closing (1 min)", [
    { t: "list", items: ["**Cover:** " + (top ? "their strongest support (" + top.planet + ": " + top.gift + "), in their own words from section 3; " : "") + (outs.length ? "the good outcome they want (" + outs.join(" | ") + ") and the one step aimed at it; " : "") + (CX.moneyControl === "no" ? "the check-in at day 43 by the private way you agreed (WhatsApp 70429 07118 only if they say it is safe)." : "the check-in: their two scores on WhatsApp 70429 07118 at day 43."),
      "**Only if there was no low mood, crisis or score of 8+ in this call:** mention that guidance for questions in between starts at ₹99.",
      "**Avoid:** pressure to buy anything, or fear to make them come back."] }]);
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
    WN ? { t: "p", x: "**Why not the usual remedies (full reasons, for when the client quotes another astrologer):**" } : null,
    WN ? { t: "table", head: ["Planet", "Strength", "Left out", "Why, for this chart"], rows: WN.planets.filter(x => weekP.has(x.planet) || x.planet === LLW || groups.some(G => G.j && G.j.lines.some(l => l.planet === x.planet))).flatMap(x => x.not.map(n => [x.planet + " — " + x.doing, String(x.S), n[0], n[1]])) } : null,
    WN ? { t: "p", x: "**Other planets:** " + WN.planets.filter(x => !(weekP.has(x.planet) || x.planet === LLW || groups.some(G => G.j && G.j.lines.some(l => l.planet === x.planet)))).map(x => x.planet + " — " + x.doing + "; gem: " + x.not[0][2]).join("; ") + "." } : null,
    WN ? { t: "p", x: "**For every planet:** " + WN.general.map(g => g[0] + ": " + g[1]).join(". ") + "." } : null,
    { t: "p", x: "**Timeline model by area (not shown to the client; timing is a traditional reading only):**" },
    { t: "kv", rows: tl },
    { t: "p", x: "**Likely WhatsApp questions:** when will it ease (see the timeline rows); is my birth time right (see Birth details in the report, Part 3); which 3 things daily (see Your plan); what about " + words.join(", ") + " specifically." },
    { t: "p", x: "**Below:** the readings behind the report, for the consultation. The client's report has the full reading (Part 2) and the chart and calculations (Part 3)." }].filter(Boolean) }].concat(R.sections.map(x => !CALC_ONLY.has(x.id) ? x : Object.assign({}, x, { blocks: x.blocks.filter(b => b && !["kv", "table", "kundli", "bars", "dasha"].includes(b.t))
    .concat(x.id === "astro" ? x.blocks.filter(b => b && b.t === "kv").map(b => ({ t: "kv", rows: b.rows.filter(r => r && OPINION_ROWS.test(r[0])) })).filter(b => b.rows.length) : []) })).filter(x => x.blocks.length)));
  sk.chapters = Object.assign({ guide: ["Consultation guide: the live call", "परामर्श गाइड"], s0: ["Reference (behind the live guide)", "संदर्भ"] }, R.chapters);
  return { client, sakshi: sk, hidden, phal: R._phal || null };
}
