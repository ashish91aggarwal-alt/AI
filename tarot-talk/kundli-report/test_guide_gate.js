// Tests for guide_gate.js (guide v2, 8 Dec 2026). Run: node test_guide_gate.js
// 1. Negative: each clash the owner named (a "boss" question to a business owner, etc.) must fail.
// 2. Positive matrix: every question in the generator's bank, and every persona effect it rewords, for every life
//    profile, must pass the gate, and every worry bank must keep a question for every planet (no emptied worry).
const fs = require("fs"), path = require("path"), vm = require("vm");
const { checkGuide, checkWhyNot, checkFullReading, checkNumerology } = require("./guide_gate.js");
let fail = 0; const ok = (c, m) => { if (!c) { console.log("FAIL " + m); fail++; } };

const facts = f => "Life facts the questions use: " + ["work: " + (f.work || "unknown"), "business: " + (f.work === "business" ? "yes" : "unknown"), "relationship: " + (f.relation || "unknown"), "children: " + (f.kids || "unknown"),
  "loans: " + (f.loans || "unknown"), "in-laws at home: " + (f.inlawsHome || "unknown"), "decides own money: unknown", "mother: " + (f.mother || "unknown"),
  "father: " + (f.father || "unknown"), "siblings: " + (f.siblings || "unknown"), "business partners: " + (f.partners || "no")].join("; ") + ". Questions never assume a fact marked unknown.";
const doc = (f, lines, booked = "money") => "# Consultation guide\n## Read first: safety\n" + facts(f) + "\nSay: “Thank you for telling me. I'm glad you did. Are you safe right now?”\n## 1. Opener (2 min)\n- Ask: What brought you to me today? Their words when they booked: " + booked + ".\n## 5. Their worries, one by one (12 min)\nMoney (their tone: Needs more effort)\n\n" +
  lines.map(l => "- " + l).join("\n") + "\n## 8. Closing\n- Cover: 70429 07118\n# Reference\n";
const cp = (q, yes = "point to the step.") => "Chart point (Sun, blocked): Ask: " + q + " If yes: " + yes + " Chart basis: x.";

// 1. negative cases: each must produce at least one failure
const NEG = [
  [{ work: "business" }, cp("How well is your work credited by your boss?"), "boss to a business owner"],
  [{ work: "business" }, cp("How often do office politics get in your way?"), "office to a business owner"],
  [{ work: "unknown" }, cp("How does the salary last the month?"), "salary with work unknown"],
  [{ work: "job" }, cp("How late do customers pay?"), "customers to a salaried person"],
  [{ work: "homemaker", relation: "single" }, cp("How heard do you feel by your husband?"), "husband to a single person"],
  [{ relation: "unknown" }, cp("How are things with your spouse?"), "spouse with relationship unknown"],
  [{ relation: "married", inlawsHome: "no" }, cp("How is it living with your in-laws?"), "assumes living with in-laws"],
  [{ relation: "separated" }, cp("How often does sasural tension come up?"), "sasural to a separated person"],
  [{ kids: "no" }, cp("How are your children doing at school?"), "children with none"],
  [{ loans: "no" }, cp("How do the EMI payments sit on your mind?"), "EMI with no loans"],
  [{ loans: "no" }, cp("What is hardest?", "point to the step: list every loan."), "loan step in If yes with no loans"],
  [{ father: "passed" }, cp("How is your father these days?"), "father who passed"],
  [{ father: "unknown" }, cp("How is your father these days?"), "father unknown"],
  [{ siblings: "none" }, cp("How are things with your brothers?"), "brothers with none"],
  [{ relation: "single" }, cp("How are things with your partner?"), "partner to a single person"],
  [{ work: "business", partners: "no" }, cp("How often do disputes come up with partners?"), "business partners not on record"],
  [{ kids: "planning" }, cp("How long have you been trying to conceive?"), "fertility question (never raise)"],
  [{}, cp("Do you fear an accident?"), "never-raise topic"],
  [{ work: "business" }, "Chart point (Mars, habit to watch): Listen for: office politics. If yes (they name it themselves): x. Chart basis: y.", "Listen for with a job word"],
  [{}, "Say: You will be fine.", "Say line"],
  [{}, "Cover: tell them “Your chart shows a very strong future ahead for you”.", "quoted script"],
  [{}, "Chart point (Sun, blocked): Ask: What is hardest? Chart basis: x.", "chart point without If yes"],
  [{}, "Cover: the 0 remedies to start this week (), the practical step.", "broken empty remedy list (Neeti mock call)"]];
