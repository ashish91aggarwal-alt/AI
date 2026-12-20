// GUIDE GATE v2 (owner 8 Dec 2026): Sakshi's consultation guide asks questions that fit the client's real life.
// Independent of the generator (src/guide.js): it reads the printed "Life facts" line and checks every question
// (Ask), every "Listen for" and every "If yes" against its own word table. Unknown facts count as "not given".
// Used by client_gate.js; negative and positive tests in test_guide_gate.js.

function parseFacts(g) {
  const m = g.match(/Life facts the questions use: ([^\n]*?)\. Questions never/);
  if (!m) return null;
  const f = {};
  for (const part of m[1].split(/;\s*/)) { const k = part.split(":")[0].trim(), v = (part.split(":")[1] || "").trim().split(" ")[0]; f[k] = v; }
  return f;
}

// [needs, pattern, why]: the pattern may appear in what Sakshi asks only when needs(facts) is true
const RULES = [
  [f => f.work === "job", /\b(boss|bosses|seniors?|office|colleagues?|appraisal|promotion|salary|employer|naukri)\b/i, "job words, but work is not a job"],
  [f => f.work === "business" || f.business === "yes", /\b(customers?|your business|the business|your shop|stock|suppliers?|staff|sales|licen[cs]es?|dukaan|dhandha)\b/i, "business words, but work is not a business"],
  [f => f.work === "student", /\b(exams?|studies|classmates|college|school|teachers?)\b/i, "study words, but not a student"],
  [f => f.relationship === "married", /\b(husband|wife|spouse|in-laws?|sasural|saas|sasur|mother-in-law|father-in-law|married life|your marriage|pati|patni)\b/i, "spouse or in-law words, but not married"],
  [f => f.relationship === "committed", /\byour partner\b/i, "'your partner', but no partner on record"],
  [f => f["business partners"] === "yes", /\b(business )?partners\b/i, "'partners', but no business partners on record"],
  [f => f.children === "yes", /\b(your (children|kids|sons?|daughters?)|children's|bachche)\b/i, "children words, but no children on record"],
  [f => f.loans === "yes", /\b(loans?|EMIs?|lenders?|debts?|borrow(ing|ed)?|karz|karza|udhaar)\b/i, "loan words, but no loans on record"],
  [f => f["in-laws at home"] === "yes", /\b(at home with (your )?in-laws|living with (your )?in-laws)\b/i, "assumes living with in-laws"],
  [f => f.mother === "living", /\b(your mother|your mum|mummy|maa)\b/i, "mother words, but mother not known to be living"],
  [f => f.father === "living", /\b(your father|your dad|papa|pita)\b/i, "father words, but father not known to be living"],
  [f => f.siblings === "some", /\b(siblings?|brothers?|sisters?)\b/i, "sibling words, but no siblings on record"],
  [() => false, /\b(divorce|separation|separated|affair|accident|death|die|miscarriage|infertil\w*|conceiv\w*|pregnan\w*|abuse|suicide)\b/i, "a never-raise topic in a question"]];

// the parts of a line that Sakshi says or acts on: Ask, Listen for, If yes, Count a hit
function spoken(line) {
  const out = [], re = /(Ask|Listen for|If yes(?: \([^)]*\))?|Count a hit only if they name it unprompted):\s*(.*?)(?=\s(?:Ask|Listen for|If yes|If partly|If it|If hard|If not|If money|If they|Chart basis|Count a hit|Their words|Their good|Then|Only if|Cover|Avoid)\b[^:]{0,40}:|$)/g;
  let m; while ((m = re.exec(line))) out.push(m[2]);
  return out;
}

function checkGuide(sk) {
  const fails = [], bad = m => fails.push(m);
  const g = sk.split("\n# Reference")[0];
  const facts = parseFacts(g);
  if (!facts) { bad("guide lacks the 'Life facts the questions use' line"); return fails; }
  const live = g.split("## 1. Opener")[1] || "";
  if (!live) bad("guide lacks the opener");
  const booked = ((live.match(/Their words when they booked: ([^\n]*)/) || [])[1] || "").toLowerCase();
  if (/\bSay: /.test(live)) bad("a scripted Say line outside the safety box");
  { const m = live.match(/\(\s*\)|\bthe 0 \w+|\bundefined\b|\bnull\b|NaN/); if (m) bad("broken text in the guide: '" + m[0] + "'"); }
  for (const q of live.match(/“[^”]{25,}”/g) || []) bad("a quoted line for Sakshi to say outside the safety box: " + q.slice(0, 60));
  for (const line of live.split("\n").filter(l => /^- /.test(l))) {
    if (/Chart point \(/.test(line) && (!/If yes/.test(line) || !/(Ask|Listen for):/.test(line))) bad("a chart point without a question or without 'If yes': " + line.slice(0, 80));
    for (const part of spoken(line))
      for (const [needs, re, why] of RULES) { const m = part.match(re); if (m && !needs(facts) && !booked.includes(m[0].toLowerCase())) bad(why + ": '" + m[0] + "' in: " + part.slice(0, 90)); }
  }
  const wor = (live.split("## 5. Their worries")[1] || "").split("\n## ")[0].split(/\n(?=[^\n-][^\n]*\(their tone: )/).slice(1);
  if (!wor.length) bad("guide has no worry sections");
  for (const w of wor) { const nm = w.split(" (their tone")[0];
    if (!/Ask: /.test(w)) bad("worry '" + nm + "' has no question");
    if (!/their tone: Care steps/.test(w) && !/Chart point \(/.test(w)) bad("worry '" + nm + "' has no chart question"); }
  return fails;
}

// owner 8 Dec 2026: the client copy may name a gem only inside "Why these remedies, and not the usual ones", and only
// as "no <gem> (" or the "For every planet: no gems," line. Returns { fails, rest } (rest = client copy without that section).
const GEMW = /\b(gems?|gemstones?|sapphire|coral|pearl|ruby|emerald|diamond|opal|hessonite|cat's eye|moti|panna|pukhraj|neelam|gomed|moonga|manik|ratna)\b|हीरा|पुखराज|नीलम|मोती|पन्ना|गोमेद|मूंगा|माणिक्य|रत्न/i;
function checkWhyNot(t) {
  const fails = [], wn = (t.match(/# \d+\. Why these remedies, and not the usual ones[\s\S]*?(?=\n# |$)/) || [""])[0], rest = t.replace(wn, "");
  if (!wn) fails.push("the why-not section is missing");
  const left = wn.replace(/\bno (red coral|pearl|ruby|emerald|yellow sapphire|diamond, opal or white sapphire|blue sapphire|hessonite|cat's eye) \(/gi, "(").replace(/For every planet:\*{0,2} no gems,/, "").replace(/^#.*$/m, "");
  if (GEMW.test(left)) fails.push("gem named outside a 'no <gem> (' clause: " + left.match(GEMW)[0]);
  if (GEMW.test(rest)) fails.push("gem word outside the why-not section: " + rest.match(GEMW)[0]);
  if (wn && !/For every planet:\*{0,2} no gems/.test(wn)) fails.push("why-not section lacks the no-gems line");
  return { fails, rest };
}

// owner 8 Dec 2026 (full-report design, reviewed): one long report = Part 1 plan, Part 2 full reading, Part 3 calculations.
function checkFullReading(full) {
  const fails = [], bad = m => fails.push(m);
  const c3 = full.indexOf("\n# Part 3: Your chart and calculations"), c2 = full.indexOf("\n# Part 2: Your full reading");
  const fr = c2 > 0 ? full.slice(c2, c3 > 0 ? c3 : undefined) : "";
  if (!/^[\s\S]{0,900}Traditional astrological reading for guidance\. Not a guarantee/.test(full.split("\n# ").slice(0, 2).join("\n# "))) bad("the disclaimer is not on page 1");
  if (!fr) { bad("the report has no Part 2 (full reading)"); return { fails, words: 0 }; }
  if (!/Traditional astrological reading for guidance\. Not a guarantee/.test(fr.split("\n# ").slice(0, 2).join(""))) bad("Part 2 does not open with the disclaimer");
  for (const h of ["Who you are", "Your nine planets", "Your twelve houses", "Your life, area by area", "Your periods (dasha)", "Doshas, checked one by one", "Every remedy, planet by planet"]) if (!fr.includes("# " + h)) bad("Part 2 lacks " + h);
  for (const h of ["Your money", "Your year ahead", "Your periods (dasha)", "Doshas, checked one by one"]) { const ch = fr.split("# " + h)[1]; if (ch !== undefined && !/not a guarantee/i.test(ch.split("\n# ")[0])) bad("prediction chapter '" + h + "' lacks its footer"); }
  { const m = fr.match(/\b(death|die|dies|divorce|accidents?|(?<!not a )guarantee(d|s)?|100 ?%|overflow\w*|windfall|surely|definitely|certainly)\b|funds will come/i); if (m) bad("banned in Part 2: '" + m[0] + "'"); }
  // gem names only as "LEFT OUT · Gem (...)" lines in the remedy catalogue (owner 8 Dec 2026), never anywhere else
  { const frNoCat = fr.split("\n").filter(l => !/^- (\*\*)?LEFT OUT(\*\*)? · Gem \(/.test(l)).join("\n"), m = frNoCat.match(/\b(gems?|gemstones?|sapphire|coral|pearl|ruby|emerald|diamond|opal|hessonite|pukhraj|neelam|gomed|moonga|panna)\b/i);
    if (m) bad("gem word in Part 2 outside a 'LEFT OUT · Gem' line: '" + m[0] + "'"); }
  { const m = fr.match(/works against you|hard struggles|large gains|pleasures fulfilled|say yes/i); if (m) bad("fear or debt-unsafe wording in Part 2: '" + m[0] + "'"); }
  { const m = fr.match(/\b(disease|illness|surgery|operation|pregnan\w*|conceiv\w*|miscarr\w*|hospital)\b/i); if (m) bad("health or fertility wording in Part 2: '" + m[0] + "'"); }
  { const m = fr.split("\n").filter(l => !/^- (\*\*)?LEFT OUT(\*\*)? · Gem \(/.test(l)).join("\n").match(/\b(manik|moti|lehsunia|cat's eye|ratna)\b|हीरा|पुखराज|नीलम|मोती|पन्ना|गोमेद|मूंगा|माणिक्य|रत्न/i); if (m) bad("gem word in Part 2: '" + m[0] + "'"); }
  // debt guard (owner no-repeat rule, 16 Dec 2026): a client with loans gets the guard note ONCE, at or before the first
  // chapter that reads money positively, and never again
  if (/clear the costliest loan first/.test(fr)) {
    const chs = fr.split("\n# ").slice(1), POS = /\b(gains?|wealth|prosperit\w*|livelihood|money-making|riches)\b/i;
    const first = chs.findIndex(ch => POS.test(ch) && !/^Part 2/.test(ch)), guard = chs.findIndex(ch => /With your loans:/.test(ch));
    const n = (fr.match(/With your loans:/g) || []).length;
    if (first >= 0 && (guard < 0 || guard > first)) bad("chapter '" + chs[first].split("\n")[0] + "' reads money positively without the loan guard");
    if (n > 1) bad("the loan guard repeats (" + n + " times; once per report)");
  }
  // one verdict: a planet with a remedy in Part 1 is never called a plain support in Part 2
  { const rm = (fr.match(/Your remedies: ([^\n]*?) \(Part 1\)/) || [])[1] || ""; for (const p of rm.split(/,\s*|\s+and\s+/).filter(Boolean)) if (new RegExp("^- \\*{0,2}" + p + "\\*{0,2} in [^\\n]*(is one of your supports|is your strongest support)", "m").test(fr)) bad("Part 2 calls " + p + " a support though its remedy is in Part 1"); }
  if (/\n(Month|Area)[^\n]*\|[^\n]*Health/i.test(fr)) bad("a month table with a health column (health timing is banned)");
  const words = fr.split(/\s+/).length; if (words > 12000) bad("Part 2 too long (" + words + " words; cap 12,000)");
  for (const ch of fr.split("\n# ").slice(1)) { const n = ch.split(/\s+/).length; if (n > 2000) bad("Part 2 chapter '" + ch.split("\n")[0] + "' too long (" + n + " words; cap 2,000)"); }
  return { fails, words };
}


// NUMEROLOGY GATE (owner 9 Dec 2026; reviews/2026-12-numerology/DESIGN.md): the numbers chapter never contradicts the plan
const NUM_PL = { 1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury", 6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars" };
function checkNumerology(full, opts = {}) {
  const fails = [], bad = m => fails.push(m);
  // privacy: no phone-like run anywhere in the report (6+ digits, or 5+5 with a space)
  { const m = full.replace(/70429 07118|917042907118/g, "").replace(/Report version [^\n]*\([0-9a-f]{7,12}(\+local)?\)/g, "").match(/\d{6,}|\d{5}[\s-]\d{5}/); if (m) bad("a long digit run in the report (phone or vehicle number shown in full?): '" + m[0].slice(0, 3) + "…'"); }
  const c2 = full.indexOf("\n# Part 2: Your full reading"), c3 = full.indexOf("\n# Part 3:"), fr = c2 > 0 ? full.slice(c2, c3 > 0 ? c3 : undefined) : "";
  const i = fr.indexOf("\n# Your numbers (numerology)");
  if (i < 0) { if (opts.required) bad("Part 2 has no numbers chapter"); return { fails }; }
  const ch = fr.slice(i + 1).split("\n# ")[0], body = ch.split("\n").filter(l => !/^- (\*\*)?LEFT OUT(\*\*)? · /.test(l)).join("\n");
  const rem = ((fr.match(/Your remedies: ([^\n]*?) \(Part 1\)/) || [])[1] || "").split(/,\s*|\s+and\s+/).filter(Boolean);
  const ruler = ((full.match(/Your ruling planet:\*{0,2} ([A-Z][a-z]+)/) || [])[1]) || null;
  const nums = t => (String(t || "").match(/\b\d\b/g) || []).map(Number);
  const well = nums((ch.match(/Numbers that sit well with you:\*{0,2} ([^\n.]+)/) || [])[1]), less = nums((ch.match(/Numbers that sit less well:\*{0,2} ([^\n.]+)/) || [])[1]);
  for (const n of well) if (rem.includes(NUM_PL[n])) bad("numbers chapter calls " + n + " (" + NUM_PL[n] + ") good though " + NUM_PL[n] + " has a remedy in Part 1");
  for (const n of less) { if (rem.includes(NUM_PL[n])) bad("numbers chapter calls " + n + " (" + NUM_PL[n] + ") hard though " + NUM_PL[n] + " has a remedy in Part 1"); if (NUM_PL[n] === ruler) bad("numbers chapter calls " + n + " hard though " + ruler + " is the ruling planet in Favourable basics"); }
  for (const l of body.split("\n")) { const m = l.match(/add up to (\d) \(([A-Z][a-z]+)\): fits you well/); if (m && rem.includes(m[2])) bad("a phone or vehicle total of " + m[1] + " is called a good fit though " + m[2] + " has a remedy in Part 1");
    const s = l.match(/totals of ([\d, ]+) suit you/); if (s) for (const n of nums(s[1])) if (rem.includes(NUM_PL[n])) bad("suggests total " + n + " though " + NUM_PL[n] + " has a remedy in Part 1");
    if (/\blucky\b/i.test(l)) { for (const p of rem) if (new RegExp("\\b" + p + "\\b").test(l) || Object.keys(NUM_PL).some(n => NUM_PL[n] === p && new RegExp("\\b" + n + "\\b").test(l))) bad("'lucky' used for " + p + ", a Part 1 remedy planet"); } }
  for (const [lab] of [["Birth number"], ["Destiny number"]]) { const m = body.match(new RegExp(lab + " \\((?:mulank|bhagyank)\\) (\\d) · ([A-Z][a-z]+)[^\\n]*")); if (m && rem.includes(m[2]) && !/has its remedy in your plan|handled by everyday conduct|already strong enough/.test(m[0]) && !(lab === "Destiny number" && new RegExp("Birth number \\(mulank\\) " + m[1] + " ").test(body))) bad(lab + " planet " + m[2] + " has a Part 1 remedy but the line does not say it is already looked after"); }
  { const m = body.match(/\b(mantras?|chant\w*|fast(s|ing)?|daan|donat\w+|puja|prayers?|temple|wear\w*|crystals?|feng[- ]?shui|₹|buy\w*|sellers?|paid numerology|number plate change|lucky (days?|colou?rs?)|favourable (days?|colou?rs?))\b|₹/i); if (m) bad("numbers chapter adds an action, purchase or second day/colour list: '" + m[0] + "'"); }
  if (/Name check/.test(ch) && !/Do not change legal documents/.test(ch)) bad("name check without the legal-documents line");
  { const yd = (fr.match(/Overall energy of (\d{4}): demanding/) || [])[1]; if (yd && !new RegExp("Your year chart [^\\n]*" + yd + "[^\\n]*(a year of growth)").test(fr)) { const m = body.match(new RegExp(yd + ": personal year ([158])\\*{0,2}[^\\n]*")); if (m && !/small steps/.test(m[0])) bad("personal year " + m[1] + " in a demanding jyotish year is not softened"); } }
  // jyotish verdicts from "Your nine planets" decide first: a support is never "less well", a planet with too much or a remedy is never "well"
  { const nine = (fr.split("\n# Your nine planets")[1] || "").split("\n# ")[0];
    for (const l of nine.split("\n")) { const m = l.match(/^- \*{0,2}(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\*{0,2} in /); if (!m) continue; const n = +Object.keys(NUM_PL).find(k => NUM_PL[k] === m[1]);
      if (/is your strongest support|is one of your supports/.test(l) && less.includes(n)) bad("numbers chapter puts " + n + " in 'sit less well' though Part 2 calls " + m[1] + " a support");
      if (/best left as it is|is left as it is/.test(l) && (well.includes(n) || less.includes(n))) bad("numbers chapter judges " + n + " though Part 2 leaves " + m[1] + " as it is");
      if (/shows a little too much|presses on your questions|right at the enough line|bears on your questions/.test(l) && well.includes(n)) bad("numbers chapter puts " + n + " in 'sit well' though Part 2 says " + m[1] + " needs no more"); } }
  const words = ch.split(/\s+/).length; if (words > 1500) bad("numbers chapter too long (" + words + " words; cap 1,500)");
  return { fails, words };
}

module.exports = { checkGuide, checkWhyNot, checkFullReading, checkNumerology, parseFacts, spoken, RULES };
