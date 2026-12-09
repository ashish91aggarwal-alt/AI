// ================= numero.js : the numbers chapter of Part 2 (owner 9 Dec 2026) =================
// Design and review: reviews/2026-12-numerology/DESIGN.md. Indian practice: mulank, bhagyank, Chaldean name number with
// its compound (10-52), Lo Shu grid (the Indian way adds mulank and bhagyank), personal year and month, name, phone and
// vehicle checks. Sync rules (S1-S9) are built in: a number whose planet has a remedy in Part 1 is never "good" or "hard",
// the ruling planet of Favourable basics is never "hard", no new prayer, fast, daan or purchase, no second set of days
// or colours, months defer to the jyotish year, phone and vehicle shown by their last 4 digits only.
// Meanings below are our own short words for the popular readings (Cheiro, Book of Numbers 1926; common Lo Shu lore).

const NUM_PLANET = { 1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury", 6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars" };
// friendships: the classical planet table for the seven planets (same as the rest of the report), plus Rahu (4) and
// Ketu (7) rows with Cheiro's links 1-4 and 2-7. Two numbers are friends when either lists the other and neither is hostile.
const NUM_REL = { 1: { f: [2, 3, 4, 9], e: [6, 8] }, 2: { f: [1, 5, 7], e: [] }, 3: { f: [1, 2, 9], e: [5, 6] }, 4: { f: [1, 5, 6, 8], e: [2, 9] },
  5: { f: [1, 6], e: [2] }, 6: { f: [5, 8], e: [1, 2] }, 7: { f: [2, 3, 9], e: [] }, 8: { f: [5, 6, 4], e: [1, 2, 9] }, 9: { f: [1, 2, 3, 7], e: [5] } };
const numRel = (a, b) => { if (a === b) return "same"; const A = NUM_REL[a], B = NUM_REL[b];
  const en = A.e.includes(b) || B.e.includes(a), fr = A.f.includes(b) || B.f.includes(a); return en ? "enemy" : fr ? "friend" : "neutral"; };
const digitSum = s => String(s).replace(/\D/g, "").split("").reduce((a, d) => a + +d, 0);
const red9 = n => { while (n > 9) n = digitSum(n); return n; };

const NUM_NATURE = { 1: "independent and proud; likes to lead and to be first", 2: "sensitive, imaginative and caring; moods rise and fall", 3: "disciplined and ambitious; a natural teacher who dislikes taking orders",
  4: "unconventional and hard-working; questions rules and takes a changeful path that rewards adaptability", 5: "quick, adaptable and business-minded; loves change and contacts", 6: "charming and artistic; loves comfort, beauty and people",
  7: "thoughtful and inward; a researcher who needs time alone", 8: "serious and patient; works hard early and rises with time", 9: "energetic, brave and protective; quick to act and quick to anger" };
// Chaldean compounds (Cheiro's list, in our words, read as tendencies, never as events)
const COMPOUND = { 10: "rise and fall of fortune; your name carries confidence", 11: "a test of faith; keep your word and avoid shortcuts", 12: "giving a lot to others; guard your time", 13: "change and renewal; finish one thing before starting the next",
  14: "movement and dealings; check papers before you sign", 15: "charm and persuasion; use it honestly", 16: "a warning against overconfidence; plan before big moves", 17: "a star of peace; respect grows with time",
  18: "inner conflict; keep away from quarrels", 19: "a bright number; recognition through steady work", 20: "awakening; new purpose after a pause", 21: "a crown; reward after effort", 22: "a dreamer's number; check judgement with someone you trust",
  23: "help from seniors; good for working with people", 24: "help through love and people of standing", 25: "strength through experience", 26: "partnerships need care; take advice with caution", 27: "authority through your own ideas and work",
  28: "promise with contradictions; do not stand guarantee for others", 29: "uncertainty in dealings; trust slowly", 30: "a thinker's number; quiet strength", 31: "a solitary thinker; keep close bonds alive", 32: "communication and many contacts",
  33: "help through love and people of standing", 34: "strength through experience", 35: "partnerships need care; take advice with caution", 36: "authority through your own ideas and work", 37: "good friendships and partnerships", 38: "uncertainty in dealings; trust slowly",
  39: "a thinker's number; quiet strength", 40: "a solitary thinker; keep close bonds alive", 41: "communication and many contacts", 42: "help through love and people of standing", 43: "upheaval and change; steady plans protect you",
  44: "partnerships need care; take advice with caution", 45: "authority through your own ideas and work", 46: "good friendships and partnerships", 47: "uncertainty in dealings; trust slowly", 48: "a thinker's number; quiet strength",
  49: "a solitary thinker; keep close bonds alive", 50: "communication and many contacts", 51: "a fighter's number; advancement through effort", 52: "upheaval and change; steady plans protect you" };
