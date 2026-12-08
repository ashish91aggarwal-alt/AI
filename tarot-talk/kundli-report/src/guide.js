// ================= guide.js : Sakshi's consultation guide v2 (owner 8 Dec 2026) =================
// Questions, not scripts. Every chart point becomes one open question about the client's real life, worded from the
// facts the client gave (intake tags, or --work/--relation/--kids/--debt), then what to do if they confirm.
// Unknown facts are never assumed. guide_gate.js checks the printed questions against the printed facts on its own.
// Design: reviews/2026-12-consult-guide/DESIGN_v2_questions.md

const G_WORK = { job: "job", business: "business", "self-employed": "business", student: "student", homemaker: "homemaker", notworking: "notworking", retired: "notworking" };

function guideContext(input, askedKeys) {
  const IN = input.intake || null, P = input.profile || {}, T = new Set((IN && IN.tags) || []);
  const tv = p => { for (const t of T) if (t.startsWith(p + ":")) return t.slice(p.length + 1); return null; };
  const from = {};
  let work = G_WORK[tv("work") || P.work || ""] || "unknown";
  if (work === "unknown" && askedKeys.some(k => /business|entrepreneur/.test(k))) { work = "business"; from.work = "their worry"; }
  const business = work === "business" ? "yes" : askedKeys.some(k => /business|entrepreneur/.test(k)) ? "yes" : "unknown";
  if (business === "yes" && work !== "business") from.business = "their worry";
  let relation = ({ married: "married", committed: "committed", single: "single", separated: "separated", widowed: "widowed" })[tv("relation") || P.relation || ""] || "unknown";
  if (relation === "unknown" && askedKeys.includes("in_laws")) { relation = "married"; from.relation = "their worry"; }
  if (relation === "unknown" && askedKeys.some(k => /marital|intimacy/.test(k))) { relation = "committed"; from.relation = "their worry"; }
  let kids = T.has("kids:yes") ? "yes" : T.has("kids:planning") ? "planning" : T.has("kids:no") ? "no" : IN ? ({ None: "no", Planning: "planning", "Trying for a long time": "planning" })[IN.children] || "unknown" : ({ yes: "yes", no: "no", planning: "planning" })[P.kids] || "unknown";
  let loans = T.has("loans:yes") ? "yes" : IN ? "no" : ({ yes: "yes", no: "no" })[P.debt] || "unknown";
  if (loans === "unknown" && askedKeys.some(k => /debt/.test(k))) { loans = "yes"; from.loans = "their worry"; }
  const inlawsHome = T.has("lives_with:in_laws") ? "yes" : IN ? "no" : "unknown";
  const parent = w => T.has(w + ":passed") ? "passed" : T.has(w + ":living") || (IN && IN[w] === "Living") ? "living" : "unknown";
  const siblings = T.has("siblings:none") ? "none" : T.has("siblings:some") || (IN && (IN.siblings || []).length) ? "some" : "unknown";
  const moneyControl = T.has("money_control:no") || (input.problems && input.problems.start_with && input.problems.start_with.money_control_note) ? "no" : IN ? "yes" : "unknown";
  return { work, relation, kids, loans, inlawsHome, mother: parent("mother"), father: parent("father"), siblings,
    partners: T.has("business:partners") ? "yes" : IN ? "no" : "unknown", business, moneyControl, privacy: T.has("lives_with:in_laws") || moneyControl === "no", gender: String(input.gender || P.gender || "").toLowerCase(), from, form: !!IN };
}

// the one line the gate reads: keep this format
function guideFactsLine(c) {
  const f = (k, v) => k + ": " + v + (c.from[k === "relationship" ? "relation" : k] ? " (from " + c.from[k === "relationship" ? "relation" : k] + ")" : "");
  return "Life facts the questions use: " + [f("work", c.work), f("business", c.business), f("relationship", c.relation), f("children", c.kids), f("loans", c.loans),
    "in-laws at home: " + c.inlawsHome, "decides own money: " + c.moneyControl, "mother: " + c.mother, "father: " + c.father, "siblings: " + c.siblings, "business partners: " + c.partners].join("; ") + ".";
}

// words that depend on the life; never a word the facts do not support
function guideWords(c) {
  const W = c.work;
  return {
    income: { job: "salary", business: "business income", homemaker: "household money", student: "pocket money", notworking: "money coming in" }[W] || "income",
    auth: { job: "your boss or seniors", business: "officials or big clients", homemaker: "elders at home", student: "the people who guide you" }[W] || "people in authority",
    atwork: { job: "at work", business: "in the business", homemaker: "in running the home", student: "in your studies" }[W] || "in your daily work",
    bpeople: c.partners === "yes" ? "partners, staff or suppliers" : "staff or suppliers",
    people: { job: "colleagues", business: c.partners === "yes" ? "partners, staff or suppliers" : "staff or suppliers", homemaker: "family members", student: "people your age" }[W] || "people around you",
    spouse: c.relation === "married" ? "your spouse" : c.relation === "committed" ? "your partner" : "the other person",
    inl: c.inlawsHome === "yes" ? "at home" : c.inlawsHome === "no" ? "on visits or calls" : "with the in-laws" };
}
const gFill = (s, w) => s.replace(/\{(\w+)\}/g, (m, k) => w[k] || m);

