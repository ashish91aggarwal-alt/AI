#!/usr/bin/env node
// Kundli report CLI. Same engine as the web page, so the report is identical.
// node make_report.js --name "Meera" --date 1995-02-14 --time 10:20 --place Jaipur --scope complete --out report.pdf
const fs = require("fs"), path = require("path");
// every run builds the engine fresh from src/ and the remedy rulebook in this repo: nothing is reused or copied
const ROOT = path.join(__dirname, ".."), ENGINE_DIR = path.join(ROOT, "..", "astro-engine");
if (!fs.existsSync(path.join(ROOT, "src", "report.js")) || !fs.existsSync(path.join(ENGINE_DIR, "rules", "remedy_rulebook.py"))) {
  console.error("This CLI must run inside the AI repo (tarot-talk/kundli-report next to tarot-talk/astro-engine). No report from copies."); process.exit(3); }
try { require("child_process").execFileSync("node", [path.join(ROOT, "build.js")], { stdio: ["ignore", "ignore", "pipe"] }); }
catch (e) { console.error("Engine build failed, so no report: " + (e.stderr || e.message)); process.exit(3); }
const K = require("./kundli_engine.js");
const a = {}; const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith("--")) { const k = argv[i].slice(2); a[k] = argv[i + 1] && !argv[i + 1].startsWith("--") ? argv[++i] : true; }
if (a.help || (!a.name && !a.date)) {
  console.log("Usage: node make_report.js [--name N] [--date YYYY-MM-DD] [--time HH:MM] [--place City | --lat N --lon N --tz Area/City|hours] [--live-place City | --live-lat --live-lon --live-tz] [--intake form.json] [--daily-name N --phone N --vehicle N]\n" +
    "  [--scope complete|month|year|transition|overall|life|periods|general]\n  [--relation single|committed|married] [--work student|job|business|homemaker|notworking] [--kids yes|no|planning] [--debt yes|no] [--focus love|work|money|health|family|growth] [--year YYYY] [--month 1-12] [--today YYYY-MM-DD] [--past (include periods already over)]\n  [--problems \"money, health, marriage\"] [--gender male|female] [--notes \"client's own words\"]\n  [--minutes 20] [--budget free|small|any] [--preference both|secular|devotional] [--faith hindu|other] [--flags pregnant,medical,minor,breastfeeding,eating]\n  [--copy both|client|sakshi] [--page phone|a4] [--format pdf|html|text|json] [--out file]\nScopes: " + Object.keys(K.SCOPES).join(", ")); process.exit(a.help ? 0 : 1);
}
let place = null;
if (a.lat && a.lon) place = { name: a.place && a.place !== true ? a.place : "", lat: +a.lat, lon: +a.lon, tz: a.tz ? (isNaN(+a.tz) ? a.tz : +a.tz) : "Asia/Kolkata" };
else if (a.place && a.place !== true) {
  const cities = JSON.parse(fs.readFileSync(path.join(__dirname, "cities.json"), "utf8")), hits = K.findCity(cities, a.place);
  if (!hits.length) { console.error('Place "' + a.place + '" not found in the city list. Pass --lat --lon --tz instead.'); process.exit(2); }
  place = { name: hits[0].name + ", " + hits[0].country, lat: hits[0].lat, lon: hits[0].lon, tz: hits[0].tz };
  if (hits.length > 1 && hits[1].name.toLowerCase() === hits[0].name.toLowerCase()) console.error("Note: more than one place is called " + hits[0].name + ". Used the largest (" + hits[0].country + ").");
}
  // where the person lives now: good-day times are local to it (--live-place City, or --live-lat --live-lon --live-tz); default the birth place
  let live = place;
  if (a["live-lat"] && a["live-lon"]) live = { name: a["live-place"] && a["live-place"] !== true ? a["live-place"] : "where you live", lat: +a["live-lat"], lon: +a["live-lon"], tz: a["live-tz"] ? (isNaN(+a["live-tz"]) ? a["live-tz"] : +a["live-tz"]) : "Asia/Kolkata" };
  else if (a["live-place"] && a["live-place"] !== true) {
    const cities = JSON.parse(fs.readFileSync(path.join(__dirname, "cities.json"), "utf8")), hits = K.findCity(cities, a["live-place"]);
    if (!hits.length) { console.error('Place "' + a["live-place"] + '" not found in the city list. Pass --live-lat --live-lon --live-tz instead.'); process.exit(2); }
    live = { name: hits[0].name + ", " + hits[0].country, lat: hits[0].lat, lon: hits[0].lon, tz: hits[0].tz };
  }
  const ltz = !live ? null : typeof live.tz === "number" ? live.tz : K._t.tzOffsetMin(live.tz, Date.now()) / 60;