const HARD_COMPOUND = new Set([11, 12, 16, 18, 22, 26, 28, 29, 35, 38, 43, 44, 47, 52]);
const LOSHU = [[4, 9, 2], [3, 5, 7], [8, 1, 6]];
const LOSHU_AREA = { 1: "self-expression and career", 2: "feelings and relationships", 3: "learning and planning", 4: "order and routine", 5: "balance and communication", 6: "home and care",
  7: "reflection and finishing", 8: "keeping promises and long-term effort", 9: "drive and courage" };
const LOSHU_HABIT = { 1: "say one clear thing you want each day, out loud or in writing", 2: "listen fully before you reply; call one close person each week", 3: "learn or read for 15 minutes a day",
  4: "keep a fixed daily routine with the same wake-up time", 5: "write a short to-do list each morning", 6: "keep one corner of your home tidy and do one caring thing for family each day",
  7: "sit quietly for 10 minutes a day and finish what you start", 8: "keep every promise on time; write deadlines in one place", 9: "take a daily walk or do some physical work" };
const LOSHU_LINES = [[[4, 9, 2], "thinking and planning"], [[3, 5, 7], "feelings and willpower"], [[8, 1, 6], "practical work and results"], [[4, 3, 8], "memory and learning"],
  [[9, 5, 1], "determination"], [[2, 7, 6], "action and follow-through"], [[4, 5, 6], "steady success (popularly called Raj Yog)"], [[2, 5, 8], "property and stability (popularly called the silver line)"]];
const PNUM_TXT = { 1: "new starts and fresh plans", 2: "patience, partnerships and cooperation", 3: "learning, expression and social life", 4: "hard work, order and foundations", 5: "change, travel and new contacts",
  6: "home, family and responsibility", 7: "study, rest and inner work", 8: "money matters, authority and results of past effort", 9: "completion and letting go" };

function loShu(day, month, year, mul, bhag) {
  const digits = (String(day) + String(month) + String(year)).replace(/0/g, "").split("").map(Number).concat([mul, bhag]);
  const count = {}; for (let n = 1; n <= 9; n++) count[n] = 0; for (const d of digits) count[d]++;
  return { count, missing: Object.keys(count).map(Number).filter(n => !count[n]), repeated: Object.keys(count).map(Number).filter(n => count[n] >= 3),
    full: LOSHU_LINES.filter(([L]) => L.every(n => count[n])), empty: LOSHU_LINES.filter(([L]) => L.every(n => !count[n])) };
}
const personalYear = (day, month, Y) => red9(digitSum(day) + digitSum(month) + digitSum(Y));
const personalMonth = (py, m) => red9(py + m);
function cleanPhone(s) { let d = String(s || "").replace(/\D/g, ""); if (d.length === 12 && d.startsWith("91")) d = d.slice(2); if (d.length === 11 && d.startsWith("0")) d = d.slice(1); return d.length === 10 ? d : null; }
function cleanPlate(s) { const d = String(s || "").replace(/\D/g, ""); return d.length >= 1 ? d : null; }
function chaldean(name) { let t = 0; for (const ch of String(name).toUpperCase()) if (CHALDEAN[ch]) t += CHALDEAN[ch]; return t; }
// spellings that sound the same: a->aa, e->ee, o->oo, i->ee, u->oo, final -ta/-ti -> -tha/-thi (no letters that change the sound)
function spellings(name) {
  const out = new Set(), w = String(name).trim(); if (!w) return [];
  const parts = w.split(/\s+/), first = parts[0], rest = parts.slice(1).join(" ");
  const join = f => (f.charAt(0).toUpperCase() + f.slice(1).toLowerCase()) + (rest ? " " + rest : "");
  const f = first.toLowerCase();
  for (let i = 1; i < f.length; i++) if (/[aeo]/.test(f[i]) && f[i + 1] !== f[i] && f[i - 1] !== f[i]) out.add(join(f.slice(0, i + 1) + f[i] + f.slice(i + 1)));   // a->aa, e->ee, o->oo
  { const m = f.match(/t([aeiou]+)$/); if (m) out.add(join(f.replace(/t([aeiou]+)$/, "th$1"))); }   // Jyoti -> Jyothi, Preeti -> Preethi (accepted spellings)
  if (/a$/.test(f)) out.add(join(f + "a"));
  out.add(join(f.replace(/i(?!e)/, "ee"))); out.add(join(f.replace(/u/, "oo"))); out.delete(join(f)); out.delete(w);
  return [...out].filter(x => x.split(" ")[0].length <= f.length + 2);
}