// planet x area questions (one concrete, open-ended check of a chart point). key = a plan-step pattern for "If yes".
const GQ = {
  money: {
    Sun: ["How much of the {income} goes on keeping up standing: functions, gifts, doing what is expected?", /cap|want/i],
    Moon: ["When you feel low or worried, what happens to your spending?", /24-hour|wait|write down|note every|log/i],
    Mars: ["How quickly are money decisions made: the same day, or after a cooling-off time?", /24-hour|wait/i],
    Mercury: ["How up to date are your bills, accounts and money papers?", /account|write down|log/i],
    Jupiter: ["How much money goes out to others (helping family, lending, social or religious giving) compared to what you can spare?", /lend|cap|giving/i],
    Venus: ["How much of the {income} goes on comfort: clothes, outings, things for the home?", /cap|want|shopping|no-shopping/i],
    Saturn: ["Which old bills, fees or repairs keep eating the {income}?", /clear|buffer|emergency/i],
    Rahu: ["Has money gone into a scheme, app, trading or offer that promised quick returns?", /verify|free|Financial Literacy/i],
    Ketu: ["How closely do you follow where the money goes each month?", /write down|log|account/i] },
  debt: {
    Mars: ["Was any loan taken in a hurry, or taken to pay another loan?", /loan|costliest|lender/i],
    Saturn: ["Which loans are old ones that keep rolling over?", /loan|lender/i],
    Moon: ["How much do the loan payments sit on your mind, day and night?", /loan|counsel/i],
    Jupiter: ["Was any loan taken on trust, without full paperwork?", /loan/i] },
  business: {
    Sun: ["Which licences, tax or government papers are pending?", /tax|licen/i],
    Moon: ["How much does the business swing between good months and empty ones?", /forecast|buffer/i],
    Mars: ["How often do disputes come up with {bpeople}?", /agreement|dispute|settle/i],
    Mercury: ["How late do customers pay, and how up to date are the accounts?", /dues|collect|account/i],
    Jupiter: ["How often do you give goods or credit on trust, without paperwork?", /dues|collect|credit/i],
    Venus: ["How much goes on the look of the place (decor, display) before sales justify it?", /stock/i],
    Saturn: ["Where do long hours go in, while growth stays slow?", /forecast/i],
    Rahu: ["Did you expand or invest fast on a promise of big returns?", /expand|forecast/i],
    Ketu: ["How is your own interest in the business these days?", /a^/i] },
  career: {
    Sun: ["How well is your work seen and credited by {auth}?", /visible|credit/i],
    Moon: ["How settled does your work feel: same role and line, or changing often?", /a^/i],
    Mars: ["How often do clashes come up with {auth} or {people}?", /conflict|settle/i],
    Mercury: ["Which of your skills are not being used {atwork}?", /course/i],
    Jupiter: ["Who guides you {atwork}: is there someone experienced you trust?", /mentor/i],
    Venus: ["How much do you enjoy the work itself, apart from the money?", /a^/i],
    Saturn: ["Where are you working hard but seeing results late?", /a^/i],
    Rahu: ["How restless are you to jump to something bigger, or abroad?", /a^/i],
    Ketu: ["How connected do you feel to the work you do now?", /a^/i] },
  marriage: {
    Sun: ["How are decisions made between you and {spouse}: together, or is there a pull over who decides?", /a^/i],
    Moon: ["How heard do you feel by {spouse}?", /a^/i],
    Mars: ["What happens when a small disagreement with {spouse} starts?", /a^/i],
    Mercury: ["How often do talks with {spouse} turn into misunderstandings?", /a^/i],
    Jupiter: ["How much do elders' views come between the two of you?", /a^/i],
    Venus: ["How much time is there for just the two of you, apart from duties?", /a^/i],
    Saturn: ["Where has duty or distance taken the place of warmth?", /a^/i],
    Rahu: ["What recent change (a move, a new job, outside pressure) has unsettled things between you?", /a^/i],
    Ketu: ["When things get hard, does one of you go quiet or withdraw?", /a^/i] },
  marriage_timing: {
    Sun: ["How much do family standing and status shape the choice?", /a^/i],
    Moon: ["How ready do you feel yourself, apart from the pressure around you?", /a^/i],
    Mars: ["When talks with a family start, what usually breaks them?", /a^/i],
    Mercury: ["Who is actively doing the search now, and how?", /a^/i],
    Jupiter: ["Who guides the search: elders, family or you?", /a^/i],
    Venus: ["When proposals come, what usually stops them?", /a^/i],
    Saturn: ["Which conditions set by the family slow the search?", /a^/i],
    Rahu: ["How open is the search to someone from outside your city or circle?", /a^/i],
    Ketu: ["How sure do you feel that you want marriage now?", /a^/i] },
  family: {
    Sun: ["How are decisions made at home, and who has the last word?", /a^/i],
    Moon: ["How much does tension at home stay on your mind when you are away from it?", /a^/i],
    Mars: ["What do arguments at home usually start over?", /a^/i],
    Mercury: ["How often do talks at home turn into misunderstandings?", /a^/i],
    Jupiter: ["Where do elders' views clash with yours?", /a^/i],
    Venus: ["How much disagreement is there about spending on the home?", /budget|cap/i],
    Saturn: ["How much of the duty at home falls on you?", /a^/i],
    Rahu: ["How much do outside opinions (relatives, neighbours) weigh on the home?", /a^/i],
    Ketu: ["When it gets hard at home, do you pull away?", /a^/i] },
  in_laws: {
    Sun: ["How are decisions made in the house, and who has the last word?", /a^/i],
    Moon: ["How long do comments {inl} stay on your mind?", /a^/i],
    Mars: ["What happens when a small issue comes up {inl}?", /a^/i],
    Mercury: ["How easy is it for you to say what you need {inl}?", /a^/i],
    Jupiter: ["Where do the elders' traditions clash with how you want to live?", /a^/i],
    Venus: ["When your ways or spending are commented on, how does it sit with you?", /a^/i],
    Saturn: ["Which duties do you carry {inl} without thanks?", /a^/i],
    Rahu: ["Where do you feel caught between people at home?", /a^/i],
    Ketu: ["How much do you keep your distance to avoid fights?", /a^/i] } };