const liveArg = live ? [live.lat, live.lon, ltz, String(live.name || "").replace(/,.*$/, "")].join(",") : null;
const profile = { relation: a.relation, work: a.work, kids: a.kids, debt: a.debt, focus: a.focus, preference: a.preference };
// --problems "money, health": per-problem readings from the Python life-area model (needs date, time and place)
let problems = null;
if (a.problems && a.problems !== true) {
  const eng = [path.join(ENGINE_DIR, "engine", "problem_reading.py")].find(p => fs.existsSync(p));
  if (!eng) console.error("Note: the astro-engine folder was not found, so the 'Your questions' part is left out.");
  else if (!(a.date && a.time && place)) console.error("Note: 'Your questions' needs date, time and place of birth.");
  else {
    const tz = typeof place.tz === "number" ? place.tz : K._t.tzOffsetMin(place.tz, Date.parse(a.date + "T" + a.time + ":00Z")) / 60;
    const args = [eng, "--date", a.date, "--time", a.time, "--lat", String(place.lat), "--lon", String(place.lon), "--tz", String(tz), "--problems", a.problems, "--json"];
    if (a.gender && a.gender !== true) args.push("--gender", a.gender);
    args.push("--live", liveArg);
    for (const k of ["notes", "minutes", "budget", "preference", "faith", "flags", "relation", "debt", "tried", "overdo", "money-control", "consent-outcomes"]) if (a[k] && a[k] !== true) args.push("--" + k, String(a[k]));
    if (a.today && a.today !== true) args.push("--today", a.today);
    try { problems = JSON.parse(require("child_process").execFileSync("python3", args, { encoding: "utf8" })); }
    catch (e) { console.error("Note: the life-area model failed (" + String(e.message).split("\n")[0] + "); 'Your questions' left out."); }
  }
}
// life-areas chapter: verdicts from the same deep model as the questions (one engine, one priority order)
let lifeTones = problems && problems.life_tones ? problems.life_tones : null;
if (!lifeTones && a.date && a.time && place && a.date !== true && a.time !== true) {
  const tz = typeof place.tz === "number" ? place.tz : K._t.tzOffsetMin(place.tz, Date.parse(a.date + "T" + a.time + ":00Z")) / 60;
  const args = [path.join(ENGINE_DIR, "engine", "problem_reading.py"), "--date", a.date, "--time", a.time, "--lat", String(place.lat), "--lon", String(place.lon), "--tz", String(tz), "--life-tones"];
  if (a.gender && a.gender !== true) args.push("--gender", a.gender);
  if (a.relation && a.relation !== true) args.push("--relation", a.relation);
  if (a.today && a.today !== true) args.push("--today", a.today);
  try { lifeTones = JSON.parse(require("child_process").execFileSync("python3", args, { encoding: "utf8" })); }
  catch (e) { console.error("Note: the deep model could not read the life areas (" + String(e.message).split("\n")[0] + "); the simple house reading is used."); }
}
// chart chapters (strength, yogas, house lords, year chart, transits, birth-time check, remedy start) from the same deep model
let pack = null;
if (a.date && a.time && place && a.date !== true && a.time !== true) {
  const tz = typeof place.tz === "number" ? place.tz : K._t.tzOffsetMin(place.tz, Date.parse(a.date + "T" + a.time + ":00Z")) / 60;
  const args = [path.join(ENGINE_DIR, "engine", "report_pack.py"), "--date", a.date, "--time", a.time, "--lat", String(place.lat), "--lon", String(place.lon), "--tz", String(tz)];
  if (liveArg) args.push("--live", liveArg);
  if (a.relation && a.relation !== true) args.push("--relation", a.relation);
  if (a.gender && a.gender !== true) args.push("--gender", a.gender);
  if (a.debt === "yes") args.push("--debt");
  if (a.today && a.today !== true) args.push("--today", a.today);
  if (a.story && a.story !== true) args.push("--story", a.story);    // private file of the client's life events, outside the repo
  // the v5 layer (summary windows, KP check, muhurta, book remedies...) is printed only by the complete report without questions
  if ((a.scope && a.scope !== "complete") || (a.problems && a.problems !== true)) args.push("--no-deep");
  if (a.out && a.out !== true) args.push("--sheet-for", path.resolve(a.out));
  try { pack = JSON.parse(require("child_process").execFileSync("python3", args, { encoding: "utf8", maxBuffer: 64 << 20 })); }
  catch (e) { console.error("The deep chart pack failed (" + String(e.message).split("\n")[0] + "), so the 22 checks did not run. No report."); process.exit(6); }
  // owner, 1 Jan 2027: all 22 checks (astro-engine/engine/full_check.py) are considered in every report; the table goes to a private sheet, never into the report
  const fc = pack.full_check;
  if (!fc || !fc.complete) { console.error("Not all 22 checks ran: " + JSON.stringify(fc ? fc.failed : "no full check") + ". No report."); process.exit(6); }
  if (fc.sheet) console.error("Private check sheet: " + fc.sheet);
  delete pack.full_check;
}
// --intake: the client's form answers (from intake/intake_to_args.py; kept in /tmp, never in the repo)
const intake = a.intake && a.intake !== true && fs.existsSync(a.intake) ? JSON.parse(fs.readFileSync(a.intake, "utf8")) : null;
const str = v => v && v !== true ? String(v) : null;
const INPUT = { numbers: { daily_name: str(a["daily-name"]), phone: str(a.phone), vehicle: str(a.vehicle) }, intake, problems, problemsText: a.problems && a.problems !== true ? a.problems : null, lifeTones, pack, profile, name: a.name === true ? "" : a.name, date: a.date === true ? null : a.date, time: a.time === true ? null : a.time, place, scope: a.scope, lang: a.lang === "hi" ? "hi" : "en", year: a.year, month: a.month, past: !!a.past, today: a.today === true ? null : a.today };
if ((a.scope === "remedy" || a.scope === "phal") && !problems) { console.error("The remedy plan needs --problems and date, time and place of birth (it is built on the person's questions). No report."); process.exit(2); }
// two copies when the person asked questions: a short client copy and Sakshi's full consultation copy (--copy client|sakshi|both)
const copy = a.copy || "both", two = problems && (!a.scope || a.scope === "complete" || a.scope === "remedy" || a.scope === "phal") && K.buildClientReport;
const C2 = two ? K.buildClientReport(INPUT) : null;
const R = C2 ? (copy === "sakshi" ? C2.sakshi : C2.client) : K.buildReport(INPUT);
const SAK = C2 && copy === "both" && C2.sakshi !== C2.client ? C2.sakshi : null;
const fmt = a.format || (a.out && /\.pdf$/.test(a.out) ? "pdf" : a.out && /\.html?$/.test(a.out) ? "html" : "text");
if (fmt === "pdf") {
  const outPdf = a.out && a.out !== true ? a.out : "Kundli report.pdf", tmp = outPdf.replace(/\.pdf$/i, "") + ".html";
  fs.writeFileSync(tmp, K.renderDocument(R, { phone: a.page ? a.page === "phone" : R.meta.copy === "client" }));   // client copy: phone page; --page a4|phone overrides
  try { require("child_process").execFileSync("python3", [path.join(__dirname, "to_pdf.py"), tmp, outPdf], { stdio: ["ignore", "ignore", "pipe"] }); fs.unlinkSync(tmp); console.error("Wrote " + outPdf + " (depth " + R.meta.depth + " of 4, scope " + R.meta.scope + (C2 ? ", " + R.meta.copy + " copy" : "") + ")");
    if (SAK) { const sp = outPdf.replace(/\.pdf$/i, "") + " (Sakshi guide).pdf", st = sp.replace(/\.pdf$/i, ".html"); fs.writeFileSync(st, K.renderDocument(SAK));
      require("child_process").execFileSync("python3", [path.join(__dirname, "to_pdf.py"), st, sp], { stdio: ["ignore", "ignore", "pipe"] }); fs.unlinkSync(st); console.error("Wrote " + sp + " (Sakshi's private consultation guide)"); } }
  catch (e) { console.error("Could not make the PDF (Playwright is needed). The HTML report is at " + tmp + ". Open it in a browser and print to PDF."); process.exit(3); }
  process.exit(0);
}
const out = fmt === "json" ? JSON.stringify(R, null, 1) : fmt === "html" ? K.renderDocument(R) : K.renderText(R);
if (SAK && a.out && a.out !== true) { const so = a.out.replace(/(\.\w+)?$/, " (Sakshi guide)$1"); fs.writeFileSync(so, fmt === "json" ? JSON.stringify(SAK, null, 1) : fmt === "html" ? K.renderDocument(SAK) : K.renderText(SAK)); console.error("Wrote " + so); }
if (a.out && a.out !== true) { fs.writeFileSync(a.out, out); console.error("Wrote " + a.out + " (depth " + R.meta.depth + " of 4, scope " + R.meta.scope + ")"); } else process.stdout.write(out + "\n");