// ctx: { inp, R, mul, bhag, planP (planets with a Part 1 remedy), basicsP, careYear, debt, minor, IN, yearRows }
function numbersChapter(ctx) {
  const { inp, mul, bhag, basicsP, debt, minor, IN } = ctx;
  if (!inp.date || !mul || !bhag) return null;
  const [Y0, M0, D0] = inp.date, pm = n => NUM_PLANET[n];
  // one verdict per planet: the jyotish reading decides first (ctx.jy: planet -> {cls: plan|conduct|enough|support|neutral}),
  // numerology friendship only decides for planets jyotish leaves neutral (judges 9 Dec 2026)
  const jy = p => (ctx.jy && ctx.jy(p)) || { cls: ctx.planP && ctx.planP.has(p) ? "plan" : "neutral" };
  const L0 = loShu(D0, M0, Y0, mul, bhag);
  const cls = n => { const j = jy(pm(n)).cls; return j !== "neutral" ? j : L0.count[n] >= 3 ? "enough" : "neutral"; };
  const inPlan = n => ["plan", "conduct", "enough", "leave"].includes(cls(n));
  const CLS_TXT = { plan: "has its remedy in your plan", conduct: "is handled by everyday conduct in your plan", enough: "is already strong enough in you", leave: "is steady and best left as it is" };
  const lookedTxt = n => "its planet, " + pm(n) + ", " + CLS_TXT[cls(n)];
  const bl = [], looked = n => lookedTxt(n) + ", so read this as your nature, not as something to increase";
  // 1. core numbers
  const daily = IN && IN.daily_name && IN.daily_name.trim().toLowerCase() !== String(inp.name || "").trim().toLowerCase() ? IN.daily_name.trim() : null;
  const nm = daily || inp.name || "", nmTot = nm ? chaldean(nm) : 0, nmN = nmTot ? red9(nmTot) : null;
  const fullTot = daily && inp.name ? chaldean(inp.name) : 0;
  const core = [
    "**Birth number (mulank) " + mul + " · " + pm(mul) + ":** by nature " + NUM_NATURE[mul] + "." + (inPlan(mul) ? " " + cap1(looked(mul)) + "." : ""),
    "**Destiny number (bhagyank) " + bhag + " · " + pm(bhag) + ":** the direction life pushes you in: " + NUM_NATURE[bhag] + "." + (inPlan(bhag) && bhag !== mul ? " " + cap1(looked(bhag)) + "." : ""),
    { same: "Both numbers belong to " + pm(mul) + ", so its nature shows strongly.", friend: "Your two numbers are friendly, so your nature and your direction support each other.", neutral: "Your two numbers are neutral to each other; each works in its own lane.", enemy: "Your two numbers pull differently: what you are and where life pushes you differ. That gives range once you balance the two." }[numRel(mul, bhag)]];
  if (fullTot) core.push("**Name number of your full name \"" + inp.name + "\": " + red9(fullTot) + " · " + pm(red9(fullTot)) + "** (Chaldean total " + fullTot + "; this is the number in Part 3). Numerology reads the name you are called by every day, so the line below uses that name.");
  if (nmN) core.push("**Name number " + nmN + " · " + pm(nmN) + "** (Chaldean, from \"" + nm + "\"" + (daily ? ", the name you told us you use every day" : "") + ", total " + nmTot + "): " + (COMPOUND[nmTot] ? "the compound " + nmTot + " is popularly read as " + COMPOUND[nmTot] + ". " : "the single number " + nmTot + ", read as it stands. ") +
    (inPlan(nmN) ? cap1(lookedTxt(nmN)) + "." : cls(nmN) === "support" ? "Its planet, " + pm(nmN) + ", is a support in your chart, so the name helps you." : null));
  bl.push({ t: "p", x: "**Your three main numbers**" }, { t: "list", items: core });
  // 2. Lo Shu grid
  const L = L0;
  bl.push({ t: "p", x: "**Your Lo Shu grid.** The digits of your birth date placed in the 3×3 square; the Indian way also adds your birth and destiny numbers. Zeros are left out. A dash means the number is missing." },
    { t: "table", head: ["Left", "Centre", "Right"], rows: LOSHU.map(r => r.map(n => L.count[n] ? String(n).repeat(L.count[n]) : "–")) });
  const gl = [];
  if (L.full.length) gl.push("**Strong lines:** " + L.full.map(x => x[1]).join("; ") + ".");
  if (L.repeated.length) gl.push("**Repeated numbers:** " + L.repeated.map(n => n + " (" + LOSHU_AREA[n] + ")").join(", ") + ": strong in you; keep them from running to excess.");
  if (L.missing.length) gl.push("**Missing numbers, and one free habit for each** (a habit builds the quality, not the planet, so it never adds to a planet your plan keeps steady): " + L.missing.map(n => n + " (" + LOSHU_AREA[n] + "): " + LOSHU_HABIT[n]).join("; ") + ".");
  if (L.empty.length) gl.push("**Lines to build:** " + L.empty.map(x => x[1]).join("; ") + ". The habits above build them.");
  bl.push({ t: "list", items: gl });
  // 3. every number 1-9 in exactly one group; jyotish verdict first, numerology friendship only for neutral planets
  const well = [], less = [], plain = [], kept = { plan: [], conduct: [], enough: [], leave: [] };
  const numVerdict = n => { const a = numRel(n, mul), b = numRel(n, bhag); return (a === "friend" || a === "same") && b !== "enemy" ? "well" : (a === "enemy" || b === "enemy") ? "less" : "plain"; };
  for (let n = 1; n <= 9; n++) { const k = cls(n); if (kept[k]) { kept[k].push(n); continue; } if (k === "support") { well.push(n); continue; }
    const v = numVerdict(n); (v === "less" && pm(n) === basicsP ? plain : v === "well" ? well : v === "less" ? less : plain).push(n); }
  const grp = [["Numbers that sit well with you", well], ["Numbers that sit less well", less], ["Neutral numbers", plain], ["Numbers whose planet has its remedy in your plan (neither good nor bad here)", kept.plan],
    ["Numbers whose planet is handled by conduct in your plan (neither good nor bad here)", kept.conduct], ["Numbers already strong enough in you (no need to add more)", kept.enough], ["Numbers whose planet is steady and best left as it is (neither good nor bad here)", kept.leave]].filter(g => g[1].length);
  bl.push({ t: "p", x: "**All nine numbers, one place each.** Where your chart has already judged a planet, its number follows that judgement; the others follow your birth and destiny numbers." },
    { t: "list", items: grp.map(([h, a]) => "**" + h + ":** " + a.map(n => n + " (" + pm(n) + ")").join(", ") + ".").concat(["These groups are used below for the name, phone and vehicle checks. Never pick a date by number over the dates in your plan."]) });
  // 4. personal year and months (Jan to Dec), deferring to the jyotish year
  const nowY = inp.nowY || new Date().getFullYear(), nowM = inp.nowM || (new Date().getMonth() + 1);
  const py = personalYear(D0, M0, nowY), py2 = personalYear(D0, M0, nowY + 1);
  const care = ctx.careYears || {};
  const pyLine = (n, Y) => { const push = [1, 5, 8].includes(n);
    return "**" + Y + ": personal year " + n + "**, a year of " + PNUM_TXT[n] + "." + (push && care[Y] ? " " + care[Y] + ", so use it to prepare in small steps, not for big new moves." : "") + (n === 8 && debt ? " With your loans: results go first to repaying, never to new borrowing." : ""); };
  bl.push({ t: "p", x: "**Your personal year** (numerology counts the calendar year, January to December; the year chart in your jyotish reading runs birthday to birthday, so the two can change at different times)." },
    { t: "list", items: [pyLine(py, nowY), pyLine(py2, nowY + 1)] });
  const months = []; for (let k = 0; k < 12; k++) { const m = ((nowM - 1 + k) % 12) + 1, Y = nowY + Math.floor((nowM - 1 + k) / 12), n = personalMonth(personalYear(D0, M0, Y), m);
    const row = (ctx.yearRows || []).find(r => r.Y === Y && r.m === m), hold = row && row.overall === "care";
    const key = Y + "-" + String(m).padStart(2, "0"), dated = (ctx.planDates || []).some(d => String(d).startsWith(key));
    months.push("**" + MONTHS[m - 1] + " " + Y + ":** " + PNUM_TXT[n] + (hold && [1, 5, 8].includes(n) ? "; your jyotish month says go steady, so prepare rather than start" : "") + (n === 8 && debt ? "; any extra money goes to the costliest loan" : "") + (dated ? "; your plan has dated steps this month (Part 1), and they come first" : "") + "."); }
  bl.push({ t: "p", x: "**Your personal months** (themes, not events; where the jyotish month and the number differ, the jyotish month comes first):" }, { t: "list", items: months });
  // 5. name check (adults only; the name used every day; never legal documents)
  const enemyBoth = n => numRel(n, mul) === "enemy" && numRel(n, bhag) === "enemy";
  if (nmN && !minor) {
    const good = n => well.includes(n);
    let x = "**Name check** (\"" + nm + "\", the name you use every day): ";
    if (less.includes(nmN) && enemyBoth(nmN)) { const alt = spellings(nm).map(s => [s, chaldean(s)]).filter(([, t]) => good(red9(t)) && !HARD_COMPOUND.has(t)).slice(0, 2);
      x += "its number pulls against both your main numbers. " + (alt.length ? "If you like, try a spelling that sounds the same for your social media, visiting card or new signatures: " + alt.map(([s, t]) => s + " (" + t + "/" + red9(t) + ")").join(" or ") + "." : "No simple same-sounding spelling fits better, so keep your name as it is.");
    } else x += inPlan(nmN) ? lookedTxt(nmN) + ", so no change is needed." : less.includes(nmN) ? "its number pulls a little against one of your main numbers but not both, so no change is needed." : "it fits you; no change needed.";
    bl.push({ t: "p", x: x + " Do not change legal documents for numerology." });
  }
  // 6. phone and vehicle (last 4 digits only; never "buy a new number")
  const judge = (label, digits) => { const n = red9(digitSum(digits)), tail = digits.slice(-4);
    const v = inPlan(n) ? "neither good nor bad, as " + lookedTxt(n) : well.includes(n) ? "fits you well" : less.includes(n) ? "pulls a little against your main numbers" : "neutral for you";
    return "**" + label + " ending " + tail + ":** " + (label === "Mobile number" ? "all 10 digits (only the last 4 are shown here) add up to " : "all the digits of the plate (only the last 4 are shown here) add up to ") + n + " (" + pm(n) + "): " + v + "." + (less.includes(n) ? " No need to change it." + (well.length ? " If you change it anyway one day, totals of " + well.join(", ") + " suit you." : "") : ""); };
  const ph = cleanPhone(IN && IN.phone), pl = cleanPlate(IN && IN.vehicle), pv = [];
  if (ph) pv.push(judge("Mobile number", ph)); else if (IN && IN.phone) pv.push("**Mobile number:** could not read a 10-digit number, so it is not checked.");
  if (pl) pv.push(judge("Vehicle number", pl) + " Letters on the plate are not counted.");
  if (pv.length) bl.push({ t: "p", x: "**Your phone and vehicle numbers**" }, { t: "list", items: pv });
  bl.push({ t: "list", items: ["**LEFT OUT · Crystals, feng-shui items, paid number changes:** not advised. They cost money and add nothing your free habits do not; in our practice the plan and the habits above are enough."] },
    { t: "note", kind: "info", x: "Numerology is a popular system, separate from classical Jyotish. Where they seem to differ, your jyotish plan in Part 1 comes first." });
  const fact = d => { if (!d) return null; const n = red9(digitSum(d)); return { n, tail: d.slice(-4), v: inPlan(n) ? "plan" : well.includes(n) ? "well" : less.includes(n) ? "less" : "neutral" }; };
  return { bottom: "your numbers describe your nature and the themes of each year; they never change your plan, and they never ask you to spend money.", blocks: bl,
    facts: { mul, bhag, py, py2, nowY, missing: L.missing, phone: fact(ph), vehicle: fact(pl), name: nmN && !minor ? { n: nmN, v: inPlan(nmN) ? "plan" : less.includes(nmN) && enemyBoth(nmN) ? "change" : "fits" } : null } };
}
