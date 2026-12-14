// ================= report.js : builds the report (same sections, same order, every time) =================
const ord = n => n + (n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th");
const sg = i => SIGNS[i] + " (" + SIGNS_HI[i] + ")";
const pn = p => p + " (" + PL_HI[p] + ")";
const strengthWord = s => (s >= 1.5 ? "strong" : s <= -1 ? "in need of support" : "of average strength");
const TONE_WORD = { good: "Supportive", mixed: "Mixed", care: "Go steady" };
const CTA = { name: "Tarot Talk By Sakshi", phone: "70429 07118", url: "https://wa.me/917042907118", line: "Want Sakshi to read this report with you? Personal guidance starts at ₹99 on WhatsApp." };

function normalizeInput(inp) {
  const o = Object.assign({}, inp);
  o.name = (o.name || "").trim();
  if (typeof o.date === "string" && /^\d{4}-\d{1,2}-\d{1,2}$/.test(o.date)) o.date = o.date.split("-").map(Number); else if (!Array.isArray(o.date)) o.date = null;
  if (typeof o.time === "string" && /^\d{1,2}:\d{2}/.test(o.time)) o.time = o.time.split(":").slice(0, 2).map(Number); else if (!Array.isArray(o.time)) o.time = null;
  if (o.place && !(isFinite(o.place.lat) && isFinite(o.place.lon))) o.place = null;
  o.scope = SCOPES[o.scope] ? o.scope : "complete";
  const now = o.today ? (typeof o.today === "number" ? o.today : Date.parse(o.today + "T06:30:00Z")) : Date.now();
  o.now = now; const d = new Date(now + IST);
  o.nowY = d.getUTCFullYear(); o.nowM = d.getUTCMonth() + 1;
  o.year = +o.year || o.nowY; o.month = +o.month || o.nowM;
  // the past is shown only when asked: a past year chosen, the year-change scope, or past: true
  o.past = !!o.past || o.scope === "transition" || o.scope === "year" || o.year < o.nowY;   // a year asked for by name is shown whole
  const pr = o.profile || {}, pick = (v, list) => (list.includes(v) ? v : null);
  o.profile = { relation: pick(pr.relation, ["single", "committed", "married"]), work: pick(pr.work, ["student", "job", "business", "homemaker", "notworking"]), kids: pick(pr.kids, ["yes", "no", "planning"]),
    debt: pr.debt === true || pr.debt === "yes" ? true : pr.debt === false || pr.debt === "no" ? false : null, focus: pick(pr.focus, ["love", "work", "money", "health", "family", "growth"]), preference: pick(pr.preference, ["both", "secular", "devotional"]) };
  return o;
}
function findCity(cities, q) {
  q = (q || "").toLowerCase().trim(); if (!q || !cities) return [];
  const out = [], starts = [], has = [];
  for (const r of cities.c) { const n = r[0].toLowerCase(); if (n === q) out.push(r); else if (n.startsWith(q)) starts.push(r); else if (n.includes(q)) has.push(r); }
  return out.concat(starts, has).slice(0, 8).map(r => ({ name: r[0], country: r[1], lat: r[2], lon: r[3], tz: cities.tz[r[4]] }));
}

function findYogas(c) {
  const y = [], P = c.planets;
  if (P.Sun.sign === P.Mercury.sign && !P.Mercury.edge && !P.Sun.edge) y.push({ h: "Budhaditya yoga", tag: "A", x: "Sun and Mercury share a sign. Tradition links this with intelligence and skill with words." + (P.Mercury.combust ? " Mercury is very close to the Sun here, which tradition says softens the result." : "") });
  if (c.moonCertain) {
    if ([1, 4, 7, 10].includes(houseFrom(P.Jupiter.sign, P.Moon.sign))) y.push({ h: "Gajakesari yoga", tag: "A", x: "Jupiter is in an angle from the Moon. Tradition links this with good sense, respect and helpful people." });
    if (P.Moon.sign === P.Mars.sign) y.push({ h: "Chandra-Mangal yoga", tag: "A", x: "Moon and Mars share a sign. Tradition links this with enterprise and the drive to earn." });
  }
  if (c.depth === 4) {
    const names = { Mars: "Ruchaka", Mercury: "Bhadra", Jupiter: "Hamsa", Venus: "Malavya", Saturn: "Shasha" };
    for (const p in names) { const pl = P[p]; if ([1, 4, 7, 10].includes(pl.house) && (pl.dignity === "exalted" || pl.dignity === "own sign")) y.push({ h: names[p] + " yoga (Pancha Mahapurusha)", tag: "A", x: p + " is in its own or exalted sign in an angle house. Tradition counts this among the five great-person yogas. It brings out the best qualities of " + p + "." }); }
    const yk = YOGAKARAKA[c.asc.sign];
    if (yk) y.push({ h: "Yogakaraka planet: " + yk, tag: "A", x: "For " + SIGNS[c.asc.sign] + " lagna, " + yk + " rules both an angle house and a trine house. Tradition treats it as your most helpful planet, so its periods deserve attention." });
    const mh = P.Mars.house;
    if ([1, 4, 7, 8, 12].includes(mh)) y.push({ h: "Manglik (Kuja dosha)", tag: "B", x: "Mars is in the " + ord(mh) + " house from the lagna, which tradition calls Manglik. It is very common, and several classical rules soften or cancel it" + (P.Mars.dignity === "exalted" || P.Mars.dignity === "own sign" ? " (Mars in its own or exalted sign, as here, is one of them)" : "") + ". It is a point to match in marriage, not something to fear." });
  }
  if (c.depth >= 3) {
    const side = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"].map(p => norm(P[p].lon - P.Rahu.lon) < 180);
    if (side.every(x => x) || side.every(x => !x)) y.push({ h: "Kaal Sarp pattern", tag: "C", x: "All seven planets sit on one side of the Rahu-Ketu line. This is a modern idea that the classical texts do not list. It needs no fear and no costly puja." });
  }
  return y;
}

function buildReport(input) {
  const inp = normalizeInput(input), depth = depthOf(inp), c = computeChart(inp), now = inp.now;
  const S = [], want = k => inp.scope === "complete" || inp.scope === k;
  const sec = (id, scope, title, hi, tier, basis, blocks) => S.push({ id, scope, title, hi, tier, basis, blocks: blocks.filter(Boolean) });
  const lock = (need, what) => ({ t: "note", kind: "lock", x: "Add your " + need + " to unlock: " + what + "." });
  const R = { version: VERSION, meta: { name: inp.name || "", depth, depthLabel: depth ? DEPTH_INFO[depth].label : "", scope: inp.scope, scopeLabel: inp.scope === "transition" ? inp.year + " to " + (inp.year + 1) : inp.scope === "year" ? "Year " + inp.year : inp.scope === "month" ? MONTHS_FULL[inp.month - 1] + " " + inp.year : SCOPES[inp.scope], year: inp.year, month: inp.month,
    born: inp.date ? inp.date[2] + " " + MONTHS[inp.date[1] - 1] + " " + inp.date[0] + (inp.time ? ", " + String(inp.time[0]).padStart(2, "0") + ":" + String(inp.time[1]).padStart(2, "0") : "") + (inp.place && inp.place.name ? ", " + inp.place.name : "") : "",
    generated: fmtDate(now), cta: CTA }, sections: S, warnings: (c.warnings || []) };
  if (!depth) { R.error = "Enter at least a name or a date of birth."; return R; }
  const P = c.planets, basisTxt = ["", "name", "date of birth", "date and time of birth", "date, time and place of birth"][depth];
  // one remedy picker for the whole report: each remedy is printed once, chosen by the planet's own faults
  const Qf = input.problems && input.problems.faults ? input.problems.faults : [];
  // the Python engine's fault list (with neecha bhanga, functional nature, viparita) is used for every planet when given
  const given = {}; const cf = input.problems && input.problems.chart_faults;
  if (cf) for (const p in cf) given[p] = cf[p]; else for (const f of Qf) given[f.planet] = f.types.map((t, i) => [t, f.facts[i]]);
  const K = c.ref === "lagna" && input.pack ? input.pack : null;   // the deep model's chart pack (skill); null on the web page
  if (K) { c.support = K.strength.helper; c.care = K.strength.pressure; }
  TR = K ? K.transit_rules : null;                                  // vedha and bindus only with the deep model
  const kStr = p => K && K.strength.planets[p];
  const sw = p => kStr(p) ? kStr(p).word : strengthWord(c.strength[p].score);   // one strength word everywhere
  const RP = makePicker(c, given);
  for (const f of Qf) { for (const r of f.remedies || []) RP.once(r.text); RP.once(f.worship); }
  const carded = new Set(Qf.map(f => f.planet));
  const firstStep = (() => { const sw = input.problems && input.problems.start_with; const t = sw && ((sw.once || [])[0] || (sw.daily || [])[0]);
    if (t) return t; const r = RP.next(c.care)[0]; return r ? r.t.charAt(0).toUpperCase() + r.t.slice(1) + "." : FREE_REMEDY[c.care]; })();
  const seenCare = new Set();
  const mul = inp.date ? reduce9(inp.date[2]) : null, bhag = inp.date ? reduce9(String(inp.date[0]) + inp.date[1] + inp.date[2]) : null;
  const nmC = inp.name ? nameNumber(inp.name, "chaldean") : null, nmP = inp.name ? nameNumber(inp.name, "pythagorean") : null;
  const moonS = depth >= 2 && c.moonCertain ? P.Moon.sign : null;
  const age = ms => Math.floor((ms - c.birthMs) / YEAR_MS);
  const prof = inp.profile, told = [prof.relation && PROFILE_WORD[prof.relation], prof.work && PROFILE_WORD[prof.work], prof.kids === "yes" ? "Has children" : prof.kids === "planning" ? "Planning a child" : null, prof.debt ? "Has loans" : null].filter(Boolean);

  const missing = depth === 4 ? null : depth === 3 ? "Add the place of birth for lagna, houses, yogas and life areas from the lagna." : depth === 2 ? "Add the time of birth for exact Moon sign, nakshatra and dasha periods. Add the place too for the full kundli." : "Add the date of birth for signs, numbers and monthly themes.";
  if (depth === 2 && !c.moonCertain) R.warnings.push("The Moon changed sign on your birth date. Your Moon sign is either " + SIGNS[c.moonAlt[0]] + " or " + SIGNS[c.moonAlt[1]] + ". Parts that need the Moon sign are held back until you add the birth time.");

  // ---------- 1. GENERAL ----------
  if (want("general")) {
    const rows = [];
    if (inp.name) rows.push(["Name", inp.name]);
    if (depth >= 2) {
      rows.push(["Born", R.meta.born]);
      if (depth === 4) rows.push(["Lagna (rising sign)", sg(c.asc.sign) + ", " + c.asc.deg.toFixed(1) + "°"]);
      rows.push(["Moon sign (rashi)", moonS !== null ? sg(moonS) : SIGNS[c.moonAlt[0]] + " or " + SIGNS[c.moonAlt[1]] + " (needs birth time)"]);
      rows.push(["Birth star (nakshatra)", c.nakCertain ? NAK[P.Moon.nak][0] + " (" + NAK[P.Moon.nak][1] + ")" + (depth >= 3 ? ", pada " + P.Moon.pada : "") : NAK[c.nakAlt[0]][0] + " or " + NAK[c.nakAlt[1]][0] + " (needs birth time)"]);
      rows.push(["Sun sign (Vedic)", sg(P.Sun.sign)]);
      rows.push(["Mulank (birth number)", mul + ", ruled by " + MULANK_PLANET[mul]]);
      rows.push(["Bhagyank (destiny number)", bhag + ", ruled by " + MULANK_PLANET[bhag]]);
    }
    if (told.length) rows.push(["You told us", told.join(" · ")]);
    if (nmC) rows.push(["Name number", nmC.number + " (Chaldean)" + (nmP && nmP.number !== nmC.number ? ", " + nmP.number + " (Pythagorean)" : "")]);
    if (K) rows.push(["Birth-time check", K.birth_time.lagna_stable ? "Lagna stays the same within ±" + K.birth_time.minutes + " minutes" + (K.birth_time.unstable_vargas.length ? "; these finer charts change and are not used: " + K.birth_time.unstable_vargas.join(", ") : "") : "Lagna changes within ±" + K.birth_time.minutes + " minutes: please confirm the birth time"]);
    sec("identity", "general", "Birth details", "जन्म परिचय", "calc", basisTxt, [{ t: "kv", rows },
      depth >= 2 ? { t: "note", kind: "info", x: "Vedic astrology uses the sidereal zodiac, so your Vedic Sun sign is often one sign behind the Western one." } : null]);

    if (depth >= 3) {
      const el = norm(P.Moon.lon - P.Sun.lon), ti = Math.floor(el / 12), paksha = ti < 15 ? "Shukla (waxing)" : "Krishna (waning)";
      const tn = ti === 14 ? "Purnima" : ti === 29 ? "Amavasya" : TITHI[ti % 15];
      const yg = YOGA27[Math.floor(norm(P.Sun.lon + P.Moon.lon) / (360 / 27))];
      const kI = Math.floor(el / 6), BP_K = BIRTH_PANCHANG.karana[kI === 0 ? 10 : kI >= 57 ? kI - 50 : (kI - 1) % 7];   // Kimstughna, Shakuni/Chatushpada/Naga, then the 7 movable
      const local = new Date(c.birthMs + tzOffsetMin(c.tz, c.birthMs) * 60000); let wd = local.getUTCDay(), wnote = "";
      if (depth === 4) { try { const mid = localToUTC(inp.date[0], inp.date[1], inp.date[2], 0, 0, c.tz), sr = A.SearchRiseSet(A.Body.Sun, new A.Observer(inp.place.lat, inp.place.lon, 0), +1, new Date(mid), 1); if (sr && c.birthMs < sr.date.getTime()) { wd = (wd + 6) % 7; wnote = " (born before sunrise, so the Vedic day is the previous one)"; } } catch (e) { } }
      const nk = NAK[P.Moon.nak];
      sec("panchang", "general", "Birth panchang", "जन्म पंचांग", "calc", basisTxt, [{ t: "kv", rows: [
        ["Vaar (day)", WEEKDAY[wd] + ", day of " + VAAR_LORD[wd] + wnote], ["Tithi", tn + ", " + paksha + " paksha"], ["Nakshatra", nk[0] + " pada " + P.Moon.pada + ", star lord " + nakOf(P.Moon.lon).lord],
        ["Nakshatra deity", nk[2]], ["Yoga", yg], ["Karana", BP_K.name]] },
        { t: "p", x: "Your birth star " + nk[0] + " carries the theme of " + nk[3] + "." }]);
      // what the granth says about a person born in each limb (Mansagari, owner 14 Dec 2026); 'sensitive' items never printed
      const BPD = BIRTH_PANCHANG, tIdx = ti === 14 ? 14 : ti === 29 ? 15 : ti % 15, grp = BPD.tithi_group[(ti % 15) % 5];
      const bpRows = [["Tithi: " + BPD.tithi[tIdx].name, BPD.tithi[tIdx]], ["Tithi group: " + grp.name, grp], ["Weekday: " + WEEKDAY[wd], BPD.vara[wd]],
        ["Nakshatra: " + nk[0], BPD.nakshatra[P.Moon.nak]], ["Yoga: " + yg, BPD.yoga[Math.floor(norm(P.Sun.lon + P.Moon.lon) / (360 / 27))]], ["Karana: " + BP_K.name, BP_K]];
      const cap = a => a.length ? a.join(", ").replace(/^./, m => m.toUpperCase()) + "." : "-";
      sec("janmaphal", "general", "Born in: what the granth says", "जन्म फल", "B", "Mansagari", [
        { t: "table", head: ["You were born in", "Gifts the text names", "Watch-points the text names"], rows: bpRows.map(([l, e]) => [l, cap(e.gifts), cap(e.watch)]) },
        { t: "note", kind: "info", x: "Source: Mansagari, with Vanshidhar's Hindi commentary (birth results of tithi, weekday, nakshatra, yoga and karana), in plain words. Everyone born in the same hours shares these lines, so they describe tendencies; your lagna, Moon and planets make them personal. A watch-point is a habit to keep an eye on, not a verdict." }]);
    } else if (depth === 2) sec("panchang", "general", "Birth panchang", "जन्म पंचांग", "calc", basisTxt, [lock("time of birth", "tithi, yoga, exact nakshatra pada and the Vedic weekday")]);

    const nb = [];
    if (mul) nb.push({ h: "Mulank " + mul + " · " + pn(MULANK_PLANET[mul]), tag: "C", x: "From the day you were born. People of this number are described as " + MULANK_TXT[mul] + "." });
    if (bhag) nb.push({ h: "Bhagyank " + bhag + " · " + pn(MULANK_PLANET[bhag]), tag: "C", x: "From your full date of birth. It shows the direction life pushes you in: " + MULANK_TXT[bhag] + "." });
    if (nmC) nb.push({ h: "Name number " + nmC.number + " · " + pn(nmC.planet), tag: "C", x: "Chaldean total " + nmC.total + "." + (nmP && nmP.number !== nmC.number ? " The Pythagorean system gives " + nmP.number + " for the same name. The two systems often disagree, so treat name numbers lightly." : "") });
    if (mul && bhag) { const a = MULANK_PLANET[mul], b = MULANK_PLANET[bhag]; const fr = a === b || (FRIENDS[a] || []).includes(b) || (FRIENDS[b] || []).includes(a), en = (ENEMIES[a] || []).includes(b) || (ENEMIES[b] || []).includes(a);
      nb.push({ h: "How your two numbers sit together", tag: "C", x: a === b ? "Both numbers belong to " + a + ", so its nature shows strongly." : fr && !en ? a + " and " + b + " are friendly planets, so your nature and your direction support each other." : en ? a + " and " + b + " are not natural friends. Your nature and your direction pull differently, which builds range once you balance them." : a + " and " + b + " are neutral to each other." }); }
    if (nb.length) sec("numbers", "general", "Your numbers", "अंक ज्योतिष", "C", depth >= 2 ? "date of birth, name" : "name", [{ t: "cards", items: nb }]);
    if (depth >= 2) {
      const fp = depth === 4 ? SIGN_LORD[c.asc.sign] : moonS !== null ? SIGN_LORD[moonS] : MULANK_PLANET[mul];
      sec("basics", "general", "Favourable basics", "शुभ संकेत", "C", depth === 4 ? "lagna lord " + fp : moonS !== null ? "Moon sign lord " + fp : "mulank planet " + fp, [{ t: "kv", rows: [
        ["Your ruling planet", pn(fp)], ["Day", PL_DAY[fp]], ["Colours", PL_COLOUR[fp]], ["Direction", DIRECTION[fp]]] }]);
    }
  }

  // ---------- 2. OVERALL ----------
  if (want("overall") && depth >= 2) {
    const sig = [];
    if (depth === 4) sig.push({ h: "Lagna in " + sg(c.asc.sign), tag: "A", x: LAGNA_TXT[c.asc.sign] + " Your lagna lord is " + SIGN_LORD[c.asc.sign] + ", placed in the " + ord(P[SIGN_LORD[c.asc.sign]].house) + " house." });
    if (moonS !== null) sig.push({ h: "Moon in " + sg(moonS), tag: "A", x: MOON_TXT[moonS] });
    sig.push({ h: "Sun in " + sg(P.Sun.sign), tag: "A", x: "Your core drive works through " + SUN_KEY[P.Sun.sign] + "." });
    if (c.nakCertain) sig.push({ h: "Birth star " + NAK[P.Moon.nak][0], tag: "A", x: "Ruled by " + NAK[P.Moon.nak][2] + ". Its theme is " + NAK[P.Moon.nak][3] + "." });
    sec("signature", "overall", "Your signature", "आपकी पहचान", "A", basisTxt, [{ t: "cards", items: sig }, depth < 4 ? lock(depth === 3 ? "place of birth" : "time and place of birth", "your lagna, the sign that sets all twelve houses") : null]);

    const head = depth >= 3 ? ["Planet", "Sign", "Degree", "Nakshatra"] : ["Planet", "Sign"]; if (c.ref) head.push(c.ref === "lagna" ? "House" : "From Moon"); head.push("Notes");
    const rows = PL.map(p => { const pl = P[p], notes = [];
      if (pl.dignity && pl.dignity !== "neutral sign") notes.push(pl.dignity); if (pl.retro && p !== "Rahu" && p !== "Ketu") notes.push("retrograde"); if (pl.combust) notes.push("combust"); if (pl.vargottama && depth >= 3) notes.push("vargottama"); if (pl.edge) notes.push("on a sign edge");
      const r = [pn(p), p === "Moon" && moonS === null ? SIGNS[c.moonAlt[0]] + " / " + SIGNS[c.moonAlt[1]] : SIGNS[pl.sign]];
      if (depth >= 3) r.push(pl.deg.toFixed(1) + "°", NAK[pl.nak][0] + " " + pl.pada); if (c.ref) r.push(String(pl.house)); r.push(notes.join(", ")); return r; });
    sec("chart", "overall", depth === 4 ? "Your kundli" : "Your planets", "जन्म कुंडली", "calc", basisTxt, [
      c.ref ? { t: "kundli", title: c.ref === "lagna" ? "Lagna chart (North Indian style)" : "Moon chart (Chandra kundli)", houses: c.houses.map(h => ({ sign: h.sign + 1, planets: h.planets.map(p => ABBR[p] + (P[p].retro && p !== "Rahu" && p !== "Ketu" ? "ᴿ" : "")) })) } : null,
      { t: "table", head, rows },
      c.ref === "moon" ? { t: "note", kind: "info", x: "Without the birth place the lagna is unknown, so houses here are counted from your Moon sign. Tradition accepts the Moon chart as a second view of life." } : null]);

    if (depth === 4) sec("placements", "overall", "Planets in your houses", "भाव फल", "A", basisTxt, [{ t: "cards", items: PL.map(p => ({ h: pn(p) + " in the " + ord(P[p].house) + " house", tag: "", x: PIH[p][P[p].house - 1].charAt(0).toUpperCase() + PIH[p][P[p].house - 1].slice(1) + "." })) }]);

    if (K && K.conjunctions.length) S[S.length - 1].blocks.push({ t: "p", x: "**Planets together:** " + K.conjunctions.map(x => x.pair.join(" and ") + ": " + x.gist + " (" + x.verse + ")").join("; ") + "." });
    if (K) sec("lords", "overall", "Where your house lords sit", "भावेश फल", "A", basisTxt, [
      { t: "p", x: "Each house is a part of life, and its **lord** carries that part of life to wherever the lord sits (BPHS 24). Read your career, money and marriage houses first." },
      { t: "list", items: K.house_lords.map(h => "**" + ord(h.house) + " house, " + h.area + "** (" + h.sign + ", lord " + h.lord + " in the " + ord(h.in) + (h.strength_rank <= 3 ? "; one of your three strongest houses" : h.strength_rank >= 10 ? "; one of your three weakest houses" : "") + "): " + h.text) }]);
    const sc = PL.filter(p => p !== "Rahu" && p !== "Ketu");
    if (K) {
      const ks = K.strength.planets, roleT = p => ks[p].role, rs = p => ks[p].why.join("; ");
      sec("strength", "overall", "Planet strength", "ग्रह बल", "B", basisTxt, [
        { t: "p", x: "Two things are measured for each planet: **how strong** it is (six-fold strength, shadbala) and **whether it works for you** (its role for your lagna). The bar shows both together: right is help, left is pressure." },
        { t: "bars", min: -2.5, max: 2.5, items: PL.map(p => ({ label: p, value: ks[p].E, note: ks[p].word + ", " + roleT(p) + (rs(p) ? "; " + rs(p) : "") })) },
        { t: "cards", items: [
          { h: "Your strongest helper: " + pn(K.strength.helper), tag: "", tone: "good", x: "Lean on " + PL_KEY[K.strength.helper] + ". It is " + ks[K.strength.helper].word + " and " + roleT(K.strength.helper) + "." },
          { h: "Your strongest pressure: " + pn(K.strength.pressure), tag: "", tone: "care", x: "Matters of " + PL_KEY[K.strength.pressure] + " can overdo or push you. It is " + ks[K.strength.pressure].word + " but " + roleT(K.strength.pressure) + ". Its steps are on its card in Your questions or in the remedies." },
          { h: "Your weakest planet: " + pn(K.strength.weakest), tag: "", tone: "mixed", x: "Matters of " + PL_KEY[K.strength.weakest] + " need more conscious effort." + (rs(K.strength.weakest) ? " Reasons: " + rs(K.strength.weakest) + "." : "") }] }]);
    } else sec("strength", "overall", "Planet strength", "ग्रह बल", "B", basisTxt, [
      { t: "bars", min: -3, max: 4, items: sc.map(p => ({ label: p, value: c.strength[p].score, note: c.strength[p].why.join("; ") || "no special factor" })) },
      { t: "cards", items: [
        { h: "Your strongest support: " + pn(c.support), tag: "", tone: "good", x: "Lean on " + PL_KEY[c.support] + ". Reasons: " + (c.strength[c.support].why.join("; ") || "no weakening factor") + "." },
        { h: "Needs care: " + pn(c.care), tag: "", tone: "care", x: "Matters of " + PL_KEY[c.care] + " ask for more conscious effort. Reasons: " + (c.strength[c.care].why.join("; ") || "no strengthening factor") + ". See the remedies section." }] },
      { t: "note", kind: "info", x: "Simple view (sign placement only). The consultation report measures six-fold strength and each planet's role for your lagna." },
      depth < 4 ? { t: "note", kind: "info", x: "With the birth place added, house positions are also counted." } : null]);

    if (K) {
      const lv = { strong: "strong", moderate: "moderate", mild: "mild", cancelled: "cancelled", pattern: "general pattern", popular: "popular belief" };
      const items = K.yogas.filter(y => y.level !== "cancelled").map(y => ({ h: y.name.replace(/ \([^)]*\)$/, "") + (y.members.length ? " (" + y.members.join(" + ") + ")" : y.hi && y.hi !== y.name ? " (" + y.hi + ")" : "") + " · " + lv[y.level], tag: "", tone: y.kind === "good" ? (y.level === "mild" ? "mixed" : "good") : y.kind === "hard" ? "care" : "mixed",
        x: cap1(y.meaning || "a classical pattern") + "." + (y.members.length ? " Formed by " + y.members.join(" and ") + "." : "") + (y.level === "cancelled" ? " It does not work in your chart." : y.level === "mild" ? " It is weak here, so expect a small effect." : y.level === "pattern" ? " A pattern of the whole chart, read as a general tendency." : "") }));
      sec("yogas", "overall", "Yogas and patterns", "योग", "A", basisTxt, [{ t: "cards", items },
        { t: "note", kind: "info", x: "Each yoga is weighed by the strength of its planets, so a weak yoga is marked mild. Popular rules (Mangal dosha, Kaal Sarp) are named as popular, not classical." }]);
    } else {
    const yg = findYogas(c);
    sec("yogas", "overall", "Yogas and patterns", "योग", "A", basisTxt, [yg.length ? { t: "cards", items: yg } : { t: "p", x: "None of the checked patterns is present in this chart. That is normal and is not a weakness." },
      { t: "note", kind: "info", x: "Simple view. Checked: Budhaditya, Gajakesari, Chandra-Mangal" + (depth === 4 ? ", the five Mahapurusha yogas, Yogakaraka, Manglik" : "") + (depth >= 3 ? ", Kaal Sarp" : "") + ". The consultation report checks the full classical list with strength." }]);
    }
    const ec = [0, 0, 0, 0]; for (const p of PL) if (!(p === "Moon" && moonS === null)) ec[P[p].sign % 4]++; if (depth === 4) ec[c.asc.sign % 4]++;
    const top = ec.indexOf(Math.max(...ec)), ELT = ["action and confidence", "practical, steady work", "ideas and communication", "feeling and intuition"];
    sec("elements", "overall", "Element balance", "तत्व संतुलन", "calc", basisTxt, [{ t: "bars", min: 0, max: Math.max(...ec), items: ELEMENT.map((e, i) => ({ label: e, value: ec[i], note: ec[i] + (ec[i] === 1 ? " point" : " points") })) },
      { t: "p", x: (ec.filter(v => v === ec[top]).length === 1 ? ELEMENT[top] + " is your strongest element, so you naturally work through " + ELT[top] + "." : joinAnd(ELEMENT.filter((e, i) => ec[i] === ec[top])) + " lead together, so you mix " + ELEMENT.map((e, i) => ec[i] === ec[top] ? ELT[i] : null).filter(Boolean).join(" with ") + ".") + (ec.includes(0) ? " " + ELEMENT[ec.indexOf(0)] + " is missing, so " + ELT[ec.indexOf(0)] + " may need conscious practice." : "") }]);
  }

  // ---------- 3. LIFE AREAS ----------
  if (want("life") && depth >= 2) {
    if (!c.ref) sec("life", "life", "Your life areas", "जीवन के क्षेत्र", "A", basisTxt, [lock("time of birth", "readings for career, money, marriage, home, children and more")]);
    else {
      const items = LIFE_AREAS.map(([label, house, kar, tip]) => {
        const H = c.houses[house - 1], lord = H.lord, lp = P[lord]; let score = c.strength[lord].score; const bits = [];
        bits.push("The " + ord(house) + " house" + (c.ref === "moon" ? " from the Moon" : "") + " is " + SIGNS[H.sign] + ", ruled by " + lord + ". " + lord + " sits in the " + ord(lp.house) + " house (" + HOUSE_KEY[lp.house - 1] + ")" + ({ exalted: ", exalted", debilitated: ", debilitated", "own sign": ", in its own sign", "friend's sign": ", in a friend's sign", "enemy's sign": ", in an enemy's sign" }[lp.dignity] || "") + ".");
        for (const p of H.planets) { const up = [3, 6, 10, 11].includes(house); score += MALEFIC.has(p) ? (up ? 0.5 : -0.5) : 0.5; bits.push(c.ref === "lagna" ? p + " sits here: " + PIH[p][house - 1] + "." : p + " sits here."); }
        const k = kar[0]; score += 0.5 * c.strength[k].score;
        if (!(c.ref === "lagna" && input.lifeTones && input.lifeTones[String(house)])) bits.push(k + ", the natural significator, is " + sw(k) + ".");
        let tone = score >= 1.5 ? "good" : score <= -1 ? "care" : "mixed";
        const deep = c.ref === "lagna" && input.lifeTones ? input.lifeTones[String(house)] : null;   // the deep model's verdict wins
        if (deep) tone = deep.mode === "scored" ? deep.tone : "care";
        const l6 = c.houses[5].lord, extra = house === 7 ? { single: "As you are single, tradition reads this house and Venus for the kind of partner who suits you: someone marked by " + SUN_KEY[H.sign] + ".", committed: "As you are in a relationship, read this for how the bond settles. Patience and clear talk about the future help.", married: "As you are married, read this for harmony with your spouse, not for timing." }[prof.relation]
          : house === 10 ? { student: "As a student, your studies are read from the 5th house (see Children and learning). This house shows the career you are building toward.", business: "For a business owner, the 7th house (clients and partners) and the 11th (gains) matter as much as this one. Read all three together.", job: "For a job, the 6th house (daily work and colleagues) supports this one.", homemaker: "As a homemaker, read this house for your standing and your own plans beyond daily duties.", notworking: "While you look for work, this house shows the kind of role to aim for." }[prof.work]
          : house === 2 && prof.debt ? "You mentioned loans. Tradition reads debt from the 6th house, ruled here by " + l6 + ", which is " + sw(l6) + ". Practical rule: list every loan, pay the costliest first, and never borrow for a remedy."
          : house === 5 ? { yes: "As a parent, read this house for your children's matters and your bond with them.", planning: "As you are planning a child, tradition reads this house and Jupiter. For anything medical, your doctor's advice comes first.", no: "Without children in the picture, read this house for learning, creativity and giving advice." }[prof.kids] : null;
        if (extra) bits.push(extra);
        if (deep && deep.mode !== "scored") bits.push("Health is read for care only, never judged from the chart. See a doctor for anything medical.");
        else if (deep) bits.push("All factors together (" + deep.title.toLowerCase() + "): helped by " + deep.helps + "; watch " + deep.presses + ". How sure: " + deep.confidence + ".");
        else bits.push(tone === "good" ? "One of the stronger areas of your chart." : tone === "care" ? "Asks for patience and steady effort; rewards discipline." : "Balanced: good results with planning and effort.");
        return { label, tone, line: bits.join(" "), tip: "What helps: " + tip, house };
      });
      if (prof.focus) items.sort((a, b) => (b.house === FOCUS_HOUSE[prof.focus]) - (a.house === FOCUS_HOUSE[prof.focus]));
      sec("life", "life", "Your life areas", "जीवन के क्षेत्र", "A", c.ref === "lagna" ? basisTxt : "Moon sign (birth place missing)", [{ t: "tones", items },
        c.ref === "moon" ? lock("place of birth", "the same reading from your lagna, which is the main classical view") : null,
        K ? { t: "cards", items: [
          { h: "Work direction (आजीविका)", tag: "", x: K.work.d9_shaky ? "The classical method for work direction uses the navamsa chart, which changes if your birth time is a few minutes off, so it is left out. Fields of study from your 4th and 5th lords: " + K.work.study + "." : "Classical method (Phaladeepika 5): your 10th lord's navamsa points to work in " + K.work.direction + " (through " + K.work.via + "). Separately, your 4th and 5th lords point to these fields of study: " + K.work.study + ". Use both as directions, not rules." },
          { h: "Children (5th house)", tag: "", x: "Your 5th house is " + K.children.fifth_sign + ", ruled by " + K.children.fifth_lord + ", which sits in your " + ord(K.children.lord_in) + " house. Jupiter, the significator of children, " + (K.children.jupiter === "weak" ? "needs conscious care in your chart" : "is " + K.children.jupiter) + "." + (K.children.putrakaraka ? " Jaimini's child indicator (putrakaraka) is " + K.children.putrakaraka + "." : "") + " " + K.children.care },
          { h: "Marriage and partnership (7th house)", tag: "", x: "Your 7th house is " + K.marriage.seventh_sign + ", ruled by " + K.marriage.seventh_lord + ". " + K.marriage.lord_text + " Venus, the significator of marriage, is " + K.marriage.venus.word + (K.marriage.jupiter ? "; Jupiter, the significator of the husband, is " + K.marriage.jupiter.word : "") + ". " + (K.marriage.planets_in_7th.length ? K.marriage.planets_in_7th.join(" and ") + (K.marriage.planets_in_7th.length > 1 ? " sit" : " sits") + " in the 7th. " : "") + (K.marriage.manglik ? K.marriage.manglik_note : "") }] } : null,
        { t: "note", kind: "info", x: "Life areas show what your birth chart promises over a lifetime. The year and month sections show timing, so an area can be supportive here and go-steady in a particular year. The wellbeing line is about routine only. It is not medical advice." }]);
    }
  }

  // ---------- 4. MAJOR PERIODS ----------
  let md = null, ad = null, ads = null;
  if (depth >= 3) { md = periodAt(c.dashas, now); if (md) { ads = subPeriods(md); ad = periodAt(ads, now); } }
  let sade = null, sadeNow = null, dhaiyaNow = null;
  if (moonS !== null) { sade = saturnWindows(moonS, c.birthMs, c.birthMs + 95 * YEAR_MS); sadeNow = sade.sade.find(x => now >= x.start && now <= x.end); dhaiyaNow = sade.dhaiya.find(x => now >= x.start && now <= x.end); }
  // whole-life dates for the report's Part 2 (calculations are shown from birth, as AstroSage does; the readings look forward)
  R.chart = c; R.nowMs = now; R.inp = inp;   // for the full reading (client.js fullReading)
  R.calcData = { sade: sade ? sade.sade.map(x => [fmtMonth(x.start) + " to " + fmtMonth(x.end), age(x.start) + " to " + age(x.end), x === sadeNow ? "now" : x.end < now ? "past" : ""]) : [],
    dashas: (c.dashas || []).filter(x => age(x.start) < 100).map(x => [x.lord, fmtMonth(Math.max(x.start, c.birthMs)), fmtMonth(x.end), age(Math.max(x.start, c.birthMs)) + " to " + age(x.end), now >= x.start && now < x.end ? "now" : x.end < now ? "past" : ""]) };
  const sadeLine = moonS === null ? null : sadeNow ? "You are in Sade Sati now (" + fmtMonth(sadeNow.start) + " to " + fmtMonth(sadeNow.end) + "). Tradition treats it as a time for discipline and steady work, not for fear." : dhaiyaNow ? "You are in a Saturn dhaiya now (" + fmtMonth(dhaiyaNow.start) + " to " + fmtMonth(dhaiyaNow.end) + "), a shorter two-and-a-half-year Saturn phase that asks for routine and patience." : "You are not in Sade Sati or dhaiya right now.";
  if (want("periods") && depth >= 2) {
    const nb = [];
    if (md) {
      let x = MD_TXT[md.lord]; RP.once(x);
      if (depth === 4) { const ruled = c.houses.filter(h => h.lord === md.lord).map(h => h.n); x += " In your chart " + md.lord + " sits in the " + ord(P[md.lord].house) + " house" + (ruled.length ? " and rules the " + ruled.map(ord).join(" and ") + (ruled.length > 1 ? " houses" : " house") : "") + ", so this period switches on: " + [P[md.lord].house].concat(ruled).filter((v, i, a) => a.indexOf(v) === i).map(h => HOUSE_KEY[h - 1]).join("; ") + "."; }
      const life = l => { const hs = [P[l].house].concat(c.houses.filter(h => h.lord === l).map(h => h.n)); return P[l] && P[l].house ? "Day to day: " + periodLife(hs) + "." : ""; };   // daylife.js, BPHS house meanings
      if (kStr(md.lord)) x += " " + md.lord + " is " + kStr(md.lord).word + " in your chart and " + kStr(md.lord).role + ".";
      else if (md.lord !== "Rahu" && md.lord !== "Ketu") x += " " + md.lord + " is " + sw(md.lord) + " in your chart.";
      if (depth === 4) x += " " + life(md.lord);
      nb.push({ t: "cards", items: [{ h: "You are in " + pn(md.lord) + " mahadasha, " + fmtMonth(md.start) + " to " + fmtMonth(md.end), x },
        ad ? { h: "Sub-period now: " + md.lord + " – " + ad.lord + ", until " + fmtDate(ad.end), x: "The sub-period adds the flavour of " + ad.lord + ": " + PL_KEY[ad.lord] + "." + (depth === 4 ? " " + life(ad.lord) : "") } : null].filter(Boolean) });
      const nxt = c.dashas[c.dashas.indexOf(md) + 1]; if (nxt) nb.push({ t: "p", x: "Next mahadasha: " + pn(nxt.lord) + " from " + fmtMonth(nxt.start) + ". " + MD_TXT[nxt.lord] });
    } else if (depth === 2) nb.push(lock("time of birth", "the period of life you are in now and your full dasha timeline"));
    if (sadeLine) nb.push({ t: "p", x: sadeLine });
    if (K && md && K.dasha_gists.lord === md.lord && K.dasha_gists.items.length) nb.push({ t: "p", x: (K.dasha_gists.positive ? "What classical texts say this period favours" : "Classical watch-points for this period") + " (Phaladeepika 20, as lord of your " + K.dasha_gists.items.map(x => ord(x.house)).join(" and ") + " house): " + K.dasha_gists.items.map(x => x.gist).join("; ") + "." + (K.dasha_gists.positive ? "" : " These are tendencies to handle with patience, not events that must happen.") });
    if (K && K.yogini) nb.push({ t: "p", x: "A second dasha system, **Yogini dasha**, runs " + K.yogini.lord + "'s period (named " + K.yogini.yogini + ") until " + fmtDate(Date.parse(K.yogini.end)) + ". " + (md && K.yogini.lord === md.lord ? "Both systems point to " + md.lord + ", so its themes are louder now." : "So " + K.yogini.lord + "'s themes (" + PL_KEY[K.yogini.lord] + ") run alongside " + (md ? md.lord + "'s" : "the main period") + " now.") });
    sec("nowperiod", "periods", "The period you are in", "वर्तमान दशा", "A", basisTxt, nb);
    if (depth >= 3) {
      const tl = c.dashas.filter(x => x.end > (inp.past ? c.birthMs : now) && age(x.start) < 100).map(x => ({ lord: x.lord, start: Math.max(x.start, c.birthMs), end: x.end, now: md === x, label: fmtMonth(Math.max(x.start, c.birthMs)) + " to " + fmtMonth(x.end), age: age(Math.max(x.start, c.birthMs)) + " to " + age(x.end) }));
      const bl = [{ t: "dasha", items: tl }];
      if (md) bl.push({ t: "table", head: ["Sub-periods of " + md.lord, "From", "To"], rows: ads.filter(a => inp.past || a.end > now).map(a => [(a === ad ? "Now: " : "") + md.lord + " – " + a.lord, fmtDate(a.start), fmtDate(a.end)]) });
      if (!inp.past) bl.push({ t: "p", x: "Periods that are already over are left out. Ask for the past if you want them." });
      bl.push({ t: "note", kind: "info", x: "Dasha is counted from the Moon's exact position at birth. A birth time that is 4 minutes off moves these dates by about two to three weeks." });
      sec("dasha", "periods", "Mahadasha timeline", "महादशा", "A", basisTxt, bl);
    }
    if (sade) sec("sadesati", "periods", "Sade Sati windows", "साढ़े साती", "B", "Moon sign", [
      { t: "table", head: ["Sade Sati", "Your age"], rows: sade.sade.filter(x => inp.past || x.end > now).map(x => [(x === sadeNow ? "Now: " : "") + fmtMonth(x.start) + " to " + fmtMonth(x.end), age(x.start) + " to " + age(x.end)]) },
      { t: "p", x: "Sade Sati is Saturn's seven-and-a-half-year walk over the signs around your Moon. Tradition treats it as a time of responsibility, slower pace and maturity. Many people build their careers in it." }]);
  }

  // ---------- transit helpers ----------
  const refs = moonS !== null, tsCache = {};
  const midTs = (Y, M) => tsCache[Y + "-" + M] || (tsCache[Y + "-" + M] = transitSigns(localToUTC(Y, M, 15, 12, 0, 5.5)));
  const AREAS = AREA_DEF.map(a => { const v = a.key ? prof[a.key] : null, lines = (a.lines[v] || a.lines._).slice();
    if (a.debt && prof.debt) for (let i = 0; i < 3; i++) lines[i] += a.debt[i];
    if (a.kids && prof.kids === "yes") for (let i = 0; i < 3; i++) lines[i] += a.kids[i];
    return { id: a.id, short: (a.shortBy && a.shortBy[v]) || a.short, label: a.label[v] || a.label._, planets: a.planets[v] || a.planets._, lines }; });
  if (prof.focus) AREAS.sort((a, b) => (b.id === prof.focus) - (a.id === prof.focus));
  const areaScore = (ts, a) => gochar(ts, moonS, a.planets).score, lineOf = (a, t) => a.lines[t === "good" ? 0 : t === "mixed" ? 1 : 2];
  const place = sign => { const h = depth === 4 ? houseFrom(sign, c.asc.sign) : houseFrom(sign, moonS); return { h, key: HOUSE_KEY[h - 1], txt: "your " + ord(h) + " house" + (depth === 4 ? "" : " from the Moon") + " (" + HOUSE_KEY[h - 1] + ")" }; };
  const slowRows = (startMs, endMs) => {
    const ev = skyEvents(startMs, endMs, ["Jupiter", "Saturn", "Rahu"], []), rows = [];
    for (const p of ["Jupiter", "Saturn", "Rahu", "Ketu"]) {
      let t = startMs; const cuts = ev.map(e => e.ms).filter((m, i, a) => a.indexOf(m) === i).sort((a, b) => a - b).concat([endMs]);   // any slow ingress can start or end a vedha
      for (const cut of cuts) { const sg_ = transitSigns((t + cut) / 2), s = sg_[p], g = gocharOne(p, sg_, moonS), h = g.h, good = g.good;
        rows.push({ p, sign: s, from: t, to: cut, h, good, vedha: g.vedha, relieved: g.relieved, bindus: g.bindus, hl: depth === 4 ? houseFrom(s, c.asc.sign) : null }); t = cut; }
    }
    return rows;
  };
  const yearSpan = Y => [localToUTC(Y, 1, 1, 0, 0, 5.5), localToUTC(Y + 1, 1, 1, 0, 0, 5.5)];
  const longest = (rows, p) => rows.filter(r => r.p === p).sort((a, b) => (b.to - b.from) - (a.to - a.from))[0];
  const baseTone = (Y, m0 = 1) => { let s = 0; for (let m = m0; m <= 12; m++) s += gochar(midTs(Y, m), moonS, SLOW).score; return toneOf(s / (13 - m0)); };
  // reports look forward: the current year starts from this month unless the past was asked for (owner, Dec 2026)
  const fromMonth = Y => (Y === inp.nowY && !inp.past ? inp.nowM : 1);

  // ---------- 5. YEAR ----------
  function buildYear(Y, id) {
    const m0 = fromMonth(Y), [yA, y1] = yearSpan(Y), y0 = m0 > 1 ? localToUTC(Y, m0, 1, 0, 0, 5.5) : yA, bl = [];
    const title = m0 > 1 ? "The rest of " + Y + " (" + MONTHS[m0 - 1] + " to Dec)" : (Y === inp.nowY ? "This year: " : Y === inp.nowY + 1 ? "Next year: " : "Year ") + Y;
    const py = reduce9(String(inp.date[2]) + inp.date[1] + Y); let strainedP = null;
    if (refs) {
      const rows = slowRows(y0, y1), yt = baseTone(Y, m0), jr = longest(rows, "Jupiter"), sr = longest(rows, "Saturn"), rr = longest(rows, "Rahu"), kr = longest(rows, "Ketu");
      bl.push({ t: "cards", items: [
        { h: "Overall energy of " + Y + ": " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt], tone: yt, x: "The slow planets (Jupiter, Saturn, Rahu, Ketu) set the background of a year. By the classical transit rules from your Moon sign, " + rows.filter(r => r.good).map(r => r.p).filter((v, i, a) => a.indexOf(v) === i).length + " of the four are in a helpful position for at least part of " + Y + ". " + { good: "It is a year to expand and say yes.", mixed: "It is a year of steady progress with a few slow stretches.", care: "It is a year to build patiently, protect what you have and avoid shortcuts." }[yt] },
        { h: "Jupiter: where growth comes from", tone: jr.good ? "good" : "mixed", x: "Jupiter spends most of the year in " + SIGNS[jr.sign] + ", in " + place(jr.sign).txt + "." + (jr.good ? " Tradition counts this as a helpful Jupiter position. Growth comes easily here." : " Tradition counts this as a quieter Jupiter position, so growth here needs your own push.") },
        { h: "Saturn: where discipline is asked", tone: sr.good ? "good" : "care", x: "Saturn spends most of the year in " + SIGNS[sr.sign] + ", in " + place(sr.sign).txt + "." + (sr.good ? " Tradition counts this as a rewarding Saturn position. Effort pays." : " Tradition asks for patience, routine and no shortcuts here.") },
        { h: "Rahu and Ketu: what pulls and what to release", tone: "mixed", x: "Rahu is in " + place(rr.sign).txt + " for most of the year, so ambition and restlessness gather there. Ketu is in " + place(kr.sign).txt + ", where tradition asks you to simplify and hold things lightly." }] });
      if (K) {
        const yrs = K.years.filter(v => +v.from.slice(0, 4) === Y || (+v.from.slice(0, 4) === Y - 1));
        for (const v of yrs) bl.push({ t: "cards", items: [{ h: "Your year chart (Tajika varshaphal) from " + fmtDate(Date.parse(v.from + ":00+05:30")), tone: /caution|effort/.test(v.muntha_reading) ? "care" : /growth/.test(v.muntha_reading) ? "good" : "mixed",
          x: "Each birthday starts a new year chart. This one rises in " + v.varsha_lagna + ". The year lord is **" + v.year_lord + "**, so " + PL_KEY[v.year_lord] + " lead the year. The muntha (the year's focus point) falls in the " + ord(v.muntha_house) + " house of this year chart (" + v.muntha_area + "). Tradition reads it as " + ({ "effort/caution year": "a year that asks effort and care", "growth year": "a year of growth", "mixed year": "a mixed year" }[v.muntha_reading] || v.muntha_reading) + " in that area." +
          (v.sahams_supported && v.sahams_supported.length ? " Year points (sahams) that look supported: " + v.sahams_supported.join(", ") + "." : "") + (v.tajika.length ? " Tajika yogas: " + v.tajika.map(t => t.yoga + " between " + t.between.join(" and ") + ", for " + t.houses.map(h => HOUSE_KEY[h - 1].split(",")[0]).join(" and ") + ": " + t.meaning).join("; ") + "." : "") }] });
        const T = K.transits, dts = T.double_transit.map(d => ord(d.house) + " house (" + d.area + ")");
        if (dts.length && Y === inp.nowY + (inp.nowM >= 10 ? 1 : 0)) bl.push({ t: "p", x: "**Jupiter and Saturn together** touch your " + dts.join(" and ") + " now. A modern rule (double transit) reads this as bringing that area forward, if the birth chart promises it." + (T.double_transit.some(d => [6, 8, 12].includes(d.house)) ? " For a house of work, change or expenses this simply means giving it attention: routine, paperwork, check-ups and planning." : "") });
        if (T.over_natal.length && Y === inp.nowY + (inp.nowM >= 10 ? 1 : 0)) bl.push({ t: "p", x: "Slow planets passing over your birth planets now: " + T.over_natal.map(x => x.transit + " over your " + x.over).join(", ") + ". Tradition reads this as that birth planet's themes being stirred." });
        bl.push({ t: "note", kind: "info", x: "Transits are read from your Moon sign (Phaladeepika 26), with vedha (obstruction and relief) and your Ashtakavarga points. By our convention a slow planet is obstructed only by another slow planet, since a fast planet passes in days. " + DAYLIFE_SRC });
        if (T.eclipses.length) bl.push({ t: "p", x: "Eclipses that touch your birth planets: " + T.eclipses.map(e => e.date + " (" + e.kind + ", on " + e.touches_natal.join(", ") + ")").join("; ") + ". If you like, pick a quieter day near these dates for big decisions; this is optional." });
      }
      // area by area, month by month
      const grid = [], sums = AREAS.map(() => 0), tones = AREAS.map(() => []);
      const MS = MONTHS.slice(m0 - 1);
      for (let m = m0; m <= 12; m++) { const ts = midTs(Y, m), cells = [toneOf(gochar(ts, moonS, FAST).score)];
        AREAS.forEach((a, i) => { const sc = areaScore(ts, a); sums[i] += sc; const t = toneOf(sc); tones[i].push(t); cells.push(t); }); grid.push({ label: MONTHS[m - 1], cells }); }
      bl.push({ t: "p", x: "Area by area in " + (m0 > 1 ? "the rest of " : "") + Y + ":" });
      bl.push({ t: "tones", items: AREAS.map((a, i) => { const t = toneOf(sums[i] / MS.length), gm = MS.filter((_, k) => tones[i][k] === "good"), cm = MS.filter((_, k) => tones[i][k] === "care");
        return { label: a.label, tone: t, line: lineOf(a, t), tip: (gm.length ? "Lighter months: " + gm.join(", ") + ". " : "") + (cm.length ? "Go-steady months: " + cm.join(", ") + "." : gm.length ? "" : "No month stands out. Keep a steady pace all year.") }; }) });
      bl.push({ t: "grid", title: "Month by month, area by area", cols: ["All"].concat(AREAS.map(a => a.short)), rows: grid });
      // transits and what they touch
      const segs0 = rows.slice().sort((a, b) => a.from - b.from || GW[b.p] - GW[a.p]), segs = [];
      for (const r of segs0) { const g = segs.find(x => x.p === r.p && x.sign === r.sign && x.good === r.good); if (g) { const last = g.spans[g.spans.length - 1]; if (last[1] === r.from) last[1] = r.to; else g.spans.push([r.from, r.to]); } else segs.push(Object.assign({}, r, { spans: [[r.from, r.to]] })); }
      bl.push({ t: "p", x: "Transits of " + Y + " and what they touch in your life:" });
      bl.push({ t: "cards", items: segs.map(r => ({ h: r.p + " in " + SIGNS[r.sign] + " · " + r.spans.map(sp => fmtDate(sp[0], 1) + " to " + fmtDate(sp[1] - DAY, 1)).join(", "), tone: r.good ? "good" : "care",
        x: "Touches " + place(r.sign).txt + ". " + (dayLife(r.p, r.h) ? "Day to day (counted from your Moon sign, its " + ord(r.h) + " house): " + dayLifeG(r.p, r.h, r.vedha, r.relieved) + " " : "") + (r.bindus !== null && r.bindus !== undefined ? "Ashtakavarga gives it " + r.bindus + " of 8 points here" + (r.bindus >= 5 ? " (well supported). " : r.bindus <= 3 ? " (thin support). " : ". ") : "") + (r.vedha ? "Normally helpful, but " + r.vedha + " blocks it (vedha). " : "") + (r.relieved ? "Normally a hard position, but " + r.relieved + " relieves it (vipareeta vedha). " : "") +
          (!r.good && r.bindus >= 5 ? "Mixed: a hard position, softened by strong support. " + T_CARE[r.p] + " this area, gently." : r.good && r.bindus !== null && r.bindus !== undefined && r.bindus <= 2 ? "Mixed: a good position with thin support. " + T_USE[r.p] + " this area, step by step." : r.good ? "Supportive. " + T_USE[r.p] + " this area." :
          "Go steady. " + (seenCare.has(r.p) ? "Same watch-points as " + r.p + "'s earlier stretch." : (seenCare.add(r.p), "Watch for: " + T_CARE[r.p].toLowerCase() + " this area.")) +
          (() => { const t = RP.text(r.p); if (t) return " For these months: " + t; const fc = Qf.find(f => f.planet === r.p); return fc ? " For these months: keep the steps on the " + r.p + " card (" + fc.id + ")." : ""; })()) })) });

      const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)), good = rows.filter(r => r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from));
      const uniq = arr => arr.filter((r, i, a) => a.findIndex(x => x.p === r.p) === i).slice(0, 3);
      // (the transit cards above already carry each watch-point and use; no second list)
      strainedP = bad.length ? bad[0].p : null;
    } else bl.push(lock("time of birth", "the year's reading from your Moon sign, area by area and month by month"));
    if (depth >= 3) {
      const segs = []; for (const M of c.dashas) for (const a of subPeriods(M)) if (a.end > Math.max(y0, inp.past ? 0 : now) && a.start < y1) segs.push([M.lord + " – " + a.lord, fmtDate(Math.max(a.start, y0)), fmtDate(Math.min(a.end, y1) - 1)]);
      bl.push({ t: "table", head: ["Dasha running in " + Y, "From", "To"], rows: segs });
      const m0 = periodAt(c.dashas, (y0 + y1) / 2); if (m0) bl.push({ t: "p", x: "Main period of the year: **" + pn(m0.lord) + "**. " + (RP.once(MD_TXT[m0.lord]) || "") });
    }
    const ev = skyEvents(y0, y1, ["Jupiter", "Saturn", "Rahu"], ["Mercury", "Jupiter", "Saturn"]).concat(eclipses(y0, y1)).sort((a, b) => a.ms - b.ms);
    const evY = ev.filter(e => inp.past || e.ms >= now - DAY);
    if (evY.length) bl.push({ t: "table", head: ["Sky events in " + Y, "Exact moment, date (IST)"], rows: evY.map(e => [e.text, fmtDate(e.ms, 1)]) });
    bl.push({ t: "cards", items: [{ h: "Personal year number " + py, x: "By numerology, " + Y + " is a year of " + PYEAR_TXT[py] + " for you." },
      strainedP ? { h: "Main practice for " + Y + ": " + pn(strainedP), x: (RP.text(strainedP) || "") + " " + (RP.once(PERSONA[strainedP].worship) ? PERSONA[strainedP].worship + "." : "Best day: " + PL_DAY[strainedP] + ".") } : null].filter(Boolean) });
    bl.push({ t: "note", kind: "info", x: "Tones come from the classical transit rules counted from your Moon sign, so people with your Moon sign share them. " + (depth === 4 ? "The life area each transit touches is counted from your lagna, which is personal to you. " : "") + "Your dasha is the personal layer. Read them together." });
    sec(id, "year", title, "वार्षिक फल", "A", basisTxt, bl);
  }

  // ---------- 6. MONTH ----------
  function buildMonth(Y, M) {
    const m0 = localToUTC(Y, M, 1, 0, 0, 5.5), m1 = localToUTC(M === 12 ? Y + 1 : Y, M === 12 ? 1 : M + 1, 1, 0, 0, 5.5), mid = localToUTC(Y, M, 15, 12, 0, 5.5), bl = [];
    const ph = moonPhases(m0, m1), ev = skyEvents(m0, m1, ["Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"], ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]).concat(ph, eclipses(m0, m1)).sort((a, b) => a.ms - b.ms);
    const title = (Y === inp.nowY && M === inp.nowM ? "This month: " : "") + MONTHS_FULL[M - 1] + " " + Y; let practice = null;
    if (refs) {
      const ts = midTs(Y, M), all = gochar(ts, moonS, PL.filter(p => p !== "Moon")), base = baseTone(Y), fg = gochar(ts, moonS, FAST), tone = toneOf(fg.score), helping = all.rows.filter(r => r.good).map(r => r.p);
      bl.push({ t: "cards", items: [{ h: MONTHS_FULL[M - 1] + " " + Y + ": a " + { good: "lighter", mixed: "mixed", care: "heavier" }[tone] + " month", tone, x: "The month's movement comes from the faster planets. " + (helping.length ? "In supportive houses from your Moon sign now: " + joinAnd(helping) + "." : "None of the eight planets is in a supportive house right now, so keep the month simple.") + " The year's base tone from the slow planets is " + TONE_WORD[base].toLowerCase() + "." }] });
      bl.push({ t: "tones", items: AREAS.map(a => { const t = toneOf(areaScore(ts, a)); return { label: a.label, tone: t, line: lineOf(a, t) }; }) });
      bl.push({ t: "table", head: ["Planet", "Sign now", "Touches", "Tradition says", "Day to day (from your Moon sign)"], rows: all.rows.map(r => [r.p, SIGNS[ts[r.p]], ord(place(ts[r.p]).h) + ": " + place(ts[r.p]).key, r.good ? "supportive" : "go steady", dayLifeG(r.p, houseFrom(ts[r.p], moonS), r.vedha, r.relieved)]) });
      bl.push({ t: "note", kind: "info", x: DAYLIFE_SRC });
      const days = [], nd = Math.round((m1 - m0) / DAY);
      for (let d = 1; d <= nd; d++) { const t = m0 + (d - 1) * DAY + 12 * 3600000, h = houseFrom(signOf(sidLon("Moon", t)), moonS); const p = ph.find(x => new Date(x.ms + IST).getUTCDate() === d);
        days.push({ d, kind: h === 8 ? "rest" : GOOD.Moon.includes(h) ? "good" : "", mark: p ? (p.text[0] === "P" ? "P" : "A") : "" }); }
      bl.push({ t: "cal", title: "Your Moon days in " + MONTHS_FULL[M - 1], startDow: new Date(m0 + IST).getUTCDay(), days });
      bl.push({ t: "note", kind: "info", x: "Green days: the Moon is in a supportive house from your Moon sign (chandra bala), good for starts and meetings. Dotted days: the Moon is in your 8th house (chandrashtama), better for routine work. P is Purnima and A is Amavasya." });
      const st = all.rows.filter(r => !r.good).sort((a, b) => GW[b.p] - GW[a.p])[0]; practice = st ? st.p : null;
    } else bl.push(lock("time of birth", "this month's themes and your personal Moon-day calendar"));
    if (depth >= 3) { const Md = periodAt(c.dashas, mid); if (Md) { const Ad = periodAt(subPeriods(Md), mid), Pd = Ad ? periodAt(subPeriods(Ad), mid) : null;
      bl.push({ t: "kv", rows: [["Mahadasha", pn(Md.lord)], ["Antardasha", Ad ? pn(Ad.lord) + ", until " + fmtDate(Ad.end) : ""], ["Pratyantar", Pd ? pn(Pd.lord) + ", until " + fmtDate(Pd.end) : ""]] });
      if (Pd) bl.push({ t: "p", x: "This month runs under " + Md.lord + " – " + Ad.lord + " – " + Pd.lord + ". The shortest period, " + Pd.lord + ", colours the weeks with " + PL_KEY[Pd.lord] + "." }); } }
    const evF = ev.filter(e => inp.past || e.ms >= now - DAY);       // from today on
    if (evF.length) bl.push({ t: "table", head: ["Sky events " + (evF.length < ev.length ? "from today" : "this month"), "Exact moment, date (IST)"], rows: evF.map(e => [e.text, fmtDate(e.ms, 1)]) });
    if (practice) { const XBm = (input.problems && input.problems.balance) || {}, t = RP.text(practice), v = XBm[practice] && XBm[practice].action !== "strengthen" ? "" : RP.once(VASTU_TIP[practice]);   // Batch F
      if (t || v) bl.push({ t: "cards", items: [{ h: "Practice for the month: " + pn(practice), x: (t || "") + (v ? " Home tip: " + v : "") }] }); }
    if (Y === inp.nowY && M === 12 && inp.scope === "complete" && !inp.past) bl.unshift({ t: "callout", x: "December is the last month of " + Y + ", so this month's reading covers the rest of the year. The full reading for " + (Y + 1) + " follows." });
    if (K && K.festivals && K.festivals.length) {
      const pre = Y + "-" + String(M).padStart(2, "0"), fs = K.festivals.filter(f => f.date.startsWith(pre));
      if (fs.length) bl.push({ t: "p", x: "**Festivals and vrat days** (for " + (inp.place && inp.place.name ? inp.place.name.split(",")[0] : "your place") + "): " + fs.map(f => +f.date.slice(8) + " " + MONTHS[M - 1] + " " + (f.festival || f.vrat)).join("; ") + ". These follow the tithi at sunrise (or at the festival's own time of day), so they can differ by a day from the exact new or full moon in the sky table, and from your temple calendar." });
    }
    sec("month", "month", title, "मासिक फल", "A", basisTxt, bl);
  }

  // ---------- 6b. YEAR CHANGE: closing one year, entering the next ----------
  function buildClosing(Y) {
    const bl = [];
    if (!refs) { sec("closing", "transition", "Closing " + Y, "साल की विदाई", "A", basisTxt, [lock("time of birth", "what " + Y + " was about for you and what to leave behind")]); return; }
    const [y0, y1] = yearSpan(Y), rows = slowRows(y0, y1), yt = baseTone(Y), nt = baseTone(Y + 1), jr = longest(rows, "Jupiter"), sr = longest(rows, "Saturn");
    bl.push({ t: "cards", items: [
      { h: "What " + Y + " was about: a " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + " year", tone: yt, x: "Jupiter worked on " + place(jr.sign).txt + ". Saturn asked for discipline in " + place(sr.sign).txt + ". If these areas took most of your energy in " + Y + ", that matches the tradition." },
      { h: "How " + (Y + 1) + " compares: " + (nt === yt ? "a similar base tone" : ({ good: 2, mixed: 1, care: 0 }[nt] > { good: 2, mixed: 1, care: 0 }[yt] ? "lighter than " + Y : "asks for more care than " + Y)), tone: nt, x: "The base tone of " + (Y + 1) + " is " + { good: "supportive", mixed: "mixed", care: "demanding" }[nt] + " by the same rules. The full reading for " + (Y + 1) + " follows below." }] });
    const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)).filter((r, i, a) => a.findIndex(x => x.p === r.p) === i);
    bl.push({ t: "p", x: "Leave behind before you enter " + (Y + 1) + ":" });
    bl.push({ t: "list", items: bad.length ? bad.map(r => T_LEAVE[r.p] + " " + place(r.sign).key + ".") : ["Nothing heavy. " + Y + " was supportive, so carry its good habits forward."] });
    const [n0, n1] = yearSpan(Y + 1), ch = skyEvents(n0, n1, ["Jupiter", "Saturn", "Rahu"], []), endS = transitSigns(y1 - DAY);
    const seen = { Jupiter: endS.Jupiter, Saturn: endS.Saturn, Rahu: endS.Rahu }, items = [];
    for (const e of ch) { const was = place(seen[e.p]), now2 = place(e.sign); items.push(fmtDate(e.ms) + ": " + e.p + " moves from " + SIGNS[seen[e.p]] + " to " + SIGNS[e.sign] + ". Its focus shifts from " + was.key + " to " + now2.key + "." + (e.p === "Rahu" ? " Ketu moves to the opposite sign at the same time." : "")); seen[e.p] = e.sign; }
    bl.push({ t: "p", x: "What changes in " + (Y + 1) + ":" });
    bl.push({ t: "list", items: items.length ? items : ["No slow planet changes sign in " + (Y + 1) + ". The themes of " + Y + " continue."] });
    const care = bad.length ? bad[0].p : c.care;
    bl.push({ t: "cards", items: [{ h: "A closing practice for the last weeks of " + Y, x: "Finish or drop one pending thing. Thank one person who helped you this year. " + RP.text(care) }] });
    sec("closing", "transition", "Closing " + Y, "साल की विदाई", "A", basisTxt, bl);
  }
  if (depth >= 2) {
    if (inp.scope === "transition") { buildClosing(inp.year); buildMonth(inp.year, 12); buildYear(inp.year + 1, "year2"); }
    else {
      if (want("month")) buildMonth(inp.year, inp.month);
      // forward-looking: in December the month section is the rest of the year, so no separate year part
      const restOnlyThisMonth = inp.scope === "complete" && !inp.past && inp.year === inp.nowY && inp.nowM === 12;
      if (want("year") && !restOnlyThisMonth) buildYear(inp.year, "year");
      if (inp.scope === "complete" && inp.year === inp.nowY && inp.nowM >= 10) buildYear(inp.year + 1, "year2");
    }
  }

  // ---------- 7. REMEDIES ----------
  if (depth >= 2) {
    const items = [], seen = new Set();
    const home = [];
    const XB = (input.problems && input.problems.balance) || {};   // Batch B1: no home tip that adds more of a planet in excess
    // Batch F: a home tip adds to a planet, so it is given only to a planet being built up; any other planet's corner is kept clean
    const VT = p => XB[p] && ((XB[p].excess && XB[p].excess.length) || XB[p].action !== "strengthen") ? "Keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];
    [...carded].forEach(p => { if (VASTU_TIP[p]) home.push("**" + pn(p) + "** · home (Vastu, " + DIRECTION[p] + "): " + VT(p) + " Lal Kitab ties " + p + " to " + LK_REL[p] + ", so keep those bonds warm. Day: " + PL_DAY[p] + "."); });
    // the client's choices from the arbiter apply here too: a secular plan gets no worship line
    const pu = input.problems && input.problems.start_with && input.problems.start_with.profile || {};
    const secularPlan = pu.preference === "secular" || inp.profile.preference === "secular";
    const add = (p, why) => { if (seen.has(p) || carded.has(p)) return; seen.add(p);
      const per = PERSONA[p] || {}, fl = chartFaults(c, p, given), steps = RP.text(p, 2), w = XB[p] && !XB[p].prayer_ok ? "" : RP.once(per.worship || ""), v = RP.once(VT(p));
      const fx = fl.length ? "In your chart: " + fl.map(x => x[1]).join("; ") + ". " + per.faults[fl[0][0]].means.charAt(0).toUpperCase() + per.faults[fl[0][0]].means.slice(1) + "; your part: " + per.faults[fl[0][0]].your_part + ". " : "";
      items.push({ h: pn(p) + " · " + why, tag: "B", x: (per.metaphor ? "Think of " + p + " as " + per.metaphor + ". " : "") + fx + (steps ? "Steps: " + steps + " " : "") +
        (w && !secularPlan ? "Worship (optional): " + w + ". " : "") + (v ? "Home (Vastu, " + DIRECTION[p] + "): " + v + " " : "") + "Lal Kitab ties " + p + " to " + LK_REL[p] + ", so keep those bonds warm." }); };
    add(c.care, "needs care in your chart");
    if (md) add(md.lord, "your current mahadasha lord");
    add(MULANK_PLANET[mul], "your mulank planet");
    const bl = [];
    if (carded.size) bl.push({ t: "p", x: "The planets behind your questions (" + [...carded].join(", ") + ") have their daily steps, daan and worship on their cards in Your questions. Here are their home and family remedies:" });
    if (home.length) bl.push({ t: "list", items: home });
    if (items.length) { if (carded.size) bl.push({ t: "p", x: "Other planets that matter now:" }); bl.push({ t: "cards", items }); }
    if (K && K.lal_kitab_rin && K.lal_kitab_rin.length && !secularPlan) bl.push({ t: "p", x: "Lal Kitab family debt (rin): " + K.lal_kitab_rin.map(r => r.rin + ", shown by " + r.planets.join(" and ") + ". Optional folk remedy: " + r.remedy.replace(/^family remedy: /, "").replace(/equal small contribution/, "a small, voluntary, equal contribution")).join(" ") + " Nobody should be pressed to give." });
    if (K && K.trees && !secularPlan) bl.push({ t: "p", x: "**Tree remedy (folk tradition):** your birth-star tree is " + K.trees.birth_star_tree + "." + (carded.size ? " Planet trees for the planets behind your questions: " + [...carded].map(p => p + ": " + K.trees.planet_trees[p]).join("; ") + "." : "") + " Plant or adopt one and water it regularly. " + cap1(K.trees.safety) + "." });
    if (K && K.lal_kitab) { const lk = K.lal_kitab, bits = [];
      if (lk.sleeping_houses.length) bits.push("sleeping houses " + lk.sleeping_houses.map(x => x.house + " (woken by " + x.awaken_with + ")").join(", "));
      if (lk.dasha_now) bits.push("the Lal Kitab cycle is in " + lk.dasha_now.lord + "'s years until " + fmtDate(Date.parse(lk.dasha_now.end)));
      if (lk.effects && carded.size) bits.push("for the planets behind your questions, Lal Kitab reads: " + [...carded].map(p => p + " in your " + ord(P[p].house) + ", " + lk.effects[p]).join("; "));
      if (lk.dharmi) bits.push("a dharmi (religious) teva: Jupiter and Saturn together");
      if (lk.nabalig) bits.push("a nabalig teva: the first 12 years were read year by year");
      if (bits.length) { bl.push({ t: "p", x: "**Lal Kitab notes** (folk tradition):" }); bl.push({ t: "list", items: bits.map(b => cap1(b) + ".").concat(["A sleeping house is woken with its waking planet's simple steps."]) }); } }
    if (depth === 4) { const pk = PL.filter(p => LK_PAKKA[p].includes(P[p].house)); bl.push({ t: "p", x: pk.length ? "Lal Kitab note: " + pk.join(", ") + (pk.length > 1 ? " sit" : " sits") + " in a pakka ghar (a house that belongs to it in Lal Kitab), which Lal Kitab reads as a settled, dependable planet." : "Lal Kitab note: no planet sits in its pakka ghar (permanent house) in your chart. Lal Kitab then relies more on keeping the related family bonds good." }); }
    bl.push({ t: "list", items: ["Every remedy here is free or costs very little. Never borrow money for a remedy.", "No gemstone, costly puja or yantra is suggested from a report. Those need a personal reading, and are never compulsory.", "A remedy is a support for faith and habit. For health, legal or money problems, also see a doctor, lawyer or CA."] });
    sec("remedies", "all", carded.size ? "Home and family remedies" : "Simple remedies", "सरल उपाय", "B", basisTxt, bl);
  }

  // ---------- 7b. your questions: per-problem readings from the Python life-area model ----------
  // The skill CLI computes these (astro-engine/engine/problem_reading.py) and passes them in as input.problems.
  // The web page has no Python, so it shows this part only when the readings are supplied.
  if (input.problems && input.problems.mode === "stop") {
    // safety gate: crisis or danger in the client's words -> only safety steps, no chart reading, no remedies
    const bl = input.problems.must.map(m => ({ t: "note", kind: "safety", x: m }));
    bl.push({ t: "p", x: input.problems.note });
    sec("questions", "life", "Your safety first", "पहले आपकी सुरक्षा", "B", basisTxt, bl);
  } else if (input.problems && input.problems.areas && input.problems.areas.length && (inp.scope === "complete" || inp.scope === "life")) {
    const Q = input.problems, bl = [];
    if (depth < 4) bl.push(lock("time and place of birth", "readings for the questions you asked"));
    else {
      const mustBox = Q.must && Q.must.length ? { t: "note", kind: "safety", x: Q.must.join(" ") } : null;
      // professional structure (NN/g long-form guidance): summary first, numbered sub-sections, callouts, cards
      const scoredT = a => ["good", "mixed", "care"].includes(a.tone);
      const toneOf = a => scoredT(a) ? a.tone : "care";
      const words = { good: "supportive", mixed: "mixed", care: "asks for care" };
      const sc = Q.areas.filter(scoredT), byTone = t => sc.filter(a => a.tone === t).map(a => a.title.toLowerCase());
      const parts = ["good", "mixed", "care"].filter(t => byTone(t).length).map(t => "**" + joinAnd(byTone(t)) + "** " + (byTone(t).length > 1 ? "are " : "is ") + words[t]);
      const f0 = Q.faults && Q.faults[0];
      bl.push({ t: "callout", x: "**In short:** " + (parts.length ? parts.join("; ") + "." : "Your questions are read for care, not judged from the chart.") +
        (f0 ? " Your questions touch **" + f0.planet + "** (" + f0.id + ")" + (Q.faults[1] ? " and **" + Q.faults[1].planet + "** (" + Q.faults[1].id + ")" : "") + " most. " : " ") +
        (Q.start_with && Q.start_with.daily_minutes ? "Your plan takes about **" + Q.start_with.daily_minutes + " minutes a day**." : "") });
      if (mustBox) bl.push(mustBox);
      // 1. at a glance
      bl.push({ t: "h4", n: "1", x: "Your questions at a glance", sub: Q.period ? Q.period.replace(/^Your period now: /, "").replace(/\.$/, "") : "" });
      const effect = t => { const m = (t || "").match(/This period[^.]*\./); return m ? m[0].replace(/^This period /, "Right now this period ") : t; };
      bl.push({ t: "tones", items: Q.areas.map(a => ({ label: a.title, tone: toneOf(a),
        line: scoredT(a) ? (a.sides ? "Helped by " + a.sides[0].what + "; watch " + a.sides[1].what + ". " : "") + effect(a.now) : (a.tone === "safety_only" ? "Safety comes first here; this is not read from the chart." : "Read for care, not judged from the chart; supportive steps are below."), tip: "" })) });
      // 2. the funnel
      if (Q.faults && Q.faults.length) {
        bl.push({ t: "h4", n: "2", x: "What in your chart is behind them", sub: Q.faults.length + " planets" });
        bl.push({ t: "p", x: "One card per planet, always in the same four steps: **who the planet is**, **how it behaves in your chart**, **your strategy**, and **what to do**. Tags show steps that are already in your plan." });
        bl.push({ t: "callout", x: "**How to read the cards.** Your chart has 12 houses, each one an area of life (money, home, work and so on). A planet **sits** in one house and **manages** one or two others, so it shapes all of them. Planets sitting together mix their effects, for good and bad. What a card says a planet can show is a tendency, not a fixed outcome. Tags: **daily**, **weekly**, **once** are in your plan now; **add later** comes once those are easy; **plan 2** only if nothing improves by day 30. Grey tags are extra steps, not in your plan; they show how often to do them if you choose to." });
        for (const f of Q.faults) bl.push({ t: "fault", f });
      }
      // 3. question by question
      bl.push({ t: "h4", n: "3", x: "Question by question", sub: "how sure: high, medium or low" });
      for (const a of Q.areas) {
        const careTxt = (a.care || "").split(/;\s*/).filter(x => !/^never |^no chart reading|^say /i.test(x.trim())).join("; ");
        bl.push({ t: "qcard", a: { title: a.title, tone: toneOf(a), conf: scoredT(a) ? a.confidence : null, faults: a.faults,
          sides: a.sides ? a.sides : null, line: scoredT(a) ? a.now : null,
          why: a.causes.filter(x => !/^(Extra chart check|Pattern|Birth-time check|Obstruction planet)/.test(x)),
          notes: a.causes.filter(x => /^(Extra chart check|Pattern|Birth-time check|Obstruction planet)/.test(x)).map(x => x.replace(/^Extra chart check: /, "")),
          do: a.do_first || [], practice: a.practice || [],
          care: careTxt ? careTxt.charAt(0).toUpperCase() + careTxt.slice(1) + "." : null } });
      }
      // 4. one plan
      if (Q.start_with) {
        const s = Q.start_with;
        bl.push({ t: "h4", n: "4", x: "Your plan", sub: "every step listed once" });
        bl.push({ t: "plan", cols: [
          { h: "Once, this month", items: s.once || [] },
          { h: "Every day", sub: "about " + s.daily_minutes + " minutes", items: s.daily || [] },
          { h: "Every week or month", items: s.weekly || [] },
          { h: "Add later", sub: "once the first steps are easy", items: (s.later || []).map(x => x.text) }] });
        if (K && K.remedy_start) { const st = Q.faults.slice(0, 3).map(f => (K.remedy_start[f.planet] && K.remedy_start[f.planet].date) ? "**" + f.planet + " card:** " + K.remedy_start[f.planet].vara + " " + K.remedy_start[f.planet].date + ", " + K.remedy_start[f.planet].time : null).filter(Boolean);
          if (st.length) bl.push({ t: "callout", x: "**Good days to begin** (the planet's weekday and hour, waxing Moon, a good star for you): " + st.join("; ") + ". Starting on another day is fine; steady practice matters more than the date." }); }
        if (s.dropped && s.dropped.length) bl.push({ t: "note", kind: "info", x: "**Left out for you:** " + s.dropped.slice(0, 6).map(x => x.text + " (" + x.why + ")").join("; ") + "." });
        if (s.stop_rules) bl.push({ t: "callout", x: "**Rules for every practice.** " + s.stop_rules.join(" ") });
        if (s.fallback) {
          const fb = s.fallback;
          bl.push({ t: "h4", n: "5", x: "If things do not improve", sub: "your fallback plan" });
          bl.push({ t: "p", x: fb.how_to_judge });
          bl.push({ t: "ladder", items: fb.stages.map(x => x.later_options && x.later_options.length ? Object.assign({}, x, { do: x.do.concat(["Only at the review after that, if still no change: " + x.later_options.join(" ")]) }) : x) });
          (fb.triggers || []).forEach(n => bl.push({ t: "note", kind: "warn", x: n }));
          // Batch C: fixed dates (sub-period and slow-transit changes) restart the review count; each is a swap, never an addition
          if ((fb.dated || []).length) {
            bl.push({ t: "p", x: "**Dates to re-plan** (a change of phase, not a forecast)" + (fb.now_phase && fb.now_phase.length ? "; running now: " + fb.now_phase.join(", ") : "") + ":" });
            bl.push({ t: "list", items: fb.dated.map(e => "**" + e.date + ":** " + e.what + ". " + e.do.join(" ")) });
          }
          if ((fb.reviews || []).length) bl.push({ t: "p", x: "**Review dates:** " + fb.reviews.join(", ") + " (each fixed date above restarts the 30-day count)." });
          fb.never.forEach(n => bl.push({ t: "note", kind: "safety", x: n }));
        }
      }
      if (Q.life_plan && Q.life_plan.length) {
        bl.push({ t: "h4", n: "6", x: "Your whole life, part by part", sub: Q.life_plan.length + " parts in 8 groups" });
        bl.push({ t: "p", x: "A reference, not a to-do list. Each part of life gets one or two steps that suit your chart. Pick from here only after your plan above feels easy." });
        const layers = [];
        Q.life_plan.forEach(d => { const L = d.layer || "Life"; let g = layers.find(x => x.L === L); if (!g) layers.push(g = { L, items: [] }); g.items.push("**" + d.dim + "** (" + d.hi + "): " + d.items.join("; ")); });
        layers.forEach(g => { bl.push({ t: "p", x: "**" + g.L + "**" }); bl.push({ t: "list", items: g.items }); });
      }
      const avoid = [...new Set(Q.areas.flatMap(a => a.avoid))];
      if (avoid.length) bl.push({ t: "note", kind: "info", x: "**Gems to avoid (never advice; listed only so you can warn against them):** " + avoid.map(a => a.replace(/^Do not wear /, "").replace(/\s*\(.*$/, "").replace(/:.*$/, "")).join(", ") + ". They would strengthen a planet that is pressing on your questions." });
      bl.push({ t: "note", kind: "info", x: Q.note + " No gemstone is suggested in a report." });
    }
    sec("questions", "life", "Your questions", "आपके सवाल", "B", basisTxt, bl);
  }
  // ---------- 8. snapshot (built last, shown first) ----------
  if ((inp.scope === "complete" || inp.scope === "overall") && depth >= 2) {
    const g = [];
    if (depth === 4) g.push({ k: "Lagna", v: sg(c.asc.sign) });
    g.push({ k: "Moon sign", v: moonS !== null ? sg(moonS) : "Needs birth time" });
    if (c.nakCertain) g.push({ k: "Birth star", v: NAK[P.Moon.nak][0] + " (" + NAK[P.Moon.nak][1] + ")" });
    g.push({ k: K ? "Strongest helper" : "Strongest planet", v: pn(c.support), x: PL_KEY[c.support], tone: "good" });
    g.push({ k: K ? "Strongest pressure" : "Needs care", v: pn(c.care), x: PL_KEY[c.care], tone: "care" });
    if (md) g.push({ k: "Period now", v: md.lord + (ad ? " – " + ad.lord : ""), x: ad ? "until " + fmtDate(ad.end) : "" });
    if (refs) {
      const yY = !inp.past && inp.scope === "complete" && inp.year === inp.nowY && inp.nowM >= 10 ? inp.year + 1 : inp.year;
      const mt = toneOf(gochar(midTs(inp.year, inp.month), moonS, FAST).score), yt = baseTone(yY, fromMonth(yY));
      g.push({ k: MONTHS_FULL[inp.month - 1] + " " + inp.year, v: { good: "Lighter month", mixed: "Mixed month", care: "Heavier month" }[mt], tone: mt });
      g.push({ k: (fromMonth(yY) > 1 ? "Rest of " : "Year ") + yY, v: { good: "Supportive", mixed: "Mixed", care: "Demanding" }[yt], tone: yt });
    }
    g.push({ k: "Do this first", v: firstStep, wide: true });
    sec("snapshot", "overall", "Your snapshot", "सार", "calc", basisTxt, [{ t: "glance", items: g },
      { t: "p", x: (depth === 4 ? LAGNA_TXT[c.asc.sign] + " " : "") + (moonS !== null ? MOON_TXT[moonS] : "Your core drive works through " + SUN_KEY[P.Sun.sign] + ".") }]);
  }
  // ---------- 9. about ----------
  if (input.problems && input.problems.research && input.problems.research.length && inp.scope === "complete") {
    const Qr = input.problems.research.filter(x => !/mortality|survival|lifespan/i.test(x.claim));
    sec("evidence", "all", "The research behind your steps", "शोध", "calc", "", [
      { t: "p", x: "Steps tested in research come first in your plan, then professional practice, then classical texts, then tradition. Research supports the practice itself, not its link to a planet." },
      { t: "list", items: Qr.map(x => x.claim + " (" + x.cite + ")") }]);
  }
  if (K && inp.scope === "complete") { const A_ = K.astrologer, ks = K.strength.planets;
    sec("astro", "all", "For your astrologer", "ज्योतिषी के लिए", "calc", basisTxt, [
      { t: "p", x: "Technical details for a consultation. They support the readings above; nothing here is a separate prediction." },
      { t: "kv", rows: [
        ["Shadbala (rupas)", Object.entries(A_.shadbala_rupas).map(([p, v]) => p + " " + v).join(", ")],
        ["Vimshopaka (of 20)", PL.filter(p => ks[p].vimshopaka !== null).map(p => p + " " + ks[p].vimshopaka).join(", ")],
        ["Ishta minus kashta", PL.filter(p => ks[p].ishta_kashta !== null).map(p => p + " " + (ks[p].ishta_kashta > 0 ? "+" : "") + Math.round(ks[p].ishta_kashta)).join(", ")],
        ["Jaimini", "Atmakaraka " + A_.jaimini.atmakaraka + "; karakamsa " + A_.jaimini.karakamsa + "; arudha lagna " + A_.jaimini.AL + "; upapada " + A_.jaimini.UL + (A_.jaimini.chara_dasha_now ? "; chara dasha " + A_.jaimini.chara_dasha_now.sign + " to " + A_.jaimini.chara_dasha_now.end : "")],
        ["Badhaka lord", A_.badhaka],
        ["House strength (bhava bala)", "strongest " + A_.bhava_bala.strongest.map(ord).join(", ") + "; weakest " + A_.bhava_bala.weakest.map(ord).join(", ")],
        ["Deeptadi states", Object.entries(A_.deeptadi).map(([p, v]) => p + " " + v.split(" (")[0]).join(", ")],
        ["Rays (rashmi)", A_.rays.total + " (" + A_.rays.band + ")"],
        ["Abda and masa lords", A_.abda_masa.join(" and ") + (A_.planetary_war.length ? "; planetary war: " + A_.planetary_war.map(w => w.winner + " over " + w.loser).join(", ") : "")],
        Object.keys(A_.conditional_dashas).length ? ["Conditional dashas that apply", Object.entries(A_.conditional_dashas).map(([n, l]) => n + " (" + l + " now)").join(", ")] : null,
        A_.kalachakra_now ? ["Kalachakra dasha", A_.kalachakra_now.sign + " until " + A_.kalachakra_now.end] : null,
        A_.narayana_now ? ["Narayana dasha", A_.narayana_now.sign + " until " + A_.narayana_now.end] : null,
        A_.lk_sleeping_planets.length ? ["Lal Kitab sleeping planets", A_.lk_sleeping_planets.join(", ")] : null,
        K.yogas.some(y => y.level === "cancelled") ? ["Yogas formed but cancelled", K.yogas.filter(y => y.level === "cancelled").map(y => y.name + " (" + y.members.join(" + ") + ")").join("; ")] : null,
        ["Gulika", "house " + A_.gulika],
        A_.karaka_alerts.length ? ["Jaimini karaka notes", A_.karaka_alerts.join("; ")] : null,
        ["Birth panchang yogas", A_.birth_panchang_yogas.join(", ") || "none"],
        ["Special lagnas", Object.entries(A_.special_lagnas).map(([k, v]) => k.replace(/_/g, " ") + " " + v).join(", ")],
        K.ashtottari ? ["Ashtottari dasha", K.ashtottari.lord + " until " + K.ashtottari.end] : null,
        ["SAV, houses 9-12", Object.entries(K.transits.sav_flow.values).map(([h, v]) => h + ": " + v).join(", ")],
        ["Good solar months to start", "Sun in " + K.transits.good_months.best_sun_signs.join(", ")],
        K.care.next_maturity ? ["Next planet to mature (popular)", K.care.next_maturity.planet + " at " + K.care.next_maturity.age] : null].filter(Boolean) }]);
  }
  sec("about", "all", "About this report", "रिपोर्ट के बारे में", "calc", "", [
    { t: "depth", level: depth, labels: ["Name", "Date", "Time", "Place"], gives: DEPTH_INFO[depth].gives, next: missing },
    { t: "list", items: ["Report version " + ((inp.problems && inp.problems.version) || BUILD_INFO).engine + " (" + ((inp.problems && inp.problems.version) || BUILD_INFO).git + "), made " + fmtDate(now) + ".",
    "Planet positions, lagna and dasha dates are calculated. They were checked against the Swiss Ephemeris (Lahiri ayanamsa) on 400 full test charts: every sign, house and nakshatra matched, and dasha dates agreed to within about a day.",
    "Yogas, dasha and transit readings follow the classical texts. Numerology, name numbers, favourable colours and the Kaal Sarp pattern are popular beliefs.",
    "The readings are traditional interpretations for reflection and planning. They are not guaranteed predictions, and not medical, legal or financial advice."] }]);
  for (const s of S) { s.ord = s.id === "remedies" && inp.scope !== "complete" ? 85 : PLAN[s.id][0]; s.ch = PLAN[s.id][1]; }
  if (input.problems && input.problems.mode === "stop") {     // crisis: the rest of the reading waits
    for (let i = S.length - 1; i >= 0; i--) if (!["identity", "questions"].includes(S[i].id)) S.splice(i, 1);
  }
  S.sort((a, b) => a.ord - b.ord); R.chapters = inp.scope === "transition" ? Object.assign({}, CHAPTERS, { b: ["From " + inp.year + " into " + (inp.year + 1), "साल का बदलाव"] }) : CHAPTERS;
  return R;
}