// what the client can work on for each planet (short form of planet_persona "your part"), for "If yes"
const G_PART = { Sun: "make their own decisions and own the results", Moon: "name feelings early; worries on paper, not in the head", Mars: "slow down; settle, don't fight",
  Mercury: "check before they speak, send or sign", Jupiter: "generous within limits; nothing lent without paper", Venus: "enjoy with limits",
  Saturn: "pace themselves; clear old backlogs one by one", Rahu: "keep things in the open; check before they trust", Ketu: "stay present and connected" };

// persona effects worded for the life; null = drop (the fact it needs is not known)
function guideFit(text, c) {
  const job = c.work === "job", biz = c.work === "business", home = c.work === "homemaker";
  let t = String(text);
  if (/stomach|illness|disease/i.test(t)) return null;
  if (!job) t = t.replace(/office politics/i, "people working against you behind your back")
    .replace(/\bseniors\b/i, biz ? "officials or big clients" : home ? "elders at home" : "people in authority")
    .replace(/\bboss\b/i, biz ? "an official or big client" : home ? "an elder at home" : "someone in authority");
  if (/marriage|romance|partner feels/i.test(t) && !["married", "committed"].includes(c.relation)) return null;
  t = t.replace(/spouse or partners/i, c.relation === "married" ? (c.partners === "yes" ? "your spouse or partners" : "your spouse") : c.partners === "yes" ? "partners" : "family")
    .replace(/\bpartner feels\b/i, c.relation === "married" ? "spouse feels" : "partner feels");
  if (c.loans !== "yes") { if (/borrow/i.test(t)) return null; t = t.replace(/debts or disputes/i, "disputes").replace(/duties and debts/i, "duties"); }
  if (/\bfather or boss\b/i.test(t)) t = t.replace(/a father or boss/i, "a father figure or someone in authority");
  return t;
}

// past-period themes, by house, worded for the life (never parents, siblings or loans unless the facts allow)
function guideHouse(h, c) {
  return ({ 1: "your confidence and energy", 2: "family money", 3: c.siblings === "some" ? "your own efforts and your brothers or sisters" : "your own efforts", 4: "home life",
    6: c.loans === "yes" ? "loans, disputes or daily work" : "disputes or daily work", 9: "luck and guidance from elders",
    10: c.work === "job" ? "your job and standing" : c.work === "business" ? "the business and your standing" : "work and standing",
    11: "gains and friends", 12: "expenses or time away from home" })[h] || null;
}

// life areas the "not asked" section may raise only when the facts fit
const G_NA_NEEDS = { career_job: c => c.work === "job", business: c => c.work === "business", entrepreneurship: c => c.work === "business", leadership: c => ["job", "business"].includes(c.work),
  sales_negotiation: c => ["job", "business"].includes(c.work), competitive_exams: c => c.work === "student", public_image_online: c => ["job", "business"].includes(c.work), education_school: c => c.work === "student",
  higher_education: c => c.work === "student", siblings: c => c.siblings === "some", debt_loans: c => c.loans === "yes", in_laws: c => c.relation === "married",
  marriage_timing: c => c.relation === "single", rental_tenancy: () => false };

// which question bank a worry uses
function guideBank(areas, jgroup, c) {
  const keys = areas.map(a => a.key);
  if (jgroup === "debt" || (jgroup === "money" && keys.some(k => /debt/.test(k)) && c.loans === "yes")) return "debt+money";
  if (jgroup === "marriage") return keys.includes("marriage_timing") || c.relation === "single" || c.relation === "unknown" ? "marriage_timing" : "marriage";
  return jgroup;
}
function guideQuestion(bank, planet, c) {
  const W = guideWords(c);
  for (const b of bank === "debt+money" ? ["debt", "money"] : [bank]) { const e = GQ[b] && GQ[b][planet]; if (e) return { q: gFill(e[0], W), key: e[1] }; }
  return null;
}
