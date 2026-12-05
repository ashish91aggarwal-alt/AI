// CLIENT GATE: the short client copy must stay readable, kind and honest (mock-client test, Dec 2026).
// Checks on synthetic people (not clients): length, no jargon or fear words, no repeated sentences across
// answer cards, safety and honesty lines present, every hidden item logged in Sakshi's copy.
// Run: node client_gate.js   (must print PASS before any commit, republish or skill rebuild)
const { execFileSync } = require("child_process"), fs = require("fs"), path = require("path");
const PEOPLE = [
  { name: "Gate Asha", date: "1985-12-14", time: "19:01", place: "Lucknow", gender: "female", problems: "shaadi mein deri, career growth", extra: ["--relation", "single", "--work", "job"] },
  { name: "Gate Meera", date: "1990-02-17", time: "17:41", place: "Pune", gender: "female", problems: "family peace, sasural, health, stress", extra: ["--relation", "married", "--work", "homemaker"] },
  { name: "Gate Ravi", date: "1985-11-27", time: "12:28", place: "Ludhiana", gender: "male", problems: "money not staying, business loss, debt", extra: ["--relation", "married", "--work", "business", "--kids", "yes", "--debt", "yes"] },
  { name: "Gate Om", date: "1991-11-04", time: "06:35", place: "Bhiwani", gender: "male", problems: "money, debt, career, health, family, marriage, stress", extra: ["--relation", "married", "--debt", "yes", "--kids", "yes"] }];
const BANNED = [/(?<!\()lagna lord/i, /avastha/i, /argala/i, /tajika/i, /muntha/i, /vedha/i, /bindu/i, /antardasha/i, /debilitat/i, /\bcombust/i, /\bis weak\b|\bweak (planet|sign|in)\b/i, /heavier/i,
  /go steady/i, /\[F\d\]/, /gem(stone)?s?\b/i, /sudden loss/i, /hidden enem/i, /\bdeath\b|\bdie\b/i, /divorce/i, /accident/i, /\bundefined\b|\bnull\b|NaN/, /you will\b/i,
  /presses on this area/i, /Ashraf|JAMA|BMJ|QJE/, /servant crushed/i, /\bsilver\b|\bgold\b/i, /For your astrologer/i, /\bdaughter\b/i];
const MUST = [/Dear \w+/, /not a tested forecast/, /14416/, /70429 07118/, /Never borrow/, /does not beat chance/];
let fail = 0; const bad = m => { console.log("FAIL " + m); fail++; };
for (const p of PEOPLE) {
  const out = "/tmp/cgate_" + p.name.replace(/ /g, "_") + ".txt";
  execFileSync("node", [path.join(__dirname, "dist/make_report.js"), "--name", p.name, "--date", p.date, "--time", p.time, "--place", p.place, "--gender", p.gender,
    "--problems", p.problems, "--today", "2026-12-05", "--format", "text", "--out", out, ...p.extra], { stdio: ["ignore", "ignore", "pipe"] });
  const t = fs.readFileSync(out, "utf8"), sk = fs.readFileSync(out.replace(/\.txt$/, " (Sakshi copy).txt"), "utf8");
  const words = t.split(/\s+/).length;
  if (words > 2600) bad(p.name + ": client copy too long (" + words + " words; cap 2600, about 10 phone pages)");
  if (words < 700) bad(p.name + ": client copy too thin (" + words + " words)");
  for (const re of BANNED) { const m = t.match(re); if (m) bad(p.name + ": banned wording '" + m[0] + "'"); }
  for (const re of MUST) if (!re.test(t)) bad(p.name + ": missing " + re);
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
  if (!/not a date when things improve/.test(letter)) bad(p.name + ": page 1 lacks the 'not a date' line");
  // remedy kinds in Sakshi's copy must also reach the client copy
  for (const [k, reA, reB] of [["Vastu", /Vastu/, /Vastu for /], ["tree remedy", /Tree remedy/, /Tree remedy/], ["Lal Kitab rin", /Lal Kitab family debt \(rin\)/, /Family debt \(Lal Kitab rin\)/], ["good days to begin", /Good days to begin/, /Good days to begin/], ["Lal Kitab remedy", /Lal Kitab/, /Lal Kitab/]])
    if (reA.test(sk) && !reB.test(t)) bad(p.name + ": " + k + " is in Sakshi's copy but missing from the client copy");
  if (!/What the client copy says/.test(sk) || !/Left out of the client copy/.test(sk)) bad(p.name + ": Sakshi copy lacks the client summary or the filter log");
  console.log(p.name + ": " + words + " words, " + cards.length + " answer cards");
}
console.log(fail ? "CLIENT GATE: FAIL (" + fail + ")" : "CLIENT GATE: PASS"); process.exit(fail ? 1 : 0);
