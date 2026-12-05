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
    { re: /pregnan|conceiv|fertility/i, ok: prof.kids === "planning" || has(/child|conception/), why: "pregnancy lines only when planning a child" }];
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
    if (secular && /prayer|chalisa|mantra|stotra|puja|temple|worship|aarti/i.test(t)) { hidden.push([where, t, "secular preference"]); return false; } return true; };
  const first = (input.name || "").trim().split(/\s+/)[0] || "";
  const words = input.problemsText ? String(input.problemsText).split(/\s*,\s*/).filter(Boolean) : Q.areas.map(a => a.title.toLowerCase());
  const FQ = {}; for (const f of Q.faults || []) FQ[f.id] = f;
  const phases = K.phases || {}, seenPhase = new Set(), shownSteps = new Set();
  const S = [], sec = (id, title, hi, blocks) => S.push({ id, title, hi, ch: id, blocks: blocks.filter(Boolean) });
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

  // 1. letter
  const sw = Q.start_with || {}, week = [];
  const byNeed = Q.areas.slice().sort((x, y) => ({ care: 0, mixed: 1, good: 2 }[x.tone] ?? 1) - ({ care: 0, mixed: 1, good: 2 }[y.tone] ?? 1));
  for (const t of (sw.once || []).slice(0, 1).concat(...byNeed.map(a => (a.do_first || []).concat(a.helps || [])))) { if (week.length >= 3) break; if (/card\)$/.test(t)) continue; const x = noParen(t); if (!week.includes(x) && keep(t, "this week")) week.push(x); }
  const mindAsked = keys.some(k => MIND_KEYS.test(k));
  const md = Q.period ? Q.period.replace(/^Your period now:\s*/, "").replace(/\.$/, "") : "";
  const anyPh = Object.values(phases).find(p => p && p.now), whenLines = [], wSeen = new Set();
  for (const a of Q.areas) { const ta = TL_AREA(a.key), ph = ta && phases[ta]; if (!ph || !ph.now || wSeen.has(ta)) continue; wSeen.add(ta);
    if (/health|marriage|children|mental/.test(ta)) { hidden.push(["where you are now", ph.name + " phase reading", "no timing for health, marriage, children or the mind in the client copy"]); continue; }
    const d = ph.now.direction;
    if (whenLines.length < 3) whenLines.push("**" + cap1(ph.name.replace("/", " and ")) + ":** tradition reads the phase till " + fmtD(ph.now.end) + " as " + (d < -0.3 ? "asking more effort" : d > 0.3 ? "supportive" : "fairly steady") + " here."); }
  const WARM = [[/marriage_timing/, "Waiting is hard, and it says nothing about your worth."], [/marital|love/, "Every close relationship goes through tired phases; small daily care rebuilds it."],
    [/in_laws/, "Sasural tension is one of the most common worries we hear, and boundaries agreed with your spouse usually help."], [/debt/, "Loans feel heavy, but a clear list and a fixed plan make them lighter month by month."],
    [/business/, "Many businesses go through a loss phase; what matters now is cash flow and pricing."], [/saving|expens|money/, "Money that does not stay usually leaks through small, regular gaps that can be closed."],
    [/career|job/, "Growth at work usually follows visible results and the right people knowing about them."], [/family/, "Family peace usually comes back through small, calm routines."]];
  const helper = K.strength && K.strength.helper;
  const shortOf = {}; for (const a of Q.areas) { const w = (WARM.find(x => x[0].test(a.key)) || [])[1], sd = a.sides || [], st = (a.do_first || []).concat(a.helps || []).find(x => keep(x, "letter"));
    shortOf[a.key] = (w ? w + " " : "") + short(a) + (CTONE[a.tone] && helper && !shortOf._h && (shortOf._h = 1) ? " On your side: " + PNAME(helper) + " (" + PLAIN[helper] + "), the strongest planet in your chart." : "") + (st ? " What helps most: " + noParen(st).charAt(0).toLowerCase() + noParen(st).slice(1).replace(/\.$/, "") + "." : ""); }
  sec("letter", "Your reading", "आपकी रीडिंग", [
    { t: "p", x: "Dear " + (first || "friend") + "," },
    { t: "p", x: "You asked about **" + andList(words, ", ") + "**. I have read your chart with these questions in mind. Here is the short answer to each, then a simple plan." },
    { t: "list", items: Q.areas.map(a => "**" + a.title + ":** " + shortOf[a.key]) },
    week.length ? { t: "p", x: "**Start this week with " + ["", "one step", "two steps", "three steps"][week.length] + ":**" } : null, week.length ? { t: "list", items: week.map(w => w.replace(/\.$/, "")) } : null,
    { t: "p", x: "**Where you are now:** your chart is in its " + md + " phase" + (anyPh ? " until " + fmtD(anyPh.now.end) : "") + "." + (whenLines.length ? " How tradition reads it for your questions:" : "") },
    whenLines.length ? { t: "list", items: whenLines } : null,
    { t: "p", x: "This is a reading, not a date when things improve, and I cannot tell you when a problem will clear. Our own tests found that astrological timing does not beat chance. What changes things is the steps. Sakshi can talk timing through with you." },
    { t: "p", x: "Please read this as guidance, not a verdict. Small steady steps change more than any single remedy. — Sakshi" },
    { t: "note", kind: "info", x: "This is traditional guidance for reflection and planning. It is not a tested forecast, and not medical, legal or financial advice." }]);

  // 2. answer cards
  const cards = Q.areas.map(a => ({ t: "answer", h: a.title, hi: a.hi, tone: CTONE[a.tone] ? a.tone : "careonly", short: null, why: why(a), steps: steps(a), phase: null,
    care: careTxt(a.care) }));
  for (const c of cards) if (c.care && c.steps.some(x => /doctor/i.test(x)) && /doctor/i.test(c.care)) c.care = null;   // said once per card
  sec("answers", "Your questions, one by one", "आपके सवाल", [{ t: "answers", items: cards },
    { t: "note", kind: "info", x: "Phase readings come from the dasha tradition. Our own tests found that astrological timing does not beat chance, so treat them as a guide for effort, not a date." }]);

  // 3. plan: one clear checklist
  const pl = { daily: [], weekly: [], once: [] };
  for (const t of (sw.once || []).concat(sw.daily || [], sw.weekly || [])) { const x = t.replace(/\s*\((\w+) card\)$/, ""), f = FREQ(x), k = f === "daily" || f === "always" ? "daily" : f === "weekly" || f === "monthly" ? "weekly" : "once";
    if (/card\)$/.test(t)) { hidden.push(["plan", t, "planet-card habit: kept for Sakshi's consultation, not in the short plan"]); continue; }
    if (shownSteps.has(noParen(x))) continue; if (pl[k].length >= 3) { hidden.push(["plan", x, "past 3 items in this column"]); continue; } if (keep(t, "plan")) { pl[k].push(x.replace(/\s*\((weekly|daily|monthly)\)$/, "")); shownSteps.add(noParen(x)); } }
  const dm = sw.daily_minutes;
  sec("plan", "Your plan", "आपकी योजना", [
    { t: "plan", cols: [{ h: "Once, this month", items: pl.once }, { h: "Every day", sub: dm ? "about " + dm + " minutes" : "", items: pl.daily }, { h: "Every week", items: pl.weekly }] },
    { t: "p", x: "**Why these steps:** each one is a practical habit known to help with this kind of worry; your chart shows where to put the effort first." },
    { t: "p", x: "**Day 30 check:** give each worry a score from 0 to 10 today and again on day 30. If nothing moved, or the steps feel too many, message Sakshi and we will shorten the plan together." },
    (Q.must || []).length ? { t: "list", items: Q.must.filter((x, i, A) => A.indexOf(x) === i).filter(x => !/Tele-MANAS|112/.test(x)) } : null]);

  // 4. planets in two lines (max three) + the support planet
  const pf = (Q.faults || []).slice(0, 3);
  sec("planets", "Your planets in two lines", "आपके ग्रह", [{ t: "list", items: pf.map(f => {
    const m = (f.means || [])[0], part = m && m.your_part;
    return "**" + cap1(PNAME(f.planet)) + "** stands for " + PL_KEY[f.planet] + ". Tradition reads that in your chart it " + (f.types.includes("combust") ? "sits right next to the Sun, so its results come quietly and need patience" : f.types.includes("debilitated") ? "is in a sign where it works slowly; results come after effort" : f.types.includes("hidden_house") ? "sits in a hidden part of the chart, so its gifts show late" : "asks a little care") + (part ? ". What it asks of you: " + part + "." : ".");
  }).concat(helper && !pf.some(f => f.planet === helper) ? ["**" + cap1(PNAME(helper)) + "** is your strongest support. It stands for " + PL_KEY[helper] + "; time given to these recharges you when other things feel slow."] : []) }]);

  // 5. small remedies (3-5 free items, one worship day)
  const rem = [];
  if (pf[0] && pf[0].worship && keep(pf[0].worship, "remedies")) rem.push(pf[0].worship + ". You can also say it silently in your mind.");
  for (const f of pf) for (const r of f.remedies || []) { if (r.axis !== "giving") continue; if (rem.length >= 2) { hidden.push(["remedies", r.text, "past 2 remedies (one worship, one giving)"]); continue; } if (/fallback|add-later/.test(r.in_plan || "")) continue; const x = cap1(r.text); if (shownSteps.has(noParen(x))) continue; if (/silver|gold|copper|wear /i.test(x)) { hidden.push(["remedies", x, "no metals or things to wear in the client copy"]); continue; } if (keep(x, "remedies")) { rem.push(x); shownSteps.add(noParen(x)); } }
  rem.push("Never borrow, or pay big money, for any remedy. Free steps done regularly are enough.");
  sec("remedies", "Small daily remedies", "छोटे उपाय", [{ t: "list", items: rem }]);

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

  // 7. care box (gentle, after the answers)
  if (mindAsked) sec("care", "Looking after yourself", "अपना ध्यान", [{ t: "p", x: "Stress shows up in the body and the mind, and it is common. Talking to someone you trust helps. If it ever feels too heavy, you do not have to carry it alone: Tele-MANAS **14416** is free and open day and night." }]);

  // 8. chart at a glance, 9. birth time (soft), 10. talk to Sakshi
  const idB = R.sections.find(s => s.id === "identity"), kv = idB && idB.blocks.find(b => b.t === "kv"), kd = R.sections.flatMap(s => s.blocks).find(b => b.t === "kundli");
  const rows = kv ? kv.rows.filter(r => /Lagna|Moon sign|Birth star/.test(r[0])) : [];
  if (md) rows.push(["Phase now", md + (anyPh ? ", until " + fmtD(anyPh.now.end) : "")]);
  sec("chart", "Your chart at a glance", "आपकी कुंडली", [{ t: "kv", rows }, kd || null,
    K.birth_time && !K.birth_time.lagna_stable ? { t: "p", x: "**One small check:** your rising sign sits close to a boundary, so a few minutes' difference in birth time can change some details. If your hospital record shows a different time, message us and Sakshi will re-check it free." } : null]);
  sec("talk", "Talk to Sakshi", "साक्षी से बात करें", [{ t: "p", x: "Message Sakshi if you want to go deeper on timing, if your birth time differs, or if nothing eases by day 30. You can write: \"Hi Sakshi, I am " + (first || "…") + ", I got my report about " + words[0] + ". Can we talk?\"" },
    { t: "note", kind: "info", x: "Feeling very low or unsafe at any time? Tele-MANAS 14416 (free, day and night). Emergency: 112." }]);

  R.warnings = R.warnings.filter(w => !/lagna|boundary|birth time/i.test(w));   // the soft check above replaces the page-1 warning
  const client = { version: R.version, meta: Object.assign({}, R.meta, { scopeLabel: "Your personal reading", copy: "client" }), warnings: R.warnings, sections: S, chapters: {} };

  // Sakshi's copy: everything, plus what the client was told and what was hidden
  const sk = Object.assign({}, R, { meta: Object.assign({}, R.meta, { scopeLabel: "Sakshi's consultation copy (full detail)", copy: "sakshi" }) });
  const tl = Object.entries(phases).map(([k, p]) => [p.name, p.now.md + "-" + p.now.ad + " till " + p.now.end + " (" + p.now.reading + ", " + p.now.direction + ")" + (p.next ? "; next " + p.next.ad + " " + p.next.start + " (" + p.next.reading + ")" : "") + (p.next_good ? "; next strong good " + p.next_good.md + "-" + p.next_good.ad + " " + p.next_good.start : "")]);
  sk.sections = [{ id: "for_sakshi", ch: "s0", title: "What the client copy says", hi: "क्लाइंट को क्या बताया", blocks: [
    { t: "list", items: Q.areas.map((a, i) => "**" + a.title + "** (" + CTONE[cards[i].tone] + "): " + shortOf[a.key] + "") },
    { t: "p", x: "**Left out of the client copy (relevance filter):**" },
    hidden.length ? { t: "table", head: ["Where", "Item", "Why hidden"], rows: hidden } : { t: "p", x: "Nothing was hidden." },
    { t: "p", x: "**Timeline model by area (not shown to the client; timing is a traditional reading only):**" },
    { t: "kv", rows: tl },
    { t: "p", x: "**Likely WhatsApp questions:** when will it ease (see the timeline rows); is my birth time right (see Birth details); which 3 things daily (see Your plan); what about " + words.join(", ") + " specifically." }] }].concat(R.sections);
  sk.chapters = Object.assign({ s0: ["For Sakshi", "साक्षी के लिए"] }, R.chapters);
  return { client, sakshi: sk, hidden };
}
