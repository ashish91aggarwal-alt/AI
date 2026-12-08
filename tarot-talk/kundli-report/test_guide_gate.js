// Tests for guide_gate.js (guide v2, 8 Dec 2026). Run: node test_guide_gate.js
// 1. Negative: each clash the owner named (a "boss" question to a business owner, etc.) must fail.
// 2. Positive matrix: every question in the generator's bank, and every persona effect it rewords, for every life
//    profile, must pass the gate, and every worry bank must keep a question for every planet (no emptied worry).
const fs = require("fs"), path = require("path"), vm = require("vm");
const { checkGuide, checkWhyNot, checkFullReading } = require("./guide_gate.js");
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
  [f => f.replace("# Part 2: Your full reading\n", "# Part 2: Your full reading\n- Your remedies: Venus (Part 1).\n").replace("# Your nine planets\nx", "# Your nine planets\n- Venus in Taurus, own sign. It is one of your supports."), "Part 2 calls a remedied planet a support"],
  [f => f.replace("# Your life, area by area\nx", "# Your life, area by area\nWear a moti."), "Hindi gem name"]])
  ok(checkFullReading(mut(FULL)).fails.length > 0, "full-reading gate missed: " + name);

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