for (const [f, line, name] of NEG) ok(checkGuide(doc(f, ["Ask: What is hardest for you right now?", cp("How is it going?"), line])).length > 0, "gate missed: " + name);
// a worry with no chart question at all
ok(checkGuide(doc({}, ["Ask: What is hardest for you right now?"])).some(m => /no chart question/.test(m)), "gate missed: worry without a chart question");
// no facts line
ok(checkGuide("## 1. Opener\n- Ask: hi\n").length > 0, "gate missed: no facts line");
// the client's own words allow the word they used (single client asking about marriage)
ok(checkGuide(doc({ relation: "single" }, ["Ask: What is hardest?", cp("Who is guiding the search for your marriage?")], "shaadi, your marriage")).length === 0, "allow-list: the client's own words");
// a clean guide passes
ok(checkGuide(doc({ work: "business", loans: "yes" }, ["Ask: What is hardest?", cp("How late do customers pay?"), cp("Which loans keep rolling over?")])).length === 0, "clean business guide fails");

// why-not section (owner 8 Dec 2026): gems only as "no <gem> ("
const WNOK = "# 6. Why these remedies, and not the usual ones\n- **Venus**, conduct only: no diamond, opal or white sapphire (it would push it past enough), no daan of curd or ghee (x).\n**For every planet:** no gems, costly pujas.\n# 7. Rules\n";
ok(checkWhyNot(WNOK).fails.length === 0, "why-not: a clean section fails");
for (const [bad, name] of [["- Mars: wear ruby or pearl (good).", "gem recommended"], ["- Mars: no harm in a ruby (x).", "'no harm in a ruby'"], ["- Moon: Pearl.", "bare gem name"], ["- Moon: no moti (x).", "Hindi gem name"]])
  ok(checkWhyNot(WNOK.replace("# 7.", bad + "\n# 7.")).fails.length > 0, "why-not gate missed: " + name);
ok(checkWhyNot("# 5. Rules\n- wear a ruby\n").fails.length >= 2, "why-not gate missed: section missing and a gem outside it");

