// phal_gate.js : release gate for the Kundli Phal report (scope phal, English and Hindi). Owner 9 Dec 2026.
// Checks on the client_gate charts: builds in both languages; nine planet cards; no repeated sentence; no markdown bold,
// em dash or stacked brackets; one disclaimer chapter; no death, illness, accident, divorce or pregnancy prediction;
// gems only as "do not wear"; no long digit runs (phone or vehicle numbers stay hidden); Hindi report is in Hindi.
const { execFileSync } = require("child_process"), fs = require("fs"), path = require("path");
const PEOPLE = [
  { name: "Gate Asha", date: "1985-12-14", time: "19:01", place: "Lucknow", gender: "female", problems: "shaadi mein deri, career growth", extra: ["--relation", "single", "--work", "job"] },
  { name: "Gate Ravi", date: "1978-03-02", time: "05:40", place: "Jaipur", gender: "male", problems: "money, debt, business", extra: ["--relation", "married", "--work", "business", "--kids", "yes", "--debt", "yes", "--phone", "9876543210", "--vehicle", "RJ14CA1234"] },
  { name: "Gate Meera", date: "1996-07-21", time: "23:15", place: "Pune", gender: "female", problems: "job, stress, health", extra: ["--relation", "committed", "--work", "job"] },
  { name: "Gate Ravi Secular", date: "1978-03-02", time: "05:40", place: "Jaipur", gender: "male", problems: "money, debt, business", extra: ["--relation", "married", "--work", "business", "--debt", "yes", "--preference", "secular"] },
  { name: "Gate Secular", date: "1990-01-09", time: "12:00", place: "Delhi", gender: "male", problems: "career, money", extra: ["--preference", "secular", "--work", "job"] }];
let fail = 0; const bad = m => { console.log("FAIL " + m); fail++; };
for (const p of PEOPLE) for (const L of ["en", "hi"]) {
  const out = "/tmp/phgate_" + p.name.replace(/ /g, "_") + "_" + L + ".txt";
  execFileSync("node", [path.join(__dirname, "dist/make_report.js"), "--name", p.name, "--date", p.date, "--time", p.time, "--place", p.place, "--gender", p.gender,
    "--problems", p.problems, "--today", "2026-12-05", "--scope", "phal", "--lang", L, "--copy", "client", "--format", "text", "--out", out, ...p.extra], { stdio: ["ignore", "ignore", "pipe"] });
  const t = fs.readFileSync(out, "utf8"), id = p.name + " (" + L + ")";
  if (/could not be built/.test(t)) { bad(id + ": " + t.split("\n").find(l => /could not/.test(l))); continue; }
  const heads = (t.match(/^### .+$/gm) || []).filter(h => /(house|भाव),/.test(h)); if (heads.length !== 9) bad(id + ": " + heads.length + " planet cards, not 9");
  if (/\*\*|—|\)\s*\(|\(\(/.test(t.replace(/\(R\)/g, ""))) bad(id + ": markdown bold, em dash or stacked brackets");
  const sents = t.split(/(?<=[.।])\s+/).map(x => x.trim()).filter(x => x.length > 40 && !/^\|/.test(x) && !/ \| /.test(x)); const seen = new Set();
  for (const s of sents) { if (seen.has(s)) { bad(id + ": repeated sentence: '" + s.slice(0, 70) + "…'"); break; } seen.add(s); }
  if (/\b(you will die|will die|divorce will|you will (get|have|fall) (ill|sick|cancer)|accident will|will conceive|pregnan)/i.test(t) || /(मृत्यु होगी|मौत होगी|तलाक होगा|दुर्घटना होगी|बीमार होंगे|गर्भ)/.test(t.replace(/मृत्यु, बीमारी, दुर्घटना या तलाक की भविष्यवाणी नहीं/, ""))) bad(id + ": a banned prediction");
  if (/\b(wear|पहनें)\b[^.\n।]*(ruby|pearl|coral|emerald|sapphire|diamond|hessonite|cat's eye|माणिक|मोती|मूंगा|पन्ना|पुखराज|नीलम|हीरा|गोमेद|लहसुनिया)/i.test(t.replace(/(Do not wear|न पहनें|not to wear)[^\n]*/gi, "").replace(/^.*(Gemstones not to wear|ये रत्न न पहनें)[\s\S]*?(?=\n### |\n# )/m, "").replace(/^(Ruby|Pearl|Red coral|Emerald|Yellow sapphire|Blue sapphire|Diamond|Hessonite|Cat's eye|माणिक|मोती|मूंगा|पन्ना|पुखराज|नीलम|हीरा|गोमेद|लहसुनिया)[^\n]*$/gim, ""))) bad(id + ": a gem advised to wear");
  { const m = t.replace(/70429 07118|917042907118/g, "").match(/\d{6,}|\d{5}[\s-]\d{5}/); if (m) bad(id + ": a long digit run '" + m[0].slice(0, 3) + "…'"); }
  if ((t.match(/^# (Please read|ज़रूरी बात)$/gm) || []).length !== 1) bad(id + ": the disclaimer chapter is missing or repeated");
  if (L === "hi") { const lat = (t.split("\n# ").slice(1).join(" ").match(/\b[A-Za-z]{4,}\b/g) || []).filter(w => !/^(Kundli|Phal|Born|Bhiwani|Rohtak|India|Gate|Asha|Ravi|Meera|Secular|Lucknow|Jaipur|Pune|Delhi|WhatsApp|https|tarot|talk|wa)$/i.test(w)); if (lat.length > 12) bad(id + ": too much English in the Hindi report (" + lat.slice(0, 8).join(", ") + ")"); }
  if (/secular/.test(p.extra.join(" ")) && /(Hanuman|Chalisa|prayer|पूजा|पाठ|चालीसा|Durga|Shiva|Lakshmi|Ganesha|हनुमान|दुर्गा|शिव|लक्ष्मी|गणेश|Lal Kitab|लाल किताब)/.test(t)) bad(id + ": prayer or Lal Kitab in a secular report");
  if (p.extra.includes("--debt") && !/(Never borrow|कभी उधार)/.test(t)) bad(id + ": debt guard missing");
}
console.log(fail ? "PHAL GATE: FAIL (" + fail + ")" : "PHAL GATE: PASS");
process.exit(fail ? 1 : 0);