// full-reading gate (owner 8 Dec 2026)
const D = "Traditional astrological reading for guidance. Not a guarantee, and not medical, legal or financial advice.";
const FULL = "KUNDLI REPORT\n\n# Your reading\n" + D + "\nDear X,\n# Part 2: Your full reading\n" + D + "\n# Who you are\nx\n# Your nine planets\nx\n# Your twelve houses\nx\n# Your life, area by area\nx\n# Your periods (dasha)\nx\nTraditional reading for guidance; not a guarantee.\n# Doshas, checked one by one\nx\nnot a guarantee.\n# Every remedy, planet by planet\n- LEFT OUT · Gem (Ruby): adds pressure.\n# Part 3: Your chart and calculations\nx\n";
ok(checkFullReading(FULL).fails.length === 0, "full reading: a clean report fails: " + checkFullReading(FULL).fails);
for (const [mut, name] of [[f => f.replace(D + "\nDear", "Dear"), "no disclaimer on page 1"], [f => f.replace("# Part 2: Your full reading", "# Something"), "no Part 2"],
  [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nFunds will overflow in 2027."), "overflow promise"], [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nWear a yellow sapphire."), "gem in Part 2"],
  [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nMonth | Money | Health\nJan | Good | Slow"), "health month column"], [f => f.replace("Traditional reading for guidance; not a guarantee.", ""), "prediction chapter without footer"],
  [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nProfit is guaranteed."), "guaranteed"],
  [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nGood time to conceive in May."), "fertility timing"],
  [f => f.replace("# Part 2: Your full reading\n", "# Part 2: Your full reading\n- Money: clear the costliest loan first.\n").replace("# Your twelve houses\nx", "# Your twelve houses\nLarge wealth through trade."), "money chapter without the loan guard"],
  [f => f.replace("# Part 2: Your full reading\n", "# Part 2: Your full reading\n- Money: clear the costliest loan first.\n").replace("# Your twelve houses\nx", "# Your twelve houses\nWith your loans: any gain read in this chapter comes slowly.\nLarge wealth through trade.").replace("# Your life, area by area\nx", "# Your life, area by area\nWith your loans: any gain read in this chapter comes slowly.\nGains through trade."), "loan guard repeated"],
  [f => f.replace("# Part 2: Your full reading\n", "# Part 2: Your full reading\n- Your remedies: Venus (Part 1).\n").replace("# Your nine planets\nx", "# Your nine planets\n- Venus in Taurus, own sign. It is one of your supports."), "Part 2 calls a remedied planet a support"],
  [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nWear a moti."), "Hindi gem name"]])
  ok(checkFullReading(mut(FULL)).fails.length > 0, "full-reading gate missed: " + name);

// numerology gate (owner 9 Dec 2026; reviewer's seven negative fixtures plus the sync rules)
const NUMF = FULL.replace("# Part 2: Your full reading\n", "# Part 2: Your full reading\n- Your remedies: Venus and Saturn (Part 1).\n").replace("# Your periods (dasha)", "# Your year ahead\nOverall energy of 2027: demanding\n# Your periods (dasha)")
  .replace("# Every remedy, planet by planet", "# Your numbers (numerology)\n- Birth number (mulank) 3 · Jupiter: a teacher.\n- Destiny number (bhagyank) 8 · Saturn: patient. Its planet, Saturn, has its remedy in your plan, so read this as your nature.\n- Numbers that sit well with you: 1 (Sun), 3 (Jupiter).\n- Numbers that sit less well: 5 (Mercury).\n\n- 2027: personal year 1, a year of new starts. Your jyotish year asks for patience, so use it to prepare in small steps.\nName check (\"Ravi\"): it fits you; no change needed. Do not change legal documents for numerology.\n- Mobile number ending 2345: all its digits add up to 1 (Sun): fits you well.\n- Vehicle number ending 4321: all its digits add up to 5 (Mercury): pulls a little against your main numbers. No need to change it. If you change it anyway one day, totals of 1, 3 suit you.\n- LEFT OUT · Crystals, feng-shui items: not advised.\n# Every remedy, planet by planet")
  .replace("# Part 3: Your chart and calculations\nx", "# Part 3: Your chart and calculations\n# Favourable basics\n- Your ruling planet: Moon\n");
ok(checkNumerology(NUMF, { required: true }).fails.length === 0, "numerology: a clean report fails: " + checkNumerology(NUMF, { required: true }).fails);
for (const [mut, name] of [[f => f.replace("sit well with you: 1 (Sun)", "sit well with you: 6 (Venus), 1 (Sun)"), "remedy planet's number called good"],
  [f => f.replace("sit less well: 5 (Mercury)", "sit less well: 5 (Mercury), 2 (Moon)"), "ruling planet's number called hard"], [f => f.replace("sit less well: 5 (Mercury)", "sit less well: 5 (Mercury), 8 (Saturn)"), "remedy planet's number called hard"],
  [f => f.replace("add up to 1 (Sun): fits you well", "add up to 6 (Venus): fits you well"), "phone total of a remedy planet called a fit"], [f => f.replace("totals of 1, 3 suit you", "totals of 1, 8 suit you"), "suggests a remedy planet's total"],
  [f => f.replace(" Its planet, Saturn, has its remedy in your plan, so read this as your nature.", ""), "remedied bhagyank planet without the looked-after line"],
  [f => f.replace("# Your nine planets\nx", "# Your nine planets\n- **Mercury** in Virgo. It is your strongest support."), "support planet's number called less well"],
  [f => f.replace("# Your nine planets\nx", "# Your nine planets\n- **Sun** in Leo. It shows a little too much in your life."), "too-much planet's number called well"],
  [f => f.replace("# Your nine planets\nx", "# Your nine planets\n- **Jupiter** in Pisces. It is steady; best left as it is."), "left-as-it-is planet's number judged"],
  [f => f.replace(" Your jyotish year asks for patience, so use it to prepare in small steps.", ""), "personal year 1 in a demanding year"],
  [f => f.replace("- LEFT OUT · Crystals, feng-shui items: not advised.", "Keep a crystal for missing 5."), "crystal advised"],
  [f => f.replace(" Do not change legal documents for numerology.", ""), "name check without the legal line"],
  [f => f.replace("ending 2345", "9000012345"), "full phone number shown"], [f => f.replace("ending 2345", "90000 12345"), "spaced phone number shown"],
  [f => f.replace("- Numbers that sit well", "Lucky colours: white.\n- Numbers that sit well"), "second colour list"], [f => f.replace("a teacher.", "a teacher. 6 is lucky for you."), "'lucky' for a remedy planet"],
  [f => f.replace("a teacher.", "a teacher. Chant the Jupiter mantra on Thursdays."), "new prayer added"], [f => f.replace("# Your numbers (numerology)", "# Your numbers"), "chapter missing"]])
  ok(checkNumerology(mut(NUMF), { required: true }).fails.length > 0, "numerology gate missed: " + name);

// numerology maths (worked examples from the sources and by hand)
{ const E = require("./dist/kundli_engine.js")._t;
  ok(E.personalYear(15, 3, 2025) === 9, "personal year 15 Mar 2025 = 9 (astrotalk example)"); ok(E.personalYear(23, 7, 2026) === 4, "personal year 23 Jul 2026 = 4 (astromedha example)");
  ok(E.personalYear(1, 1, 2025) === 2, "personal year 1 Jan 2025 = 2"); ok(E.personalMonth(5, 12) === 8, "personal month 5 + Dec = 8");
  ok(E.cleanPhone("+91 98765-43210") === "9876543210" && E.cleanPhone("09876543210") === "9876543210" && E.cleanPhone("12345") === null, "phone cleaning");
  ok(E.cleanPlate("MP09 AB 4321") === "094321", "plate digits only");
  ok(E.chaldean("Simran Mehta") === 35, "Chaldean Simran Mehta = 35 (astrotalk example)");
  const L = E.loShu(12, 6, 1984, 3, 4); ok(L.count[4] === 2 && L.count[1] === 2 && L.missing.join() === "5,7", "Lo Shu 12-06-1984 + 3 + 4");
  ok(E.numRel(1, 4) === "friend" && E.numRel(2, 7) === "friend", "Cheiro links 1-4 and 2-7"); ok(E.numRel(1, 8) === "enemy" && E.numRel(8, 1) === "enemy", "Sun-Saturn hostile both ways");
  ok(E.numRel(4, 9) === "enemy" && E.numRel(7, 5) === "neutral", "Rahu and Ketu rows");
  for (let a = 1; a <= 9; a++) for (let b = 1; b <= 9; b++) ok(E.numRel(a, b) === E.numRel(b, a), "friendship symmetric " + a + "," + b);
  const nc = (extra = {}) => JSON.stringify(E.numbersChapter(Object.assign({ inp: { date: [1995, 9, 21], nowY: 2026, nowM: 12, name: "X" }, mul: 3, bhag: 9, jy: () => ({ cls: "neutral" }), basicsP: "Moon", debt: false, minor: false, IN: { daily_name: "Jyoti" } }, extra)));
  ok(/try a spelling that sounds the same[^"]*(Jyooti|Jyothi)/.test(nc()), "name check suggests a same-sounding spelling when the name pulls against both numbers");
  ok(!/Jyooti/.test(nc({ jy: p => ({ cls: p === "Jupiter" ? "plan" : "neutral" }) })), "name check never suggests a spelling whose planet Part 1 looks after");
  ok(!/Name check/.test(nc({ minor: true })), "no name check for a minor");
  { const t = nc(), placed = [1, 2, 3, 4, 5, 6, 7, 8, 9].map(n => (t.match(new RegExp("\\b" + n + " \\((Sun|Moon|Jupiter|Rahu|Mercury|Venus|Ketu|Saturn|Mars)\\)(, |\\.)", "g")) || []).length);
    ok(placed.every(k => k >= 1), "every number 1-9 is placed in a group: " + placed); ok(/already strong enough in you[^"]*9 \(Mars\)/.test(t), "a number repeated 3+ times in the Lo Shu grid (9999) is 'already strong enough'"); }
  ok(/Do not change legal documents/.test(nc()), "name check carries the legal line");
  ok(!/\d{6,}/.test(nc({ IN: { phone: "+91 98765 43210", vehicle: "DL 3C AB 1234" } })) && /ending 3210/.test(nc({ IN: { phone: "+91 98765 43210" } })), "phone shown by last 4 digits only");
  ok(/2027: personal year 5[^"]*small steps/.test(nc({ careYears: { 2027: "In your jyotish reading the slow planets make 2027 a demanding year" } })) && !/2027: personal year 5[^"]*small steps/.test(nc()), "personal year 5 softened only in a care year");
  ok(/any extra money goes to the costliest loan/.test(nc({ debt: true })) || !/money matters/.test(nc()), "personal month 8 carries the loan line for a client with loans");
  ok(E.spellings("Ravi").every(x => /^R/.test(x)) && E.spellings("Ravi").length > 0, "spelling variants keep the name"); }

// 2. positive matrix from the generator's own bank
const ctx = {}; vm.createContext(ctx); vm.runInContext(fs.readFileSync(path.join(__dirname, "src/guide.js"), "utf8") + ";this.GQ=GQ;this.guideFit=guideFit;this.guideHouse=guideHouse;this.guideQuestion=guideQuestion;this.guideBank=guideBank;this.guideWords=guideWords;this.guideContext=guideContext;this.guideFactsLine=guideFactsLine;", ctx);
const persona = JSON.parse(fs.readFileSync(path.join(__dirname, "../astro-engine/rules/planet_persona.json"), "utf8"));
const WORK = ["job", "business", "student", "homemaker", "notworking", "unknown"], REL = ["married", "committed", "single", "separated", "widowed", "unknown"];
const PL = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"];
const BANKS = { money: ["savings_retention"], debt: ["debt_loans"], business: ["business"], career: ["career_job"], marriage: ["marital_harmony"], family: ["family_harmony"], in_laws: ["in_laws"] };
let n = 0, empty = 0;
for (const work of WORK) for (const rel of REL) for (const loans of ["yes", "no", "unknown"]) for (const inl of ["yes", "no", "unknown"]) for (const partners of ["yes", "no"]) {
  if (partners === "yes" && work !== "business") continue;
  const tags = ["work:" + work, "relation:" + rel].concat(loans === "yes" ? ["loans:yes"] : [], inl === "yes" ? ["lives_with:in_laws"] : [], partners === "yes" ? ["business:partners"] : []);
  for (const [grp, keys] of Object.entries(BANKS)) {
    if (grp === "in_laws" && rel !== "married") continue;                 // in-laws worry implies married; context infers it
    if (grp === "debt" && loans === "no") continue;                       // the engine drops Debt when there is no loan
    const input = loans === "unknown" ? { intake: null, profile: { work: work === "unknown" ? undefined : work, relation: rel === "unknown" ? undefined : rel } } :
      { intake: { tags, children: "None", mother: "Living", father: "Passed away", siblings: ["None"] }, profile: {} };
    const c = ctx.guideContext(input, keys), lines = ["Ask: What is hardest?"], bank = ctx.guideBank(keys.map(k => ({ key: k })), grp, c);
    for (const p of PL) { const q = ctx.guideQuestion(bank, p, c); if (!q) { if (grp !== "debt") empty++; continue; } lines.push(cp(q.q)); n++; }
    for (const p of PL) for (const f of Object.values(persona[p].faults)) for (const e of f.effects || []) { const t = ctx.guideFit(e, c); if (t) lines.push("Chart point (" + p + ", habit to watch): Listen for: " + t + ". If yes (they name it themselves): x. Chart basis: y."); }
    for (const h of [1, 2, 3, 4, 6, 9, 10, 11, 12]) lines.push("Ask: What was happening between 2010 and 2012? Count a hit only if they name it unprompted: strain around " + ctx.guideHouse(h, c) + ". Chart basis: z.");
    const text = doc({}, lines).replace(/Life facts the questions use: [^\n]*/, ctx.guideFactsLine(c) + " Questions never assume a fact marked unknown.");
    const fl = checkGuide(text);
    if (fl.length) { ok(false, "matrix " + JSON.stringify({ work, rel, loans, inl, partners, grp }) + ": " + fl[0]); break; }
  }
}
ok(empty === 0, "some worry bank has no question for a planet (" + empty + ")");
console.log("checked " + n + " generated questions");
console.log(fail ? "GUIDE GATE TESTS: FAIL (" + fail + ")" : "GUIDE GATE TESTS: PASS"); process.exit(fail ? 1 : 0);
