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
  // a period's "use it to ..." advice feeds its planet; leave it out when that planet works against this chart (18 Dec 2026)
  const mdTxt = lord => { const t = MD_TXT[lord] || "", pl = K && K.strength && K.strength.planets[lord];
    return pl && pl.E < 0 ? t.replace(/\s*Use it to [^.]*\./, "") : t; };
  if (K) { c.support = K.strength.helper; c.care = K.strength.pressure; }
  TR = K ? K.transit_rules : null;                                  // vedha and bindus only with the deep model
  const kStr = p => K && K.strength.planets[p];
  const sw = p => kStr(p) ? kStr(p).word : strengthWord(c.strength[p].score);   // one strength word everywhere
  const RP = makePicker(c, given);
  // v4 layout (owner, 14 Dec 2026): one home per fact; used with the deep pack for the complete report without questions
  const V4 = !!K && inp.scope === "complete" && !(input.problems && (input.problems.mode === "stop" || (input.problems.areas && input.problems.areas.length))) && input.layout !== "v3";
  let lifeItems = null;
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
      const bpRows = [["Tithi: " + BPD.tithi[tIdx].name + (V4 ? ", " + paksha.split(" ")[0] + " paksha" : ""), BPD.tithi[tIdx]], ["Tithi group: " + grp.name, grp], ["Weekday: " + WEEKDAY[wd] + (V4 && wnote ? " (born before sunrise, so the Vedic day is the one before)" : ""), BPD.vara[wd]],
        ["Nakshatra: " + nk[0] + (V4 ? " pada " + P.Moon.pada + ", deity " + nk[2] : ""), BPD.nakshatra[P.Moon.nak]], ["Yoga: " + yg, BPD.yoga[Math.floor(norm(P.Sun.lon + P.Moon.lon) / (360 / 27))]], ["Karana: " + BP_K.name, BP_K]];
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
        for (const p of H.planets) { const up = [3, 6, 10, 11].includes(house); score += MALEFIC.has(p) ? (up ? 0.5 : -0.5) : 0.5; bits.push(V4 ? p + " sits here (see its card)." : c.ref === "lagna" ? p + " sits here: " + PIH[p][house - 1] + "." : p + " sits here."); }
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
        // a tip that feeds the area's planet (e.g. "teach what you learn" for Jupiter) is dropped when that planet works
        // against this chart (Jupiter rules the 3rd and 6th for Libra lagna): more of it is not a remedy (owner, 18 Dec 2026)
        const against = K && K.strength && K.strength.planets[k] ? K.strength.planets[k].E < 0 : c.strength[k].score < 0;
        const tip2 = against && house === 5 ? tip.replace(/\s*Teach someone what you learn\./, "") : tip;
        return { label, tone, line: bits.join(" "), tip: "What helps: " + tip2, house };
      });
      if (prof.focus) items.sort((a, b) => (b.house === FOCUS_HOUSE[prof.focus]) - (a.house === FOCUS_HOUSE[prof.focus]));
      lifeItems = items;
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
      let x = mdTxt(md.lord); RP.once(x);
      if (depth === 4 && !V4) { const ruled = c.houses.filter(h => h.lord === md.lord).map(h => h.n); x += " In your chart " + md.lord + " sits in the " + ord(P[md.lord].house) + " house" + (ruled.length ? " and rules the " + ruled.map(ord).join(" and ") + (ruled.length > 1 ? " houses" : " house") : "") + ", so this period switches on: " + [P[md.lord].house].concat(ruled).filter((v, i, a) => a.indexOf(v) === i).map(h => HOUSE_KEY[h - 1]).join("; ") + "."; }
      const life = l => { const hs = [P[l].house].concat(c.houses.filter(h => h.lord === l).map(h => h.n)); return P[l] && P[l].house ? "Day to day: " + periodLife(hs) + "." : ""; };   // daylife.js, BPHS house meanings
      if (V4) x += " (How " + md.lord + " sits in your chart is on its card in Who you are.)";
      else if (kStr(md.lord)) x += " " + md.lord + " is " + kStr(md.lord).word + " in your chart and " + kStr(md.lord).role + ".";
      else if (md.lord !== "Rahu" && md.lord !== "Ketu") x += " " + md.lord + " is " + sw(md.lord) + " in your chart.";
      if (depth === 4) x += " " + life(md.lord);
      nb.push({ t: "cards", items: [{ h: "You are in " + pn(md.lord) + " mahadasha, " + fmtMonth(md.start) + " to " + fmtMonth(md.end), x },
        ad ? { h: "Sub-period now: " + md.lord + " – " + ad.lord + ", until " + fmtDate(ad.end), x: "The sub-period adds the flavour of " + ad.lord + ": " + PL_KEY[ad.lord] + "." + (depth === 4 ? " " + life(ad.lord) : "") } : null].filter(Boolean) });
      if (V4 && ad) { const pd = periodAt(subPeriods(ad), now); if (pd) nb.push({ t: "p", x: "Shortest period now (pratyantar): " + md.lord + " – " + ad.lord + " – " + pd.lord + ", until " + fmtDate(pd.end) + ". It colours these weeks with " + PL_KEY[pd.lord] + "." }); }
      const nxt = c.dashas[c.dashas.indexOf(md) + 1]; if (nxt && !V4) nb.push({ t: "p", x: "Next mahadasha: " + pn(nxt.lord) + " from " + fmtMonth(nxt.start) + ". " + mdTxt(nxt.lord) });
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
  const yearStrained = {};
  function buildYear(Y, id) {
    const m0 = fromMonth(Y), [yA, y1] = yearSpan(Y), y0 = m0 > 1 ? localToUTC(Y, m0, 1, 0, 0, 5.5) : yA, bl = [];
    const title = m0 > 1 ? "The rest of " + Y + " (" + MONTHS[m0 - 1] + " to Dec)" : (Y === inp.nowY ? "This year: " : Y === inp.nowY + 1 ? "Next year: " : "Year ") + Y;
    const py = reduce9(String(inp.date[2]) + inp.date[1] + Y); let strainedP = null;
    if (refs) {
      const rows = slowRows(y0, y1), yt = baseTone(Y, m0), jr = longest(rows, "Jupiter"), sr = longest(rows, "Saturn"), rr = longest(rows, "Rahu"), kr = longest(rows, "Ketu");
      bl.push({ t: "cards", items: [
        { h: "Overall energy of " + Y + ": " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt], tone: yt, x: "The slow planets (Jupiter, Saturn, Rahu, Ketu) set the background of a year. By the classical transit rules from your Moon sign, " + rows.filter(r => r.good).map(r => r.p).filter((v, i, a) => a.indexOf(v) === i).length + " of the four are in a helpful position for at least part of " + Y + ". " + { good: "It is a year to expand and say yes.", mixed: "It is a year of steady progress with a few slow stretches.", care: "It is a year to build patiently, protect what you have and avoid shortcuts." }[yt] },
        V4 ? null : { h: "Jupiter: where growth comes from", tone: jr.good ? "good" : "mixed", x: "Jupiter spends most of the year in " + SIGNS[jr.sign] + ", in " + place(jr.sign).txt + "." + (jr.good ? " Tradition counts this as a helpful Jupiter position. Growth comes easily here." : " Tradition counts this as a quieter Jupiter position, so growth here needs your own push.") },
        V4 ? null : { h: "Saturn: where discipline is asked", tone: sr.good ? "good" : "care", x: "Saturn spends most of the year in " + SIGNS[sr.sign] + ", in " + place(sr.sign).txt + "." + (sr.good ? " Tradition counts this as a rewarding Saturn position. Effort pays." : " Tradition asks for patience, routine and no shortcuts here.") },
        V4 ? null : { h: "Rahu and Ketu: what pulls and what to release", tone: "mixed", x: "Rahu is in " + place(rr.sign).txt + " for most of the year, so ambition and restlessness gather there. Ketu is in " + place(kr.sign).txt + ", where tradition asks you to simplify and hold things lightly." }].filter(Boolean) });
      if (K) {
        const yrs = K.years.filter(v => +v.from.slice(0, 4) === Y || (+v.from.slice(0, 4) === Y - 1));
        for (const v of yrs) bl.push({ t: "cards", items: [{ h: "Your year chart (Tajika varshaphal) from " + fmtDate(Date.parse(v.from + ":00+05:30")), tone: /caution|effort/.test(v.muntha_reading) ? "care" : /growth/.test(v.muntha_reading) ? "good" : "mixed",
          x: "Each birthday starts a new year chart. This one rises in " + v.varsha_lagna + ". The year lord is **" + v.year_lord + "**, so " + PL_KEY[v.year_lord] + " lead the year. The muntha (the year's focus point, which moves one sign a year from your lagna; Tajika Neelakanthi) falls in the " + ord(v.muntha_house) + " house of this year chart (" + v.muntha_area + "). Tradition reads it as " + ({ "effort/caution year": "a year that asks effort and care", "growth year": "a year of growth", "mixed year": "a mixed year" }[v.muntha_reading] || v.muntha_reading) + " in that area." +
          (v.sahams_supported && v.sahams_supported.length ? " Year points (sahams: sensitive points worked out from the year chart, Tajika Neelakanthi) that look supported: " + v.sahams_supported.join(", ") + "." : "") + (v.tajika.length ? " Tajika yogas (links between planets in the year chart, Tajika Neelakanthi): " + v.tajika.map(t => t.yoga + (TAJ_DEF[t.yoga] ? " (" + TAJ_DEF[t.yoga] + ")" : "") + " between " + t.between.join(" and ") + ", for " + t.houses.map(h => HOUSE_KEY[h - 1].split(",")[0]).join(" and ") + ": " + t.meaning).join("; ") + "." : "") }] });
        const T = K.transits, dts = T.double_transit.map(d => ord(d.house) + " house (" + d.area + ")");
        if (dts.length && Y === inp.nowY + (inp.nowM >= 10 ? 1 : 0)) bl.push({ t: "p", x: "**Jupiter and Saturn together** touch your " + dts.join(" and ") + " now. A modern rule (double transit) reads this as bringing that area forward, if the birth chart promises it." + (T.double_transit.some(d => [6, 8, 12].includes(d.house)) ? " For a house of work, change or expenses this simply means giving it attention: routine, paperwork, check-ups and planning." : "") });
        if (T.over_natal.length && Y === inp.nowY + (inp.nowM >= 10 ? 1 : 0)) bl.push({ t: "p", x: "Slow planets passing over your birth planets now: " + T.over_natal.map(x => x.transit + " over your " + x.over).join(", ") + ". Tradition reads this as that birth planet's themes being stirred." });
        bl.push({ t: "note", kind: "info", x: "Transits are read from your Moon sign (Phaladeepika 26), with vedha (obstruction and relief) and your Ashtakavarga points (BPHS 66: from eight reference points each sign gets 0 to 8 points for each planet; 4 or more means the planet passes there with support, 3 or fewer with thin support). By our convention a slow planet is obstructed only by another slow planet, since a fast planet passes in days. " + DAYLIFE_SRC });
        if (T.eclipses.length) bl.push({ t: "p", x: "Eclipses that touch your birth planets: " + T.eclipses.map(e => e.date + " (" + e.kind + ", on " + e.touches_natal.join(", ") + ")").join("; ") + ". If you like, pick a quieter day near these dates for big decisions; this is optional." });
      }
      // area by area, month by month
      const grid = [], sums = AREAS.map(() => 0), tones = AREAS.map(() => []);
      const MS = MONTHS.slice(m0 - 1);
      for (let m = m0; m <= 12; m++) { const ts = midTs(Y, m), cells = [toneOf(gochar(ts, moonS, FAST).score)];
        AREAS.forEach((a, i) => { const sc = areaScore(ts, a); sums[i] += sc; const t = toneOf(sc); tones[i].push(t); cells.push(t); }); grid.push({ label: MONTHS[m - 1], cells }); }
      if (V4) { bl.push({ t: "p", x: "Month by month in " + Y + " (the faster planets set the pace of each month):" }); bl.push({ t: "months", items: grid.map(g => ({ label: g.label, tone: g.cells[0] })) }); }
      if (!V4) bl.push({ t: "p", x: "Area by area in " + (m0 > 1 ? "the rest of " : "") + Y + ":" });
      if (!V4) bl.push({ t: "tones", items: AREAS.map((a, i) => { const t = toneOf(sums[i] / MS.length), gm = MS.filter((_, k) => tones[i][k] === "good"), cm = MS.filter((_, k) => tones[i][k] === "care");
        return { label: a.label, tone: t, line: lineOf(a, t), tip: (gm.length ? "Lighter months: " + gm.join(", ") + ". " : "") + (cm.length ? "Go-steady months: " + cm.join(", ") + "." : gm.length ? "" : "No month stands out. Keep a steady pace all year.") }; }) });
      if (!V4) bl.push({ t: "grid", title: "Month by month, area by area", cols: ["All"].concat(AREAS.map(a => a.short)), rows: grid });
      // transits and what they touch
      const segs0 = rows.slice().sort((a, b) => a.from - b.from || GW[b.p] - GW[a.p]), segs = [];
      for (const r of segs0) { const g = segs.find(x => x.p === r.p && x.sign === r.sign && x.good === r.good); if (g) { const last = g.spans[g.spans.length - 1]; if (last[1] === r.from) last[1] = r.to; else g.spans.push([r.from, r.to]); } else segs.push(Object.assign({}, r, { spans: [[r.from, r.to]] })); }
      bl.push({ t: "p", x: "Transits of " + Y + " and what they touch in your life:" });
      bl.push({ t: "cards", items: segs.map(r => ({ h: r.p + " in " + SIGNS[r.sign] + " · " + r.spans.map(sp => fmtDate(sp[0], 1) + " to " + fmtDate(sp[1] - DAY, 1)).join(", "), tone: r.good ? "good" : "care",
        x: "Touches " + place(r.sign).txt + ".\n" + (dayLife(r.p, r.h) ? "Day to day (counted from your Moon sign, its " + ord(r.h) + " house): " + dayLifeG(r.p, r.h, r.vedha, r.relieved) + "\n" : "") + (r.bindus !== null && r.bindus !== undefined ? "Ashtakavarga gives it " + r.bindus + " of 8 points here" + (r.bindus >= 5 ? " (well supported).\n" : r.bindus <= 3 ? " (thin support).\n" : ".\n") : "") + (r.vedha ? "Normally helpful, but " + r.vedha + " blocks it (vedha).\n" : "") + (r.relieved ? "Normally a hard position, but " + r.relieved + " relieves it (vipareeta vedha).\n" : "") +
          (!r.good && r.bindus >= 5 ? "Mixed: a hard position, softened by strong support. Watch gently for: " + T_CARE[r.p].toLowerCase() + " this area." : r.good && r.bindus !== null && r.bindus !== undefined && r.bindus <= 2 ? "Mixed: a good position with thin support. " + T_USE[r.p] + " this area, step by step." : r.good ? "Supportive. " + T_USE[r.p] + " this area." :
          "Go steady. " + (seenCare.has(r.p) ? "Same watch-points as " + r.p + "'s earlier stretch." : (seenCare.add(r.p), "Watch for: " + T_CARE[r.p].toLowerCase() + " this area.")) +
          (V4 ? "" : (() => { const t = RP.text(r.p); if (t) return " For these months: " + t; const fc = Qf.find(f => f.planet === r.p); return fc ? " For these months: keep the steps on the " + r.p + " card (" + fc.id + ")." : ""; })())) })) });

      const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)), good = rows.filter(r => r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from));
      const uniq = arr => arr.filter((r, i, a) => a.findIndex(x => x.p === r.p) === i).slice(0, 3);
      // (the transit cards above already carry each watch-point and use; no second list)
      strainedP = bad.length ? bad[0].p : null; if (V4) yearStrained[Y] = strainedP;
    } else bl.push(lock("time of birth", "the year's reading from your Moon sign, area by area and month by month"));
    if (depth >= 3) {
      const segs = []; for (const M of c.dashas) for (const a of subPeriods(M)) if (a.end > Math.max(y0, inp.past ? 0 : now) && a.start < y1) segs.push([M.lord + " – " + a.lord, fmtDate(Math.max(a.start, y0)), fmtDate(Math.min(a.end, y1) - 1)]);
      bl.push({ t: "table", head: ["Dasha running in " + Y, "From", "To"], rows: segs });
      const m0 = periodAt(c.dashas, (y0 + y1) / 2); if (m0 && !V4) bl.push({ t: "p", x: "Main period of the year: **" + pn(m0.lord) + "**. " + (RP.once(mdTxt(m0.lord)) || "") });
    }
    const ev = skyEvents(y0, y1, ["Jupiter", "Saturn", "Rahu"], ["Mercury", "Jupiter", "Saturn"]).concat(eclipses(y0, y1)).sort((a, b) => a.ms - b.ms);
    const evY = ev.filter(e => inp.past || e.ms >= now - DAY);
    if (evY.length) bl.push({ t: "table", head: ["Sky events in " + Y, "Exact moment, date (IST)"], rows: evY.map(e => [e.text, fmtDate(e.ms, 1)]) });
    bl.push({ t: "cards", items: [{ h: "Personal year number " + py, x: "By numerology, " + Y + " is a year of " + PYEAR_TXT[py] + " for you." },
      strainedP && !V4 ? { h: "Main practice for " + Y + ": " + pn(strainedP), x: (RP.text(strainedP) || "") + " " + (RP.once(PERSONA[strainedP].worship) ? PERSONA[strainedP].worship + "." : "Best day: " + PL_DAY[strainedP] + ".") } : null].filter(Boolean) });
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
      bl.push({ t: "table", head: ["Planet", "Sign now", "Touches", "Tradition says", "Day to day (from your Moon sign)"], rows: all.rows.filter(r => !V4 || !SLOW.includes(r.p)).map(r => [r.p, SIGNS[ts[r.p]], ord(place(ts[r.p]).h) + ": " + place(ts[r.p]).key, r.good ? "supportive" : "go steady", dayLifeG(r.p, houseFrom(ts[r.p], moonS), r.vedha, r.relieved)]) });
      bl.push({ t: "note", kind: "info", x: V4 ? "Jupiter, Saturn, Rahu and Ketu stay in their signs into " + (Y + 1) + ", so they are read once, in the " + (Y + 1) + " chapter, with the source of the day-to-day lines." : DAYLIFE_SRC });
      const days = [], nd = Math.round((m1 - m0) / DAY);
      for (let d = 1; d <= nd; d++) { const t = m0 + (d - 1) * DAY + 12 * 3600000, h = houseFrom(signOf(sidLon("Moon", t)), moonS); const p = ph.find(x => new Date(x.ms + IST).getUTCDate() === d);
        days.push({ d, kind: h === 8 ? "rest" : GOOD.Moon.includes(h) ? "good" : "", mark: p ? (p.text[0] === "P" ? "P" : "A") : "" }); }
      bl.push({ t: "cal", title: "Your Moon days in " + MONTHS_FULL[M - 1], startDow: new Date(m0 + IST).getUTCDay(), days });
      bl.push({ t: "note", kind: "info", x: "Green days: the Moon is in a supportive house from your Moon sign (chandra bala), good for starts and meetings. Dotted days: the Moon is in your 8th house (chandrashtama), better for routine work. P is Purnima and A is Amavasya." });
      const st = all.rows.filter(r => !r.good).sort((a, b) => GW[b.p] - GW[a.p])[0]; practice = st ? st.p : null;
    } else bl.push(lock("time of birth", "this month's themes and your personal Moon-day calendar"));
    if (depth >= 3 && !V4) { const Md = periodAt(c.dashas, mid); if (Md) { const Ad = periodAt(subPeriods(Md), mid), Pd = Ad ? periodAt(subPeriods(Ad), mid) : null;
      bl.push({ t: "kv", rows: [["Mahadasha", pn(Md.lord)], ["Antardasha", Ad ? pn(Ad.lord) + ", until " + fmtDate(Ad.end) : ""], ["Pratyantar", Pd ? pn(Pd.lord) + ", until " + fmtDate(Pd.end) : ""]] });
      if (Pd) bl.push({ t: "p", x: "This month runs under " + Md.lord + " – " + Ad.lord + " – " + Pd.lord + ". The shortest period, " + Pd.lord + ", colours the weeks with " + PL_KEY[Pd.lord] + "." }); } }
    const evF = ev.filter(e => inp.past || e.ms >= now - DAY);       // from today on
    if (evF.length) bl.push({ t: "table", head: ["Sky events " + (evF.length < ev.length ? "from today" : "this month"), "Exact moment, date (IST)"], rows: evF.map(e => [e.text, fmtDate(e.ms, 1)]) });
    if (practice && !V4) { const XBm = (input.problems && input.problems.balance) || {}, t = RP.text(practice), v = XBm[practice] && XBm[practice].action !== "strengthen" ? "" : RP.once(VASTU_TIP[practice]);   // Batch F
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
  // ================= v4 layout (owner, 14 Dec 2026): each fact has one home, nothing repeats in another visual =================
  if (V4) {
    const take = id => { const i = S.findIndex(s => s.id === id); return i < 0 ? null : S.splice(i, 1)[0]; };
    const M = K.mechanism ? K.mechanism.planets : null, ks = K.strength.planets, NODES = ["Rahu", "Ketu"];
    const hk = h => HOUSE_KEY[h - 1].split(",")[0];
    const touchTxt = p => { const pl = P[p], own = c.houses.filter(h => h.lord === p).map(h => h.n).filter(n => n !== pl.house);
      return "sits in your " + ord(pl.house) + " (" + hk(pl.house) + ")" + (own.length ? " and rules your " + joinAnd(own.map(n => ord(n) + " (" + hk(n) + ")")) : ""); };
    const areasOf = p => joinAnd([P[p].house].concat(c.houses.filter(h => h.lord === p && h.n !== P[p].house).map(h => h.n)).map(hk).filter((v, k, x) => x.indexOf(v) === k));
    const old = {}; for (const id of ["snapshot", "identity", "panchang", "janmaphal", "numbers", "basics", "signature", "chart", "placements", "lords", "strength", "yogas", "elements", "life", "nowperiod", "month", "year", "year2", "dasha", "sadesati", "remedies", "astro", "about", "closing"]) old[id] = take(id);
    const NEW = [], put = (id, ch, title, hi, blocks) => NEW.push({ id, scope: "all", title, hi, tier: "A", basis: basisTxt, blocks: blocks.filter(Boolean), ch });
    const blk = (s, t) => s ? s.blocks.filter(b => b.t === t) : [];
    // ---------- v5 deep layer (16 Dec 2026): engine modules of 15-16 Dec via report_pack "v5" (summary windows, birth shanti,
    // KP second check, year-chart months, book remedies, muhurta, astrologer data). One home per fact: a window running now is
    // in Part 2, one opening next year in Part 4, the next one per area in Part 6, the rest in Part 7. Timing only for areas
    // whose client_rule is "gates" (never health, marriage, children, family or mind); every window says tentative.
    const V5 = K.v5 || {}, nY5 = inp.nowY + 1, nowISO = new Date(now).toISOString().slice(0, 10), nYend = nY5 + "-12-31";
    const fmY = s => fmtMonth(Date.parse(String(s).slice(0, 7) + "-15T06:30:00Z"));
    const span5 = (a, b) => { const A = fmY(a), B = fmY(b); return A === B ? A : A.slice(-4) === B.slice(-4) ? A.slice(0, -5) + " to " + B : A + " to " + B; };
    const READW = { good: "supportive", hard: "go steady", mixed: "mixed" }, TRW = { strong: "strong support", usual: "usual support", weakened: "weaker support (obstructed)" }, TONEW = { good: "good", hard: "care", mixed: "mixed" };
    const V5W = (V5.areas || []).filter(a => a.client_rule === "gates").flatMap(a => (a.windows || []).map(w => Object.assign({ a }, w)));
    const winLines = (w, named) => [(named ? w.a.en + ", " : "") + w.md + " – " + w.ad + ", " + span5(w.start, w.end) + ", " + READW[w.reading] + " (tentative).",
      w.transit_rating ? "Slow planets: " + TRW[w.transit_rating] + "." : null,
      w.stretch ? "Strongest stretch: " + w.stretch.lord + ", " + span5(w.stretch.start, w.stretch.end) + "." : null,
      w.agree ? "Timing systems agreeing: " + w.agree.count + " of " + w.agree.of + "." : null].filter(Boolean);
    const winCards = ws => ({ t: "cards", items: ws.map(w => ({ h: w.a.en + (w.a.hi ? " (" + w.a.hi + ")" : ""), tag: "", tone: TONEW[w.reading] || "", x: winLines(w).join("\n") })) });
    const W_NOW = V5W.filter(w => w.start <= nowISO && w.end > nowISO), W_YEAR = V5W.filter(w => w.start > nowISO && w.start <= nYend), W_LATER = V5W.filter(w => w.start > nYend).sort((x, y) => x.start < y.start ? -1 : 1);
    const shown5 = new Set();
    const LOADW = l => l === "lighter" ? "so a lighter stretch" : "so a slower stretch that asks more patience";
    const ssLines = (rows, kind) => (rows || []).flatMap(r => r.phases.map(ph => { const inner = (ph.phase.match(/\(([^)]*)\)/) || [])[1] || ph.phase, head = ph.phase.replace(/\s*\(.*$/, ""); return (kind === "dhaiya" ? "Dhaiya" : "Sade Sati " + head) + " (" + inner + ", " + ph.sign + "), " + span5(ph.from, ph.to) + " – Saturn has " + ph.saturn_bindus + " of 8 points there, " + LOADW(ph.load) + "."; }));
    const ssSplit = rows => [(rows || []).filter(r => r.from <= nYend.slice(0, 7) && r.to >= nowISO.slice(0, 7)), (rows || []).filter(r => r.from > nYend.slice(0, 7))];

    // ---------- W. WHO YOU ARE ----------
    const sigCards = old.signature ? old.signature.blocks.filter(b => b.t === "cards") : [];
    if (sigCards[0]) sigCards[0].items.forEach(it => { if (/^Lagna in/.test(it.h)) it.h += ", " + c.asc.deg.toFixed(1) + "°"; if (/^Birth star/.test(it.h)) { it.h += ", pada " + P.Moon.pada; it.x += " Its star lord is " + nakOf(P.Moon.lon).lord + "."; } if (/^Sun in/.test(it.h)) it.x += " Vedic astrology uses the sidereal zodiac, so your Vedic Sun sign is often one sign behind the Western one."; });
    put("w_nature", "W", "Your nature", "स्वभाव", sigCards.concat(old.elements ? old.elements.blocks : []));
    if (old.janmaphal) { const sh = inp.profile.preference === "secular" ? [] : (V5.shanti || []).filter(x => !x.sensitive && x.free.length);
      put("w_granth", "W", old.janmaphal.title, old.janmaphal.hi, old.janmaphal.blocks.concat(sh.length ? [{ t: "p", x: "**Birth conditions tradition marks for a simple prayer** (जन्म शांति). They are about the hour of birth, shared by everyone born then, and ask only a little prayer or giving." },
        { t: "cards", items: sh.map(x => ({ h: x.condition + " (" + x.condition_hi + ")", tag: "", tone: "", x: x.free.join("\n") })) }] : [])); }
    // what two or more classical books agree on for this chart (engine/classical_match.py, batch 1, 15 Dec 2026)
    if (K.classical && K.classical.client && !K.classical.client.length) put("w_books", "W", "What the classical books agree on", "ग्रंथों की सहमति", [{ t: "p", x: "For your chart no trait is given by two or more classical books strongly enough, after weighing each planet's strength, to print here. Your planet cards below carry the readings." }]);
    if (K.classical && K.classical.client && K.classical.client.length) { const CL = K.classical, TH = { nature: "Nature", mind: "Mind", speech: "Speech", money: "Money", work: "Work", status: "Standing", learning: "Learning", home: "Home", travel: "Travel", spirit: "Faith", friends: "People" };
      put("w_books", "W", "What the classical books agree on", "ग्रंथों की सहमति", [
        { t: "p", x: "These lines come from the classical Jyotish books, matched to where your planets sit. A line is shown only when at least two books say it for your chart, after weighing each planet's strength, and only when it is more marked in your chart than in most charts." },
        { t: "table", head: ["Part of life", "What the books say", "Books agreeing"], rows: CL.client.map(l => [TH[l.theme] || l.theme, (l.tone === "-" ? "Watch-point: " : "") + l.en, String(l.books.length) + " (" + l.refs.join(" · ") + ")"]) },
        { t: "note", kind: "info", x: "Each line is a tendency the texts describe, not a verdict. Health, looks, marriage, children and family lines are not printed here." + (CL.lagna_used ? "" : " Your birth time is not exact enough for the lagna, so only lines that do not need it are used.") + (CL.nav_used === false ? " Your birth time is not exact enough for the navamsa, so navamsa lines are left out." : "") }]); }
    // every coded book rule run on this chart and weighed; the other reading is kept as a fallback (17 Dec 2026)
    if (K.coded && K.coded.client && K.coded.client.length) { const CD = K.coded.client.filter(l => !(l.axis === "faith" && inp.profile.preference === "secular"));
      if (CD.length) put("w_weighed", "W", "Where your chart leans, all books weighed", "सभी ग्रंथों का निचोड़", [
        { t: "p", x: "Every rule the engine has read from the classical books was checked against your chart. Where the books disagree, the reading with more weight (stronger book, more books agreeing, a more exact match) comes first, and the other reading is kept below it. A part of life is shown only where your chart leans clearly away from most charts." },
        { t: "cards", items: CD.map(l => ({ h: l.name, tag: (l.schools_agree || []).length >= 2 ? (l.schools_agree.length + " schools agree") : "", tone: l.tone === "+" ? "good" : "care", x: l.en.join("\n") + (l.fallback_en.length ? "\nIf this does not match your life, the other reading is: " + l.fallback_en.join(" ") : "") })) },
        { t: "note", kind: "info", x: "Each line is a tendency the texts describe, not a verdict. Health, looks, marriage, children and family are not read here." }]); }
    // scout-adopted readings (engine/connected.py, 21 Dec 2026): BPHS 24 house-lord verses, Brihat Samhita star class, nakshatra mukha
    { const LO = (K.connected && K.connected.lore) || null;
      if (LO) { const wb = [], HL = (LO.house_lord_verses || []).filter(x => x.lines.length);
        if (HL.length) wb.push({ t: "p", x: "**Your house lords, in Parashara's words** (BPHS 24). For each house, the planet that rules it and the house it sits in, and what the book says of that placement." },
          { t: "table", head: ["Lord of", "Sits in", "What BPHS 24 says"], rows: HL.map(x => [ord(x.lord_of) + " house (" + pn(x.planet) + ")", ord(x.in_house) + " house", x.lines.map(l => l.text.replace(/\.?$/, ".") + (l.when ? " (" + l.when + ")" : "")).join(" ")]) });
        const SC = LO.star_class_work && LO.star_class_work.classes && LO.star_class_work.classes[0];
        if (SC && SC.work) wb.push({ t: "p", x: "**Your birth star's class.** " + LO.birth_star + " is a " + SC.class + " star. " + SC.source + " says such stars suit " + SC.work + "." });
        if (LO.mukha && LO.mukha.use) wb.push({ t: "p", x: "**Which way your birth star faces.** " + LO.birth_star + " is " + LO.mukha.mukha.toLowerCase() + "-facing (" + LO.mukha.mukha + " mukha), which the muhurta texts keep for " + LO.mukha.use + "." });
        if (wb.length) { wb.push({ t: "note", kind: "info", x: "Book readings for your chart, not verdicts. Parts about spouse, health or length of life are held back." }); put("w_parashara", "W", "More from the books: house lords and birth star", "भावेश और जन्म नक्षत्र, ग्रंथों से", wb); } } }
    const kundliB = old.chart ? old.chart.blocks.find(b => b.t === "kundli") : null, posT = old.chart ? old.chart.blocks.find(b => b.t === "table") : null;
    let R4rows = null, R4focus = [];
    const pcards = PL.map(p => {
      const pl = P[p], m = M && M[p], per = PERSONA[p] || {}, fl = chartFaults(c, p, given), k = ks[p], x = [], notes = [];
      if (pl.dignity && pl.dignity !== "neutral sign") notes.push(pl.dignity); if (pl.retro && !NODES.includes(p)) notes.push("retrograde"); if (pl.combust) notes.push("close to the Sun (combust)"); if (pl.vargottama) notes.push("vargottama: same sign in the navamsa");
      const flag = p === K.strength.helper ? " · your strongest helper" : p === K.strength.pressure ? " · your strongest pressure" : p === K.strength.weakest ? " · your weakest planet" : "";
      if (per.metaphor) x.push("Think of " + p + " as " + per.metaphor + ".");
      x.push("In " + SIGNS[pl.sign] + " " + pl.deg.toFixed(1) + "°, " + NAK[pl.nak][0] + " pada " + pl.pada + (notes.length ? " (" + notes.join(", ") + ")" : "") + ". In your " + ord(pl.house) + " house: " + PIH[p][pl.house - 1] + ".");
      K.house_lords.filter(h => h.lord === p).forEach(h => x.push("As lord of your " + ord(h.house) + " house (" + h.area + "): " + h.text));
      if (m) { x.push("Its sight (drishti) falls on your " + joinAnd(m.casts.map(cc => ord(cc.house) + " house" + (cc.planets.length ? " (" + cc.planets.join(", ") + ")" : ""))) + (NODES.includes(p) ? " (5th and 9th sight for Rahu and Ketu is common practice; texts differ)" : "") + ".");
        if (m.received.length) x.push(p + " itself receives the sight of " + joinAnd(m.received.map(r => r.from)) + "."); }
      K.conjunctions.filter(cj => cj.pair[0] === p).forEach(cj => x.push("Together with " + cj.pair[1] + ": " + cj.gist + " (" + cj.verse + ")."));
      if (k) { const why = (k.why || []).filter(w => !/feels uncomfortable|own sign|exalted|navamsa|too close to the Sun|retrograde/.test(w)); x.push("Strength: " + k.word + "; it " + (/^works/.test(k.role) ? "" : "is ") + k.role + "." + (why.length ? " Also: " + why.join("; ") + "." : "")); }
      if (K.lal_kitab && K.lal_kitab.effects && K.lal_kitab.effects[p]) x.push("Lal Kitab reads " + p + " in the " + ord(pl.house) + " house as: " + K.lal_kitab.effects[p] + ".");
      { const CB = K.coded && K.coded.planets && K.coded.planets[p]; if (CB && CB.lines && CB.lines.length) x.push("All books weighed, " + p + " adds: " + CB.lines.map(l => l.en + (l.fallback_en.length ? " (if not, the other reading: " + l.fallback_en.join(" ") + ")" : "")).join(" ")); }
      return { h: pn(p) + " · " + ord(pl.house) + " house" + flag, tag: "", tone: k ? (k.E >= 0.5 ? "good" : k.E <= -0.5 ? "care" : "mixed") : "", x: x.join("\n") }; });
    put("w_planets", "W", "Your nine planets", "नवग्रह", [kundliB, { t: "p", x: "One card per planet holds everything about it: where it sits, which houses it rules, where its sight falls, its strength and what it asks of you. Later chapters only point back here." }, { t: "cards", items: pcards }]);

    const nb4 = old.numbers ? old.numbers.blocks.slice() : [];
    let L0 = null;
    if (inp.date && mul && bhag && typeof loShu === "function") { L0 = loShu(inp.date[2], inp.date[1], inp.date[0], mul, bhag);
      nb4.push({ t: "p", x: "**Lo Shu grid** (your date of birth plus mulank and bhagyank): present " + [1, 2, 3, 4, 5, 6, 7, 8, 9].filter(n => L0.count[n]).map(n => n + (L0.count[n] > 1 ? " (" + L0.count[n] + " times)" : "")).join(", ") + "; missing " + (L0.missing.join(", ") || "none") + "." + (L0.full.length ? " Complete lines: " + L0.full.map(l => l[1]).join("; ") + "." : "") + (L0.empty.length ? " Empty lines: " + L0.empty.map(l => l[1]).join("; ") + "." : "") });
      if (L0.missing.length) nb4.push({ t: "list", items: L0.missing.map(n => n + " missing: the area of " + LOSHU_AREA[n] + " needs conscious practice.") }); }


    // ---------- N. WHERE YOU ARE NOW ----------
    // what the dasha chapters of the books read for the running period (engine/classical_match.py read_period, batch 3)
    if (old.nowperiod) { const CP = K.classical && K.classical.period, nb5 = old.nowperiod.blocks.slice();
      const CPL = CP && CP.client ? CP.client.filter(l => !(((inp.profile || {}).preference === "secular") && l.theme === "spirit")) : [];
      if (CPL.length && md && CP.md === md.lord) nb5.push({ t: "p", x: "**What the books read for this period (" + pn(CP.md) + (CP.ad && ad && CP.ad === ad.lord ? " main period, " + pn(CP.ad) + " sub-period" : " main period") + ").** These come from the dasha chapters of the classical books, matched to where these planets sit in your chart and weighed by their strength. They describe the period as a whole, not a date." },
        { t: "list", items: CPL.map(l => (l.tone === "-" ? "Watch-point: " : "") + l.en + " (" + l.refs.join(" · ") + ")") });
      if (K.coded && K.coded.periods && K.coded.periods.length) { let prev = new Set(); const shown = new Set((CPL.length && md && CP.md === md.lord) ? CPL.map(l => l.en) : []); const rows = K.coded.periods.map(r => { const ls = r.lines.map(l => l.en).filter(x => !shown.has(x)), fresh = ls.filter(x => !prev.has(x)); prev = new Set(ls);
          const SD = K.story && K.story.dates ? K.story.dates.find(d => d.start === r.start) : null;
          return [pn(r.md) + " / " + pn(r.ad), fmtDate(Date.parse(r.start)) + " to " + fmtDate(Date.parse(r.end)), SD ? SD.en : "", ls.length ? (fresh.length ? fresh.join(" ") : "The same lean as the row above continues.") : "No clear lean; the books are even here."]; });
        nb5.push({ t: "p", x: "**Sub-periods ahead** (आगे की अंतर्दशाएँ). Each one changes on the date shown. The third column says which parts of your chart its planet is tied to; the last column is where all the books lean, read against all 81 period pairs of your chart. Tendencies for preparation, not dated promises." }, { t: "table", head: ["Period", "Dates", "Its planet is tied to", "Where the books lean"], rows: rows }); }
      if (W_NOW.length) nb5.push({ t: "p", x: "**Tentative windows running now** (अभी की संभावित अवधि). The full chart model marks these periods for work, money, home and growth. They are for preparation, never dated predictions." }, winCards(W_NOW));
      { const [ssNow] = ssSplit(V5.sade_sati), [dhNow] = ssSplit(V5.dhaiya), run = ssLines(ssNow.filter(r => r.running_now), "ss").concat(ssLines(dhNow.filter(r => r.running_now), "dhaiya"));
        if (run.length) nb5.push({ t: "list", items: run }); }
      put("n_period", "N", old.nowperiod.title, old.nowperiod.hi, nb5); }
    // the client's own story read against the chart (engine/life_story.py, 17 Dec 2026)
    if (K.story && !K.story.error) { const ST = K.story, sb = [];
      if (ST.past && ST.past.length) sb.push({ t: "p", x: "**What has happened, read from your chart.** The events you shared, each checked against what was running in your chart then and the rules for that kind of work." },
        { t: "cards", items: ST.past.map(e => ({ h: e.event.split("|").map(x => x.trim()).filter(Boolean).join(" · "), tag: e.period ? pn(e.period.split("–")[0]) + " / " + pn(e.period.split("–")[1] || "") : "", tone: e.explained ? "care" : "", x: e.explained ? e.why.map(w => w.charAt(0).toUpperCase() + w.slice(1) + ".").join("\n") : "The chart rules do not explain this one on their own; timing or outside factors may have played the larger part." })) });
      if (ST.jobs && ST.jobs.pick && ST.jobs.pick.length) sb.push({ t: "p", x: "**Roles to look for now.** These are the lines of work your chart rates best, turned into roles" + (ST.jobs.salaried_first ? " as a salaried person, since salaried or retainer work suits this period better than your own risk." : ".") },
        { t: "list", items: ST.jobs.pick.map(j => j.line + (j.roles.length ? ": " + j.roles.join("; ") : "") + ".") });
      if (ST.jobs && ST.jobs.current && ST.jobs.current.length) sb.push({ t: "p", x: "**The work you already do.** " + ST.jobs.current.map(j => j.line + ": your chart rates it " + j.verdict + " (" + j.planets.join(", ") + ")").join("; ") + "." });
      if (ST.who) sb.push({ t: "p", x: "**Who tends to open the door, and how.** Tradition reads the person behind your next break as " + ST.who.who + ", because " + ST.who.why_who + ". It tends to come through " + ST.who.channel + " (" + ST.who.why_channel + ")" + (ST.who.sideways ? ", or sideways through " + ST.who.sideways + " (" + ST.who.why_sideways + ")" : "") + ". So let a few such people know what you are looking for." });
      if (sb.length) { sb.push({ t: "note", kind: "info", x: "Read from the chart's rules as tradition does; guidance, not a guarantee. Dates for each sub-period are in the table above." }); put("n_story", "N", "Your story, read from your chart", "आपकी कहानी, कुंडली से", sb); } }
    if (old.month) { const mb = old.month.blocks.filter(b => b.t !== "callout"); put("n_month", "N", old.month.title.replace(/^This month: /, "This month, "), old.month.hi, mb); }

    // ---------- P. HOW THE YEAR GONE BY WENT ----------
    const PY = inp.nowY, nY = PY + 1; let leaveB = [];
    if (inp.nowM >= 10 && refs) {
      const [y0, y1] = yearSpan(PY), rows = slowRows(y0, y1), yt = baseTone(PY), bl = [];
      bl.push({ t: "callout", x: PY + " as a whole: a " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + " year by the classical transit rules from your Moon sign. Use this chapter to check the chart against what you lived." });
      const seg = []; for (const r of rows.slice().sort((a, b) => a.from - b.from)) { const g = seg.find(z => z.p === r.p && z.sign === r.sign); if (g) g.to = Math.max(g.to, r.to); else seg.push(Object.assign({}, r)); }
      const nxtRows = slowRows(y1, yearSpan(nY)[1]);
      bl.push({ t: "list", items: seg.map(r => { const cont = r.to >= y1 - DAY || nxtRows.some(z => z.p === r.p && z.sign === r.sign); return fmtMonth(r.from) + " to " + (cont ? "the end of " + PY : fmtMonth(r.to)) + ": " + r.p + " in " + SIGNS[r.sign] + ", your " + ord(r.hl) + " house (" + hk(r.hl) + "). " +
        (cont ? (r.good ? "A supportive position" : r.bindus >= 5 ? "A hard position, softened by strong support" : "A go-steady position") + " for you. It stays into " + nY + "; its day-to-day effect is described there." : (dayLife(r.p, r.h) ? "Day to day: " + dayLifeG(r.p, r.h, r.vedha, r.relieved) : "")); }) });
      const pds = []; for (const Mx of c.dashas) for (const a of subPeriods(Mx)) if (a.end > y0 && a.start < y1) for (const q of subPeriods(a)) if (q.end > y0 && q.start < y1) pds.push([Mx.lord + " – " + a.lord + " – " + q.lord, fmtDate(Math.max(q.start, y0)), fmtDate(Math.min(q.end, y1) - 1), areasOf(q.lord)]);
      bl.push({ t: "table", head: ["Periods in " + PY, "From", "To", "Areas it switches on"], rows: pds });
      // owner, 15 Dec 2026: 2026 explained area by area
      const HA = { 10: "work", 2: "money", 11: "money", 7: "love", 4: "family", 5: "family", 9: "growth", 6: "health", 12: "growth" };
      const lab = r => r.good ? (r.bindus !== null && r.bindus !== undefined && r.bindus <= 2 ? "mixed" : "supportive") : (r.bindus >= 5 ? "mixed" : "go steady");
      const pAreas = AREAS.map(a => { const hs = Object.keys(HA).filter(h => HA[h] === a.id).map(Number), mts = [];
        for (let m = 1; m <= 12; m++) mts.push(toneOf(areaScore(midTs(PY, m), a)));
        const t = toneOf(mts.reduce((x, y) => x + ({ good: 1, mixed: 0, care: -1 }[y]), 0) / 12 * 2), g = MONTHS.filter((_, k) => mts[k] === "good"), cc = MONTHS.filter((_, k) => mts[k] === "care");
        const tr = seg.filter(r => hs.includes(r.hl)).map(r => r.p + " in " + SIGNS[r.sign] + " (" + (fmtMonth(r.from) === fmtMonth(Math.min(r.to, y1) - DAY) ? "from " + fmtMonth(r.from) : fmtMonth(r.from) + " to " + fmtMonth(Math.min(r.to, y1) - DAY)) + "), your " + ord(r.hl) + " house: " + lab(r));
        const pdA = pds.filter(row => { const q = row[0].split(" – ").pop(); return [P[q].house].concat(c.houses.filter(h => h.lord === q).map(h => h.n)).some(h => hs.includes(h)); }).map(row => row[0].split(" – ").pop() + " (" + row[1].replace(/ \d{4}$/, "") + " to " + row[2].replace(/ \d{4}$/, "") + ")");
        return { label: a.label, tone: t, line: (tr.length ? "**What the slow planets did here:**\n" + tr.join("\n") : "**What the slow planets did here:** none of them stood in this area's houses; the pace came from the faster planets.") + (pdA.length ? "\n**Your short periods that switched it on:** " + joinAnd(pdA) + "." : ""),
          tip: "**What " + PY + " asked of you here:** " + lineOf(a, t) + (g.length ? "\nLighter months: " + g.join(", ") + "." : "") + (cc.length ? "\nHeavier months: " + cc.join(", ") + "." : "") }; });
      bl.push({ t: "p", x: "**" + PY + ", area by area.** For each part of life: what the slow planets did in its houses, which of your short periods switched it on, and what the year asked of you. Check each against what you lived." }, { t: "tones", items: pAreas });
      const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)).filter((r, i, a) => a.findIndex(z => z.p === r.p) === i);
      leaveB = bad.map(r => T_LEAVE[r.p] + " " + place(r.sign).key + ".");
      put("p_past", "P", "How " + PY + " went", PY + " कैसा रहा", bl);
    }

    // ---------- T. NEXT YEAR IN SHORT / Y. NEXT YEAR IN DETAIL ----------
    const yS = old.year2 || old.year;
    if (yS && refs) {
      const Y = +yS.title.match(/\d{4}/)[0], [y0, y1] = yearSpan(Y), rows = slowRows(y0, y1), yt = baseTone(Y), mt = [];
      for (let m = 1; m <= 12; m++) mt.push(toneOf(gochar(midTs(Y, m), moonS, FAST).score));
      const gm = MONTHS.filter((_, i) => mt[i] === "good"), cm = MONTHS.filter((_, i) => mt[i] === "care");
      const sums = AREAS.map(a => { let t = 0; for (let m = 1; m <= 12; m++) t += areaScore(midTs(Y, m), a); return t / 12; });
      const bi = sums.indexOf(Math.max(...sums)), wi = sums.indexOf(Math.min(...sums));
      const ads = []; for (const Mx of c.dashas) for (const a of subPeriods(Mx)) if (a.end > y0 && a.start < y1) ads.push(Mx.lord + " – " + a.lord + (a.start > y0 ? " from " + fmtDate(a.start) : " until " + fmtDate(a.end)));
      const ings = skyEvents(y0, y1, ["Jupiter", "Saturn", "Rahu"], []).map(e => { const g = gocharOne(e.p, transitSigns(e.ms + 5 * DAY), moonS); const lab = g.good ? (g.bindus !== null && g.bindus !== undefined && g.bindus <= 2 ? "mixed" : "helpful") : (g.bindus >= 5 ? "mixed" : "go steady"); return fmtDate(e.ms, 1) + ": " + e.p + " enters " + SIGNS[e.sign] + ", your " + ord(houseFrom(e.sign, c.asc.sign)) + " house (" + hk(houseFrom(e.sign, c.asc.sign)) + "): " + lab + "."; });
      const yrs = K.years.filter(v => +v.from.slice(0, 4) === Y || +v.from.slice(0, 4) === Y - 1).map(v => "From " + fmtDate(Date.parse(v.from + ":00+05:30")) + " your year chart puts the muntha in its " + ord(v.muntha_house) + " house (" + v.muntha_area + "): " + ({ "effort/caution year": "care", "growth year": "growth", "mixed year": "mixed" }[v.muntha_reading] || v.muntha_reading) + ".");
      const py = reduce9(String(inp.date[2]) + inp.date[1] + Y);
      // owner, 15 Dec 2026: the takeaways come after the detail, as a crisp summary
      const atab = AREAS.map((a, i) => { const ms = []; for (let m = 1; m <= 12; m++) ms.push(toneOf(areaScore(midTs(Y, m), a)));
        return [a.label, { good: "Supportive", mixed: "Mixed", care: "Go steady" }[toneOf(sums[i])], MONTHS.filter((_, k) => ms[k] === "good").join(", ") || "-", MONTHS.filter((_, k) => ms[k] === "care").join(", ") || "-"]; });
      const segT = rows.filter((r, i, arr) => arr.findIndex(z => z.p === r.p && z.sign === r.sign) === i);
      const useL = segT.filter(r => r.good).map(r => T_USE[r.p] + " " + hk(r.hl) + " (" + r.p + " in your " + ord(r.hl) + ").");
      const careL = segT.filter(r => !r.good).map(r => T_CARE[r.p] + " " + hk(r.hl) + " (" + r.p + " in your " + ord(r.hl) + ").");
      put("t_short", "T", Y + ": the takeaways", Y + " का सार", [
        { t: "callout", x: "**" + Y + " overall: " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + ".**" + (gm.length ? "\nBest months to push: " + gm.join(", ") + "." : "") + (cm.length ? "\nMonths to go steady: " + cm.join(", ") + "." : "") + "\nStrongest area: " + AREAS[bi].label.toLowerCase() + ". Needs most care: " + AREAS[wi].label.toLowerCase() + "." },
        { t: "table", head: ["Area", "Tone", "Lighter months", "Go-steady months"], rows: atab },
        useL.length ? { t: "p", x: "**Do in " + Y + ":**\n" + useL.join("\n") } : null,
        careL.length ? { t: "p", x: "**Avoid in " + Y + ":**\n" + careL.join("\n") } : null,
        { t: "p", x: "**Your periods:** " + ads.join("; then ") + ".\nEvery dated change, with what to do, is in the preparation guide under Remedies." },
        { t: "p", x: "**Numbers:** personal year " + py + " (" + PYEAR_TXT[py] + ")." + (yearStrained[Y] ? "\n**Planet that presses most:** " + yearStrained[Y] + "; its steps are in Remedies." : "") }]);
      // the detail chapter without the numerology card (said in short) 
      const y5 = [], mi = yS.blocks.findIndex(b => b.t === "months");
      if (V5.masa && V5.masa.length && Y === nY5) y5.push({ t: "p", x: "**Your year-chart months in " + Y + "** (मासिक वर्षफल). Each solar month after your birthday gets its own chart; the year's focus point moves through its houses." },
        { t: "table", head: ["Month chart from", "Focus point falls in", "Reading there"], rows: V5.masa.map(m => [fmtDate(Date.parse(m.entry + ":00+05:30"), 1), ord(m.muntha_house) + " house (" + m.area + ")", m.reading === "growth" ? "growth" : "effort and care"]) });
      if (Y === nY5 && W_YEAR.length) y5.push({ t: "p", x: "**Tentative windows that open in " + Y + "** (संभावित अवधि). For work, money, home and growth only; for preparation, never dated predictions." }, winCards(W_YEAR));
      { const [ssY] = ssSplit(V5.sade_sati), [dhY] = ssSplit(V5.dhaiya), L5 = ssLines(ssY.filter(r => !r.running_now), "ss").concat(ssLines(dhY.filter(r => !r.running_now), "dhaiya"));
        if (Y === nY5 && L5.length) y5.push({ t: "p", x: "**Saturn's stretches around your Moon sign that touch " + Y + "** (साढ़ेसाती और ढैय्या). Saturn's own points in each sign (0 to 8) set how the stretch feels." }, { t: "list", items: L5 }); }
      put("y_detail", "Y", Y + " in detail", Y + " वार्षिक फल", (mi >= 0 ? yS.blocks.slice(0, mi + 1).concat(y5, yS.blocks.slice(mi + 1)) : yS.blocks.concat(y5)).filter(b => !(b.t === "cards" && b.items.length === 1 && /^Personal year/.test(b.items[0].h)) && !(b.t === "table" && /^Dasha running/.test(b.head[0]))).map(b => b.t === "table" && /^Sky events/.test(b.head[0]) ? Object.assign({}, b, { head: ["Other sky events in " + Y, b.head[1]], rows: b.rows.filter(r => !/ enters /.test(r[0])) }) : b));

      // ---------- A. AREA BY AREA ----------
      const H2A = { 10: "work", 2: "money", 11: "money", 7: "love", 4: "family", 5: "family", 9: "growth", 6: "health", 12: "growth" };
      const PH = { work: ["career_job", "business_loss"], money: ["money_debt"], love: ["marriage_delay"], family: ["property_home", "children"], health: ["health"], growth: ["foreign_travel", "education", "mental_peace"] };
      const RD = { quiet: "quiet", "strong hard period": "a hard period", "strong good period": "a strong good period", "active, mixed": "active and mixed" };
      const extra = { work: K.work.d9_shaky ? null : "Work direction (Phaladeepika 5): your 10th lord's navamsa points to " + K.work.direction + " (through " + K.work.via + "); your 4th and 5th lords point to studies in " + K.work.study + ".",
        family: "Children: your 5th house is " + K.children.fifth_sign + ", its lord " + K.children.fifth_lord + " sits in your " + ord(K.children.lord_in) + ". Jupiter, the significator of children, is " + K.children.jupiter + "." + (K.children.putrakaraka ? " Jaimini's child indicator is " + K.children.putrakaraka + "." : "") + " " + K.children.care,
        love: "Venus, the significator of marriage, is " + K.marriage.venus.word + ". " + (K.marriage.manglik ? K.marriage.manglik_note : "") };
      const items = AREAS.map((a, i) => {
        const nat = (lifeItems || []).filter(li => H2A[li.house] === a.id), mts = [];
        for (let m = 1; m <= 12; m++) mts.push(toneOf(areaScore(midTs(Y, m), a)));
        const t = toneOf(sums[i]), g = MONTHS.filter((_, k) => mts[k] === "good"), cc = MONTHS.filter((_, k) => mts[k] === "care");
        const ph = (PH[a.id] || []).map(k => K.phases && K.phases[k]).filter(Boolean).map(z => "For " + z.name.replace(/^foreign$/, "foreign links") + " matters, the period now is " + RD[z.now.reading] + (z.next_good ? ", and the next strong window is " + z.next_good.md + " – " + z.next_good.ad + " (" + fmtMonth(Date.parse(z.next_good.start)) + " to " + fmtMonth(Date.parse(z.next_good.end)) + ")" : ", with no strong peak in the coming periods") + ".");
        const natTone = nat.length ? (nat.some(n => n.tone === "care") ? "care" : nat.every(n => n.tone === "good") ? "good" : "mixed") : t;
        const natTxt = nat.map(n => { const H = c.houses[n.house - 1], hl = K.house_lords.find(z => z.house === n.house), dp = input.lifeTones && input.lifeTones[String(n.house)];
          return n.label + " (" + ord(n.house) + " house, " + SIGNS[H.sign] + ", its lord " + H.lord + " in your " + ord(P[H.lord].house) + (hl && hl.strength_rank <= 3 ? "; one of your three strongest houses" : hl && hl.strength_rank >= 10 ? "; one of your three weakest houses" : "") + "): " +
            (dp && dp.mode === "scored" ? "helped by " + dp.helps + "; watch " + dp.presses + " (how sure: " + dp.confidence + ")." : dp ? "read for care only, never judged from the chart." : TONE_WORD[n.tone].toLowerCase() + "."); });
        return { label: a.label, tone: natTone, line: "**Birth chart, for life:**\n" + natTxt.join("\n") + (extra[a.id] ? "\n" + extra[a.id] : ""),
          tip: "**In " + Y + ":** " + TONE_WORD[t].toLowerCase() + ". " + lineOf(a, t) + (g.length ? "\nLighter months: " + g.join(", ") + "." : "") + (cc.length ? "\nGo-steady months: " + cc.join(", ") + "." : "") + (ph.length ? "\n**Dasha view:** " + ph.join(" ") : "") + "\n**What helps:** " + nat.map(n => n.tip.replace(/^What helps: /, "").replace(/\.$/, "")).join("; ") + "." };
      });
      AREAS.forEach((a, i) => { const add = [];
        for (const ar of (V5.areas || []).filter(z => z.area === a.id && z.client_rule === "gates")) { const w = W_LATER.find(z => z.a === ar); if (w) { shown5.add(w); add.push(winLines(w, true)[0] + (w.agree ? " Systems agreeing: " + w.agree.count + " of " + w.agree.of + "." : "")); } }
        if (add.length) items[i].tip += "\n**Next tentative window after " + Y + ":**\n" + add.join("\n");
        const kp = Object.values(V5.kp || {}).filter(k => k.area === a.id && k.windows.length).map(k => { const w = k.windows[0]; return "A second method marks " + k.what + " in " + w.dasha + " – " + w.bhukti + " – " + w.antara[0] + ", " + span5(w.start, w.end) + " (tentative)."; });
        if (kp.length) items[i].tip += "\n**Second check:**\n" + kp.join("\n"); });
      put("a_areas", "A", "Area by area", "जीवन के क्षेत्र", [{ t: "tones", items }, { t: "note", kind: "info", x: "Each card: the label and the first part show what your birth chart promises for life; then " + Y + " month by month; then what your dasha periods say. The planets named here are described on their cards in Who you are. Health is read for care only, never judged from the chart. It is not medical advice." }]);
    }

    // ---------- L. LIFE BEYOND NEXT YEAR ----------
    { const bl = [], endY = localToUTC(nY + 1, 1, 1, 0, 0, 5.5);
      const tl = c.dashas.filter(x => x.end > now && age(x.start) < 100).map(x => ({ lord: x.lord, start: Math.max(x.start, c.birthMs), end: x.end, now: md === x, label: fmtMonth(Math.max(x.start, c.birthMs)) + " to " + fmtMonth(x.end), age: age(Math.max(x.start, c.birthMs)) + " to " + age(x.end) }));
      if (md) bl.push({ t: "table", head: ["Rest of " + md.lord + " mahadasha", "From", "To", "Areas it switches on"], rows: ads.filter(a => a.end > endY).map(a => [md.lord + " – " + a.lord, fmtDate(a.start), fmtDate(a.end), areasOf(a.lord)]) });
      const fut = c.dashas.filter(x => x.start > now && age(x.start) < 100);
      bl.push({ t: "cards", items: fut.map(x => { const hs = [P[x.lord].house].concat(c.houses.filter(h => h.lord === x.lord).map(h => h.n));
        return { h: pn(x.lord) + " mahadasha, " + fmtMonth(x.start) + " to " + fmtMonth(x.end) + " (age " + age(x.start) + " to " + age(x.end) + ")", tone: ks[x.lord] ? (ks[x.lord].E >= 0.5 ? "good" : ks[x.lord].E <= -0.5 ? "care" : "mixed") : "", x: mdTxt(x.lord) + " " + x.lord + " " + touchTxt(x.lord) + (ks[x.lord] ? "; it is " + ks[x.lord].word + " and " + ks[x.lord].role : "") + "." + ([md && md.lord, ad && ad.lord].includes(x.lord) ? " Its day-to-day feel is the one described for " + x.lord + " in Where you are now, at full length." : " Day to day: " + periodLife(hs) + ".") }; }) });
      if (old.sadesati) bl.push(...old.sadesati.blocks);
      { const ssL = ssLines(ssSplit(V5.sade_sati)[1], "ss").concat(ssLines(ssSplit(V5.dhaiya)[1], "dhaiya"));
        if (ssL.length) bl.push({ t: "p", x: "**How each later Saturn stretch feels** (शनि का भार). Saturn's own points in each sign (0 to 8): 5 or more make a stretch lighter, 3 or fewer slower." }, { t: "list", items: ssL }); }
      { const rest = W_LATER.filter(w => !shown5.has(w)).slice(0, 16);
        if (rest.length) bl.push({ t: "p", x: "**More tentative windows after " + nY + "** (आगे की संभावित अवधि). From the full chart model, for work, money, home and growth; the first one for each area is on its card in Area by area." },
          { t: "table", head: ["Area", "Period and reading", "Within it", "Systems agreeing"], rows: rest.map(w => [w.a.en, w.md + " – " + w.ad + ", " + span5(w.start, w.end) + ", " + READW[w.reading], [w.transit_rating ? "slow planets: " + TRW[w.transit_rating] : "", w.stretch ? "strongest stretch " + w.stretch.lord + ", " + span5(w.stretch.start, w.stretch.end) : ""].filter(Boolean).join("; ") || "-", w.agree ? w.agree.count + " of " + w.agree.of : "-"]) }); }
      if (K.lal_kitab && K.lal_kitab.dasha_now) bl.push({ t: "p", x: "Lal Kitab's own cycle is in " + K.lal_kitab.dasha_now.lord + "'s years until " + fmtDate(Date.parse(K.lal_kitab.dasha_now.end)) + "." });
      bl.push({ t: "note", kind: "info", x: "Dasha is counted from the Moon's exact position at birth. A birth time that is 4 minutes off moves these dates by about two to three weeks." });
      put("l_beyond", "L", "Life beyond " + nY, nY + " के बाद", bl); }

    // ---------- R. REMEDIES BY KIND ----------
    { const R2 = makePicker(c, given), XB = (input.problems && input.problems.balance) || {};
      const sw2 = input.problems && input.problems.start_with, pu = sw2 && sw2.profile || {}, secular = pu.preference === "secular" || inp.profile.preference === "secular";
      const ypd = ad ? periodAt(subPeriods(ad), now) : null;
      const why = {}; [[md && md.lord, "your mahadasha lord"], [ad && ad.lord, "your sub-period lord"], [K.strength.pressure, "the planet that presses hardest on your birth chart"], [yearStrained[nY], "the planet whose transit presses most in " + nY], [MULANK_PLANET[mul], "your mulank planet"], [K.strength.weakest, "your weakest planet"], [SIGN_LORD[c.asc.sign], "your lagna lord"]].forEach(([p, w]) => { if (p) (why[p] = why[p] || []).push(w); });
      const orderAll = [md && md.lord, ad && ad.lord, K.strength.pressure, yearStrained[nY], MULANK_PLANET[mul], K.strength.weakest, SIGN_LORD[c.asc.sign]].filter((p, i, a) => p && a.indexOf(p) === i);
      const order = orderAll.filter(p => chartFaults(c, p, given).length);   // fault-based steps only where the chart has a fault
      const CAT = { giving: "daan", mind: "mindset", home: "home" }, rows = { pooja: [], daan: [], behaviour: [], mindset: [], home: [], family: [] };
      const forS = p => p + ": " + areasOf(p);
      const VT = p => XB[p] && ((XB[p].excess && XB[p].excess.length) || XB[p].action !== "strengthen") ? "Keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];
      const vastuP = new Set(); orderAll.forEach(p => { const v = VT(p); if (v) { R2.once(v); vastuP.add(p); rows.home.push(["Vastu, " + DIRECTION[p] + " (" + p + "'s direction): " + v, forS(p)]); } });
      const firstT = firstStep.toLowerCase().replace(/\W+/g, " ").trim();
      for (const p of order) { const per = PERSONA[p];
        for (const [t, fact] of chartFaults(c, p, given)) { const F = per.faults[t]; if (!F) continue;
          for (const [ax, tx] of Object.entries(F.remedies)) { if ((ax === "home" && vastuP.has(p)) || !R2.once(tx)) continue; const first = tx.toLowerCase().replace(/\W+/g, " ").trim() === firstT; rows[CAT[ax] || "behaviour"][first ? "unshift" : "push"]([(first ? "★ " : "") + cap1(tx) + ".", forS(p)]); }
          if (R2.once(F.your_part)) rows.mindset.unshift([cap1(F.your_part) + ".", forS(p)]); } }
      order.concat(orderAll.filter(p => !order.includes(p))).filter(p => !(XB[p] && XB[p].prayer_ok === false)).slice(0, 2).forEach(p => { if (!secular && PERSONA[p].worship && R2.once(PERSONA[p].worship)) rows.pooja.push([PERSONA[p].worship + ".", forS(p)]); });
      orderAll.forEach(p => rows.family.push(["Keep the bond with " + LK_REL[p] + " warm (Lal Kitab ties them to " + p + ").", forS(p)]));
      if (K.lal_kitab_rin && K.lal_kitab_rin.length && !secular) Object.values(K.lal_kitab_rin.reduce((m, r) => { const k = r.remedy; if (m[k]) { m[k].rin += ", " + r.rin; m[k].planets = [...new Set(m[k].planets.concat(r.planets))]; } else m[k] = Object.assign({}, r); return m; }, {})).forEach(r => rows.family.push([cap1(r.remedy.replace(/^family remedy: /, "").replace(/equal small contribution/, "a small, voluntary, equal contribution")) + ". Nobody should be pressed to give.", "Lal Kitab " + r.rin + " (" + r.planets.join(", ") + ")"]));
      if (K.lal_kitab && K.lal_kitab.sleeping_houses.length) K.lal_kitab.sleeping_houses.forEach(z => rows.family.push(["Wake your sleeping " + ord(z.house) + " house (" + hk(z.house) + ") with a step of " + z.awaken_with + ": " + (FREE_REMEDY[z.awaken_with] || "").replace(/\.?$/, ".") , "Lal Kitab: your " + ord(z.house) + " house"]));
      if (K.trees && !secular) rows.family.push(["Plant or adopt a " + K.trees.birth_star_tree + " (your birth-star tree) and water it regularly. " + cap1(K.trees.safety) + ".", "Birth star"]);
      if (L0) L0.missing.forEach(n => { if (LOSHU_HABIT[n] && R2.once(LOSHU_HABIT[n])) rows.behaviour.push([cap1(LOSHU_HABIT[n]) + " (fills the missing " + n + ")", "Lo Shu"]); });
      // v5: free steps from the books for the plan's planets (daan only where the engine's balance allows it); a prayer step only
      // for a planet that already has the plan's prayer, so the plan keeps two prayers; each step once (R2.once)
      if (V5.book_remedies && V5.book_remedies.planets) { const BR = V5.book_remedies, PRAY = /worship|mantra|recite|hymn|stotra|prayer|pray|chant|puja|meditate|\bom\b|offer/i,
        SKIP = /skull|consort|one-meal|\bvow\b|\bobserve\b|choti|in-laws|\bkeep the \w+ rule\b/i, prayP = new Set(rows.pooja.map(r => String(r[1]).split(":")[0]));
        const addB = (p, x) => { const t = cap1(String(x.en).replace(/\s+/g, " ").trim()).replace(/\.?$/, "."); if (t.length > 120 || SKIP.test(t)) return false;
          const k = x.daan ? "daan" : PRAY.test(t) ? "pooja" : "behaviour";
          if (k === "pooja" && (secular || !prayP.has(p) || (XB[p] && XB[p].prayer_ok === false))) return false;
          if (k === "daan" && secular) return false;
          if (!R2.once(t)) return false;
          if (k === "pooja") { const row = rows.pooja.find(r => String(r[1]).split(":")[0] === p); if (!row) return false;   // same planet: an alternative, not a new step (plan stays at two prayers)
            row[0] = String(row[0]).replace(/\.?$/, ".") + " Or: " + t.charAt(0).toLowerCase() + t.slice(1); return true; }
          rows[k].push([t, forS(p)]); return true; };
        orderAll.forEach(p => { let n = 0, np = 0; for (const x of BR.planets[p] || []) { if (n >= 2) break; const isP = !x.daan && PRAY.test(x.en); if (isP && np >= 1) continue; if (addB(p, x)) { n++; if (isP) np++; } } });
        if (md && orderAll.includes(md.lord)) (BR.period || []).slice(0, 1).forEach(x => addB(md.lord, x)); }
      const head = ["What to do", "Planet: the areas it helps"];
      const left = orderAll.filter(p => PERSONA[p].worship && !rows.pooja.some(r => r[0].startsWith(PERSONA[p].worship)));
      if (left.length && !secular) rows.pooja.push(["Other prayers tradition names, left out to keep your plan to two: " + left.map(p => p + ": " + PERSONA[p].worship).join("; ") + ".", "Optional"]);
      const whenOf = p => p === (md && md.lord) ? "the whole mahadasha, to " + fmtMonth(md.end) : p === (ad && ad.lord) ? "this sub-period, to " + fmtDate(ad.end) : p === yearStrained[nY] ? "through " + nY : "always (birth chart)";
      const focus = { t: "table", head: ["Planet", "Why it is in focus", "When it matters most", "Path: the houses it works through"], rows: orderAll.map(p => [pn(p), why[p].join(", ") + (chartFaults(c, p, given).length ? "" : " (nothing to repair, so only " + (rows.pooja.some(r => String(r[1]).startsWith(p + ":")) ? "prayer, " : "") + "Vastu and family steps)"), whenOf(p), cap1(touchTxt(p))]) };
      const plan = [{ t: "callout", x: (Object.values(rows).some(r => r.some(x => /^★/.test(x[0]))) ? "**Start with the step marked ★.**" : "**Start with:** " + firstStep) + "\nThe plan works on the planets below, and only on them. Each was picked for a reason in your chart, and each works through certain houses of your life: that is its path." }, focus,
        { t: "p", x: "**How to use it.** Take the steps of one kind at a time; a step kept daily for 30 days does more than many steps kept once. If nothing eases in 90 days, Sakshi can reorder the plan with you." }];
      put("r_plan", "R", "Your remedy plan: how it is built", "उपाय योजना", plan);
      const kinds = [];
      const sec4 = [["pooja", "Pooja and prayer"], ["daan", "Daan (giving)"], ["behaviour", "Behaviour and daily habits"], ["mindset", "Mindset"], ["home", "Home and Vastu"], ["family", "Family, Lal Kitab and nature"]];
      for (const [k, t] of sec4) if (rows[k].length) { const nk = rows[k].filter(r => r[1] !== "Optional").length; kinds.push({ t: "h4", x: t, sub: nk + (nk === 1 ? " step" : " steps") }); kinds.push({ t: "table", head, rows: rows[k] }); }
      kinds.push({ t: "list", items: ["Every remedy here is free or costs very little. Never borrow money for a remedy.", "No gemstone, costly puja or yantra is suggested from a report. Those need a personal reading, and are never compulsory.", "A remedy is a support for faith and habit. For health, legal or money problems, also see a doctor, lawyer or CA."] });
      put("r_kinds", "R", "Your steps, by kind", "उपाय के प्रकार", kinds);
      R4rows = rows; R4focus = orderAll;

      // owner, 15 Dec 2026: per planet, what we treat, which steps, which path, how they help, what is left out and why
      const KN2 = { pooja: "Pooja", daan: "Daan", behaviour: "Behaviour", mindset: "Mindset", home: "Home and Vastu", family: "Family" };
      const AXW = { body: "through the body", time: "through how you plan your time", home: "through your home", morning: "through your morning", speech: "through how you speak", money: "through money habits", people: "through people", giving: "through giving", mind: "through the mind", work: "through work" };
      const stepsFor = p => { const out = []; for (const k in rows) for (const r of rows[k]) if (String(r[1]).startsWith(p + ":") || String(r[1]).includes("(" + p + ")") || String(r[1]).includes(p + ")")) out.push([k, r[0]]); return out; };
      const wcards = orderAll.map(p => { const per = PERSONA[p], fl = chartFaults(c, p, given), k = ks[p] || {}, st = stepsFor(p), L = [];
        L.push("**Why it is in your plan:** it is " + joinAnd(why[p]) + ".");
        if (fl.length) L.push("**What we treat:** " + fl.map(([t]) => { const F = per.faults[t]; return F && TERMS[t] ? TERMS[t].name.split(" (")[0].toLowerCase() + " (" + F.effects.join("; ") + ")" : null; }).filter(Boolean).join("; ") + ".");
        else L.push("**What we treat:** nothing is broken in " + p + "; it is in the plan as " + joinAnd(why[p]) + ", so it gets only " + joinAnd([...new Set(st.map(x => KN2[x[0]].replace("Home and Vastu", "Vastu").toLowerCase()))]) + " steps.");
        L.push("**The path:** " + p + " " + touchTxt(p) + ", so its steps reach " + areasOf(p) + ".");
        const short6 = t => { const w = t.replace(/^★ /, "").replace(/^Vastu, [^:]+: /, "").replace(/\.$/, "").split(" "); return "\u201c" + w.slice(0, 6).join(" ").replace(/[,;:]$/, "") + (w.length > 6 ? "\u2026" : "") + "\u201d"; };
        if (st.length) L.push("**Steps we chose** (in full under Your steps, by kind):\n" + Object.entries(st.reduce((m, [kk, t]) => ((m[kk] = m[kk] || []).push(short6(t)), m), {})).map(([kk, ts]) => "\u2022 " + KN2[kk] + ": " + ts.join("; ")).join("\n"));
        const helps = fl.map(([t]) => per.faults[t]).filter(F => F && F.remedies).map(F => "\u2022 Against " + F.effects[0] + ": they work " + joinAnd(Object.keys(F.remedies).map(ax => AXW[ax] || ax).filter((v, i, a) => a.indexOf(v) === i)) + "; your own part is to " + F.your_part + ".");
        const kindsP = [...new Set(st.map(x => KN2[x[0]].toLowerCase()))];
        L.push("**How they help:**" + (helps.length ? "\n" + helps.join("\n") : " the " + joinAnd(kindsP.map(x => x.replace("home and vastu", "Vastu"))) + " steps keep " + p + "'s good side (" + per.gift + ") steady while its time runs."));
        L.push("**What to expect:** " + (fl.length ? "less " + per.faults[fl[0][0]].effects[0] + " and more " + per.gift + ", mostly in " + areasOf(p) + "." : "steadier " + areasOf(p) + ".") + "\n**When it counts most:** " + whenOf(p).replace(/^always \(birth chart\)$/, "all life") + ".");
        const weakish = ["debilitated"].includes(P[p].dignity) || /weak|average/.test(k.word || "") || fl.some(([t]) => t === "weak");
        const out = [];
        if (RB[p] && RB[p].daan && !rows.daan.some(r => String(r[1]).startsWith(p + ":"))) out.push("daan of its items (" + RB[p].daan.charAt(0).toLowerCase() + RB[p].daan.slice(1) + "): " + (weakish ? "giving away a weaker planet's own items can weaken it further" : "not needed; the steps above do the same work for free"));
        const hasPrayer = rows.pooja.some(r => String(r[1]).startsWith(p + ":"));
        out.push("its beeja mantra by count: " + (hasPrayer ? "only with a teacher for pronunciation; the simple prayer in your plan is enough" : "not needed now; " + p + " gets no prayer step in this plan"));
        if (RB[p] && RB[p].seva) out.push("seva (" + RB[p].seva.charAt(0).toLowerCase() + RB[p].seva.slice(1) + "): optional, if you have the time; not needed for the plan");
        L.push("**Also left out for " + p + ":**\n" + out.map(o => "\u2022 " + cap1(o) + ".").join("\n"));
        return { h: pn(p) + " · " + why[p][0], tone: fl.length ? "care" : "mixed", x: L.join("\n") }; });
      const rest = PL.filter(p => !orderAll.includes(p));
      put("r_why", "R", "Why each step: planet by planet", "हर ग्रह का उपाय क्यों", [{ t: "p", x: "For each planet in your plan: why it is there, what we treat, the path its steps take, how they help, what to expect, and which common remedies are left out and why." },
        { t: "p", x: "**Left out for every planet, and why:**\n\u2022 Gemstones: a gem strengthens a planet blindly, good and bad sides alike, and costs money; it needs a personal reading.\n\u2022 Fasting on the planet's day: not needed, and never with a medical condition.\n\u2022 Rudraksha, costly puja, shanti or yantra: they cost money and add nothing over steady steps. Never borrow for a remedy." }, { t: "cards", items: wcards },
        rest.length ? { t: "p", x: "**Planets with no steps of their own now:** " + rest.map(p => p + " (" + (chartFaults(c, p, given).length ? "its marks matter only if they show up in your life; see its card" : "steady, so best left as it is") + ")").join("; ") + "." } : null]);

      // remedy paths (engine/remedy_path.py via engine/connected.py, 21 Dec 2026): goal -> chart -> channel -> steps -> check
      { const RPX = K.connected && K.connected.remedy_paths, mY = s => { const [y, m] = String(s).slice(0, 7).split("-"); return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(m) - 1] + " " + y; };
        const SEEN_W = new Set(NEW.filter(z => z.ch === "W").flatMap(z => z.blocks).flatMap(b => b.t === "cards" ? b.items.flatMap(i => String(i.x).split(/(?<=[.;:!?])\s+/)) : []).map(z => String(z).toLowerCase().replace(/[^a-z ]/g, "").trim()));
        const nrm = t => String(t).toLowerCase().replace(/[^a-z ]/g, "").trim(), RK = NEW.find(z => z.id === "r_kinds"),
          have = new Set(RK ? RK.blocks.filter(b => b.t === "table").flatMap(b => b.rows.map(r => nrm(r[0]))) : []);
        const stepsOf = x => { const st = (x.steps || []).filter(q => !have.has(nrm(cap1(q.text).replace(/\.?$/, "."))) && ![...have].some(h => h.length > 20 && h.includes(nrm(q.text))));
          return st.length ? "**Steps:**\n" + st.map(q => "\u2022 " + cap1(q.text).replace(/\.?$/, ".") + (q.day ? " (" + q.day + ")" : "")).join("\n") : "**Steps:** the steps for " + x.planet + " are already in your plan above."; };
        const card = (x, grp) => ({ h: pn(x.planet) + ": " + grp + (x.goal ? ", " + x.goal : ""), tag: x.mode === "settle" ? "settle" : x.care_only ? "care" : "build", tone: x.mode === "settle" ? "care" : "good",
          x: [(x.chart || x.lead || "").split(/(?<=[.;:!?])\s+/).filter(z => !have.has(nrm(z)) && !SEEN_W.has(nrm(z)) && !/ is joined by | is retrograde| is combust/.test(z)).join(" "), cap1(x.mechanism || ""), x.why_mode ? cap1(x.why_mode).replace(/\.?$/, ".") : null, stepsOf(x),
            x.window && x.window.to ? "**When:** start now; it matters most until " + mY(x.window.to) + "." : null, x.expect ? "**What to expect:** " + cap1(x.expect).replace(/\.?$/, ".") : null,
            x.check ? "**Check:** " + x.check : null, x.fallback || null].filter(Boolean).join("\n") });
        if (RPX && !RPX.error) { const it = [].concat((RPX.foresee || []).map(x => card(x, "what lies ahead")), (RPX.wealth || []).map(x => card(x, "wealth")), (RPX.health || []).map(x => card(x, "energy and routine")));
          if (it.length) put("r_paths", "R", "Remedy paths: where each step works", "उपाय का रास्ता", [{ t: "p", x: "A remedy path starts from a goal, finds the planet in your chart that carries it, and works through the people that planet and its house stand for. Each path says what to do, when, what to expect, and what to try next if nothing moves in 30 days." },
            { t: "cards", items: it }, { t: "note", kind: "info", x: "Traditional guidance, not a guarantee. The energy and routine path is care only: see a doctor for any concern." }]); } }

      // owner, 15 Dec 2026: preparation guide from now to the end of next year
      { const endY = localToUTC(nY + 1, 1, 1, 0, 0, 5.5), ev = [], lineP = p => { const st = [...new Set(stepsFor(p).map(x => KN2[x[0]]))]; return st.length ? " Lean on " + p + "'s steps." : ""; };
        for (const e of skyEvents(now, endY, ["Jupiter", "Saturn", "Rahu"], [])) { const ts2 = transitSigns(e.ms + 5 * DAY), g = gocharOne(e.p, ts2, moonS), hl = houseFrom(e.sign, c.asc.sign);
          ev.push([e.ms, e.p + " into " + SIGNS[e.sign] + ": your " + ord(hl) + " (" + hk(hl) + ")", (g.good ? T_USE[e.p] : "Watch for " + T_CARE[e.p].charAt(0).toLowerCase() + T_CARE[e.p].slice(1)) + " " + hk(hl) + "." + lineP(e.p)]); }
        if (ad) { for (const q of subPeriods(ad)) if (q.start > now && q.start < endY) ev.push([q.start, "Short period of " + q.lord + " begins (inside " + md.lord + " – " + ad.lord + ")", "It switches on " + areasOf(q.lord) + "." + lineP(q.lord)]);
          if (ad.end < endY) { const nx = subPeriods(md).find(a => a.start >= ad.end - DAY); if (nx) ev.push([nx.start, "Sub-period changes to " + md.lord + " – " + nx.lord, "For about " + Math.round((nx.end - nx.start) / YEAR_MS * 12) + " months " + nx.lord + " leads; it " + touchTxt(nx.lord) + "." + lineP(nx.lord)]); } }
        for (const v of K.years) { const ms = Date.parse(v.from + ":00+05:30"); if (ms > now && ms < endY) ev.push([ms, "New year chart begins (your birthday year)", "The year's focus point falls in its " + ord(v.muntha_house) + " house (" + v.muntha_area + "): " + ({ "effort/caution year": "a year of effort and care there", "growth year": "a year of growth there", "mixed year": "a mixed year there" }[v.muntha_reading] || v.muntha_reading) + "."]); }
        ev.sort((x, y) => x[0] - y[0]);
        const mtN = []; for (let m = 1; m <= 12; m++) mtN.push(toneOf(gochar(midTs(nY, m), moonS, FAST).score));
        const prep = [{ t: "p", x: "**Now, to the end of " + PY + ": close the year.**\n" + (leaveB.length ? "Leave behind:\n" + leaveB.map(x => "\u2022 " + x).join("\n") + "\n" : "") + "Start the step marked ★ now, so it is a habit before " + nY + " begins." },
          { t: "table", head: ["Date", "What changes", "What to do"], rows: ev.map(e => [fmtDate(e[0]), e[1], e[2]]) }];
        { const MU = V5.muhurta || {}, dd = x => x.vara.slice(0, 3) + " " + fmtDate(Date.parse(x.date + "T06:30:00Z")) + (x.window ? ", " + x.window.replace(/\s*\(?([A-Za-z]+)( hour)?\)?$/, "").trim() : ""), L8 = [];
          if (MU.property && MU.property.length) L8.push("**Good dates to buy or register property** (शुभ तिथि, next 60 days): " + MU.property.map(dd).join("; ") + ".");
          // owner, 21 Dec 2026 (connect everything): start dates for the other events a birth chart can plan (engine/connected.py muhurta_dates)
          for (const [ev, x] of Object.entries(MU.starts || {})) { if (ev === "property_purchase" && MU.property && MU.property.length) continue;
            if (x.dates && x.dates.length) L8.push("**Good dates to " + x.en + "** (" + x.hi + ", next " + x.days + " days): " + x.dates.map(dd).join("; ") + ".");
            else if (x.second && x.second.length) L8.push("**To " + x.en + "** (" + x.hi + "): no day in the next " + x.days + " days passes every check; the nearest days that miss only one smaller check are " +
              x.second.map(y => dd(y) + " (weak point: " + ({ chandrabala: "the Moon's sign counted from yours", tarabala: "the star counted from yours", weekday: "the weekday", yoga: "the yoga of the day" }[y.only_issue] || y.only_issue) + ")").join(" and ") + "."); }
          if (inp.profile.debt && MU.repay && MU.repay.length) L8.push("**Good dates to repay a loan or pay extra on it** (ऋण चुकाना): " + MU.repay.map(dd).join("; ") + ".");
          if (inp.profile.debt && MU.loan_avoid && MU.loan_avoid.length) { const byM = {}; MU.loan_avoid.forEach(x => { const d = new Date(Date.parse(x.date + "T06:30:00Z")); (byM[MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear()] = byM[MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear()] || []).push(d.getUTCDate()); });
            L8.push("**Days not to take a new loan** (ऋण न लें, next 60 days): " + Object.entries(byM).map(([m, ds]) => m + ": " + ds.join(", ")).join("; ") + ". Tradition bars Tuesdays, Sankranti, Vriddhi and Vyatipata yoga, rikta tithis, eclipse days and a few stars for borrowing."); }
          if (L8.length) prep.push({ t: "list", items: L8 }, { t: "note", kind: "info", x: "Times are local to where you live. These are traditional good and bad days for planning, not guarantees." }); }
        put("r_prep", "R", "Your preparation guide: " + PY + " to " + nY, "तैयारी", prep); }
    }

    // ---------- marks on each planet card: meaning, how it affects you, what we do, what to expect (owner, 15 Dec 2026) ----------
    if (R4rows) { const KIND = { pooja: "Pooja", daan: "Daan", behaviour: "Behaviour", mindset: "Mindset", home: "Home and Vastu", family: "Family" };
      const ptr = (k, t) => { const w = t.replace(/^★ /, "").replace(/\.$/, "").split(" "); return KIND[k] + " step \u201c" + w.slice(0, 6).join(" ").replace(/[,;:]$/, "") + (w.length > 6 ? "\u2026" : "") + "\u201d"; };
      const findStep = tx => { const key = tx.toLowerCase().replace(/\W+/g, " ").trim().slice(0, 30); for (const k in R4rows) for (const r of R4rows[k]) if (r[0].replace(/^★ /, "").toLowerCase().replace(/\W+/g, " ").trim().startsWith(key)) return ptr(k, r[0]); return null; };
      const defined = {}, A_ = K.astrologer || {}, sleepP = A_.lk_sleeping_planets || [], stepsOfP0 = p => Object.values(R4rows).flat().filter(r => String(r[1]).startsWith(p + ":"));
      const tm = (key, p) => { const T = TERMS[key]; if (defined[key]) return { term: T.name, means: "as on " + defined[key] + "'s card." }; defined[key] = p; return { term: T.name, means: cap1(T.means) + " (" + T.src + ")." }; };
      const dates = p => { const d = [md && md.lord === p ? "your mahadasha now, to " + fmtMonth(md.end) : null, ad && ad.lord === p ? "your sub-period now, to " + fmtDate(ad.end) : null].filter(Boolean); return d.length ? " Most of all in " + joinAnd(d) + "." : ""; };
      PL.forEach((p, i) => { const card = pcards[i], pl = P[p], per = PERSONA[p] || {}, k = ks[p] || { why: [] }, why = (k.why || []).join("; "), mk = [];
        const gd = [], good = (key, fact) => gd.push([tm(key, p), fact]);
        if (["exalted"].includes(pl.dignity)) good("exalted", p + " is exalted in " + SIGNS[pl.sign]);
        if (["own", "moolatrikona"].includes(pl.dignity)) good("own", p + " is in its own sign, " + SIGNS[pl.sign]);
        if (pl.vargottama) good("vargottama", p + " is in " + SIGNS[pl.sign] + " in both charts");
        if (/pushkara/i.test(why)) good("pushkara", p + " sits on a pushkara degree");
        if (/good planets on both sides/i.test(why)) good("shubha_kartari", p + " has good planets on both sides");
        if (LK_PAKKA[p] && LK_PAKKA[p].includes(pl.house)) good("pakka_ghar", p + " sits in its pakka ghar, your " + ord(pl.house) + " house");
        for (const [t, fact] of chartFaults(c, p, given)) { const F = per.faults && per.faults[t]; if (!F || !TERMS[t]) continue;
          const steps = Object.values(F.remedies).concat([F.your_part]).map(findStep).filter((v, j, a) => v && a.indexOf(v) === j);
          mk.push(Object.assign(tm(t, p), { affects: cap1(fact) + ". Picture it as " + F.means + ". It can show as " + joinAnd(F.effects) + ".",
            act: steps.length ? "In your Remedies: " + steps.join("; ") + "." : "Only if this shows up in your life (" + p + " is not one of the planets your main plan works on now): " + F.your_part + ".",
            expect: steps.length ? "Kept up, these steps answer this mark: less " + F.effects[0] + ", more " + per.gift + "." + dates(p) : "If you take the step up, tradition reads it as less " + F.effects[0] + " and more " + per.gift + "." }));
          if (t === "debilitated" && /neecha bhanga/i.test(why)) mk.push(Object.assign(tm("neecha_bhanga", p), { affects: p + "'s fall is cancelled in your chart, so the struggle above eases with time and effort.", act: "Nothing extra: the steps for its fall above are enough.", expect: "A slow rise in " + areasOf(p) + " where it first felt weak." })); }
        if (gd.length) mk.unshift({ term: gd.map(g => g[0].term).join(" · "), means: gd.map(g => g[0].term.replace(/ \(.*\)$/, "") + ": " + g[0].means.replace(/^as on/, "as on")).join(" "), affects: cap1(joinAnd(gd.map((g, j) => j ? g[1].replace(p + " ", "") : g[1]))) + ", so " + per.gift + " come more easily through your " + areasOf(p) + ".", act: "This mark needs no repair. Lean on " + p + "'s areas (" + areasOf(p) + ") when you need support.", expect: "Steady support for " + areasOf(p) + "." + dates(p) });
        if (/hemmed in by hard planets/i.test(why)) mk.push(Object.assign(tm("papa_kartari", p), { affects: p + " is squeezed between hard planets, so its areas (" + areasOf(p) + ") feel pressed from two sides.", act: (stepsOfP0(p).length ? "No step of its own; " + p + "'s other steps in Remedies cover it." : "No step of its own; just watch " + areasOf(p) + " when " + p + "'s periods run."), expect: (stepsOfP0(p).length ? "The pressure eases as " + p + "'s other marks are worked on." : "The squeeze stays mild if you keep an eye on those areas.") }));
        if (sleepP.includes(p)) { const fr = (FREE_REMEDY[p] || "").split(".")[0], wk = Object.keys(R4rows).find(k2 => R4rows[k2].some(r => r[0].includes("step of " + p) || (fr && r[0].includes(fr)))), w = wk ? R4rows[wk].find(r => r[0].includes("step of " + p) || (fr && r[0].includes(fr))) : null; mk.push(Object.assign(tm("sleeping", p), { affects: p + " gives little on its own until woken.", act: w ? "In your Remedies: " + ptr(wk, w[0]) + "." : fr && firstStep && firstStep.includes(fr) ? "It is your first step, at the start of Remedies." : "Optional, outside your main plan, Lal Kitab's wake-up step: " + (FREE_REMEDY[p] || "").replace(/\.$/, "") + ".", expect: "Lal Kitab reads a woken planet as starting to give its results." })); }
        if (mk.length) card.marks = mk; }); }

    // ---------- W (built after the remedies, so each points to its steps): yogas and numbers, explained in full (owner, 15 Dec 2026) ----------
    const stepsOfP = p => { const KN = { pooja: "Pooja", daan: "Daan", behaviour: "Behaviour", mindset: "Mindset", home: "Home and Vastu", family: "Family" }, out = [];
      if (R4rows) for (const k in R4rows) if (R4rows[k].some(r => String(r[1]).startsWith(p + ":"))) out.push(KN[k]); return out; };
    const winsOf = (mem, n) => { const out = [], lim = now + 30 * YEAR_MS, fmtW = (a, b) => fmtMonth(Math.max(a, now)) + " to " + fmtMonth(b) + (a <= now ? " (now)" : "");
      for (const Mx of c.dashas) { if (Mx.end <= now || Mx.start > lim) continue;
        if (mem.includes(Mx.lord)) { const pair = subPeriods(Mx).filter(a => a.end > now && a.start < lim && a.lord !== Mx.lord && mem.includes(a.lord));
          out.push({ t: Mx.lord + " mahadasha, " + fmtW(Mx.start, Mx.end) + (pair.length ? ", strongest in its " + pair.map(a => a.lord + " sub-period (" + fmtW(a.start, a.end) + ")").join(" and ") : ""), s: Mx.start }); continue; }
        for (const a of subPeriods(Mx)) if (a.end > now && a.start < lim && mem.includes(a.lord)) out.push({ t: Mx.lord + " – " + a.lord + ", " + fmtW(a.start, a.end), s: a.start }); }
      return out.sort((x, y) => x.s - y.s).slice(0, n || 4).map(w => w.t); };
    const plainWhy = w => String(w).replace(/\[|\]|'/g, "").replace(/\(kendra lord\)/g, "(lord of an angle house)").replace(/\(kona lord\)/g, "(lord of a trine house)").replace(/\bin kendra\b/g, "in an angle house (1st, 4th, 7th or 10th)").replace(/\bkendra\b/g, "angle house (1st, 4th, 7th or 10th)")
      .replace(/\bkona\b/g, "trine house (1st, 5th or 9th)").replace(/by mutual_aspect|by mutual aspect|joined by mutual aspect/g, "looking at each other").replace(/joined by conjunction|by conjunction/g, "sitting together").replace(/own\/exalted/g, "own or exalted")
      .replace(/in house (\d+)/g, (m, h) => "in your " + ord(+h) + " house").replace(/ from Moon/g, " from your Moon").replace(/ from Sun/g, " from your Sun").replace(/_/g, " ");
    const LVL = { strong: "Strong: clear results in its windows.", moderate: "Moderate: visible results in its windows, with your effort.", mild: "Mild: a small push in its windows; do not build plans on it alone.", pattern: "A pattern of the whole chart: a steady background tendency, all life." };
    if (K.yogas) { const ys = K.yogas.filter(y => y.level !== "cancelled" && !/mangal|manglik|neecha bhanga/i.test(y.name));
      const items = ys.map(y => { const mem = (y.members || []).filter(m => PL.includes(m)), hard = y.kind === "hard", pat = y.level === "pattern" || y.level === "popular";
        const where = mem.map(m => m + " in your " + ord(P[m].house) + " house (" + hk(P[m].house) + ")");
        const w = pat ? [] : winsOf(mem), st = [...new Set(mem.flatMap(stepsOfP))];
        return { h: y.name.replace(/ \(.*\)$/, "") + (y.hi && /[^\x00-\x7f]/.test(y.hi) ? " (" + y.hi.replace(/ \(.*\)$/, "") + ")" : "") + " · " + ({ strong: "strong", moderate: "moderate", mild: "mild", pattern: "pattern", popular: "popular" }[y.level] || y.level), tone: hard ? "care" : y.level === "strong" ? "good" : "mixed",
          x: ["**How it forms:** " + cap1(plainWhy(y.why)) + ".", where.length ? "**In your chart:** " + joinAnd(where) + "." : null, "**What it gives you:** " + cap1(y.meaning.replace(/; it shows mostly in the periods of its planets/, "")) + ".",
            "**How strong:** " + (LVL[y.level] || cap1(y.level) + "."), w.length ? "**When it works:** " + w.join("; ") + "." : pat ? null : "**When it works:** in the periods of " + joinAnd(mem) + ", none of which runs in the next 30 years.",
            "**What we do:** " + (hard ? (st.length ? "the steps for " + joinAnd(mem) + " in Remedies (" + st.join(", ") + ") work on it." : "nothing special; watch its areas in its windows.") : "nothing to repair. " + (w.length ? "Use its windows for what it gives: " + y.meaning.split(/[;:]/)[0].trim() + "." : "Lean on it; it is part of how you are made.")),
            "**What to expect:** " + (hard ? "the pressure eases as those steps are kept." : y.level === "strong" ? "clear, lasting results in the windows above." : y.level === "moderate" ? "results you can see in the windows above, in step with your effort." : y.level === "mild" ? "a modest lift in the windows above." : "a steady background help, not an event.")].filter(Boolean).join("\n") }; });
      put("w_yogas", "W", "Yogas and patterns", "योग", [{ t: "p", x: "A yoga is a special combination of planets that the texts read as a gift or a pressure. Each card says how it forms, where it sits in your chart, what it gives, how strong it is, when it works and what we do about it." }, { t: "cards", items }]); }
    if (inp.date && mul && bhag && typeof loShu === "function") { const [Y0, M0, D0] = inp.date, nb = [], pm = n => NUM_PLANET[n], inFocus = p => R4focus.includes(p);
      const chainN = (n, label, means, extra) => { const p = pm(n), st = stepsOfP(p);
        return { h: label + " " + n + " · " + pn(p), tone: "", x: ["**Means:** " + means, "**In you:** " + cap1(NUM_NATURE[n]) + ".", "**How it affects you:** its planet, " + p + ", " + touchTxt(p) + ", so this nature shows most in " + areasOf(p) + ".", extra || null,
          "**What we do:** " + (inFocus(p) && st.length ? p + " is one of your plan's planets; its steps are in Remedies (" + st.join(", ") + "), so the number needs nothing extra." : "nothing to add; read it as your nature, not something to increase."),
          "**What to expect:** " + (inFocus(p) && st.length ? "the same nature, with its rough edges kept in check by those steps." : "no change needed; knowing it helps you use it.")].filter(Boolean).join("\n") }; };
      const rel = numRel(mul, bhag), REL = { same: "Both numbers belong to the same planet, so its nature shows strongly.", friend: "Your two numbers are friendly, so your nature and your direction support each other.", neutral: "Your two numbers are neutral to each other; each works in its own lane.", enemy: "Your two numbers pull in different directions; give your nature room while you follow your direction." };
      const cards = [chainN(mul, "Birth number (mulank)", "the number of the day you were born (" + (D0 > 9 ? D0 + " reduces to " + mul : "the " + ord(D0)) + "). It shows your natural style, the way you act on first impulse."),
        chainN(bhag, "Destiny number (bhagyank)", "the total of your full date of birth (" + D0 + "-" + M0 + "-" + Y0 + " reduces to " + bhag + "). It shows the direction life pushes you in.", "**With your birth number:** " + REL[rel])];
      const RELW = { friend: "friendly", enemy: "opposed", neutral: "neutral", same: "the same" };
      const nmTot = inp.name ? chaldean(inp.name) : 0, nmN = nmTot ? red9(nmTot) : null;
      if (nmN) { const a = numRel(nmN, mul), b = numRel(nmN, bhag), both = a === "enemy" && b === "enemy", fit = ["friend", "same"].includes(a) || ["friend", "same"].includes(b);
        const alt = both ? spellings(inp.name).map(x => [x, chaldean(x)]).filter(([, t]) => !HARD_COMPOUND.has(t) && ["friend", "same"].includes(numRel(red9(t), mul))).slice(0, 2) : [];
        cards.push({ h: "Name number " + nmN + " · " + pn(pm(nmN)), tone: "", x: ["**Means:** the letters of the name \"" + inp.name + "\" add up to " + nmTot + ", which reduces to " + nmN + ". The name you are called by colours how people meet you.",
          COMPOUND[nmTot] ? "**The full total " + nmTot + "** is popularly read as " + COMPOUND[nmTot] + "." : null, "**How it affects you:** numerology reads some number pairs as friendly and some as opposed. With your birth number it is " + RELW[a] + ", with your destiny number " + RELW[b] + (fit ? ", so the name supports you." : both ? ", so it pulls against both." : ", so it is workable."),
          "**What we do:** " + (both ? (alt.length ? "if you like, use a spelling that sounds the same on social media or a visiting card: " + alt.map(([x, t]) + " (" + t + ")").join(" or ") + "." : "no simple same-sounding spelling helps, so keep your name.") : "no change needed.") + " Never change legal documents for numerology.",
          "**What to expect:** " + (both && alt.length ? "an easier first impression over time, if you adopt it." : both ? "the pull shows mostly in first impressions and new dealings, so give new people and deals a little more time." : "nothing to fix here.")].filter(Boolean).join("\n") }); }
      nb.push({ t: "cards", items: cards });
      const L = L0 || loShu(D0, M0, Y0, mul, bhag), loR = R4rows ? R4rows.behaviour.filter(r => r[1] === "Lo Shu") : [];
      nb.push({ t: "p", x: "**Your Lo Shu grid.** The digits of your birth date placed in a 3×3 square, with your birth and destiny numbers added. Each number stands for a quality; a dash means it is missing." },
        { t: "table", head: ["Left", "Centre", "Right"], rows: LOSHU.map(r => r.map(n => L.count[n] ? String(n).repeat(L.count[n]) : "–")) });
      const lo = [];
      const pres = [1, 2, 3, 4, 5, 6, 7, 8, 9].filter(n => L.count[n]);
      if (pres.length) lo.push("**Present, so these come naturally:** " + pres.map(n => n + " (" + LOSHU_AREA[n] + ")" + (L.count[n] >= 3 ? ", which appears " + L.count[n] + " times, so it is very strong; keep it from running to excess" : "")).join("; ") + ".");
      if (L.full.length) lo.push("**Complete lines (a strength):** " + L.full.map(x => x[1]).join("; ") + ".");
      for (const n of L.missing) { const r = loR.find(z => z[0].includes("missing " + n + ")")); lo.push("**" + n + " missing (" + LOSHU_AREA[n] + "):** this quality does not come on its own, so it needs practice. What we do: " + (r ? "the Behaviour step “" + r[0].split(" ").slice(0, 6).join(" ") + "…” in Remedies." : LOSHU_HABIT[n] + ".") + " What to expect: the quality grows with the habit, usually within a few months."); }
      if (L.empty.length) lo.push("**Empty lines** (a full row, column or diagonal of the grid with no number in it): " + L.empty.map(x => x[1]).join("; ") + ". The habits for the missing numbers fill them.");
      { const NV = V5.numbers || {}, has = ns => L.full.concat(L.empty).some(x => x[0].slice().sort().join() === ns.slice().sort().join());
        (NV.planes_complete || []).filter(z => !has(z.numbers) && z.numbers.every(n => L.count[n])).forEach(z => lo.push("**" + z.plane + "** is complete: " + z.meaning + "."));
        const bc = NV.birth_day_compound; if (bc && bc.meaning && D0 >= 10 && !(nmTot === bc.number)) lo.push("**Your birth day " + D0 + " as a compound number** is popularly read as " + bc.meaning.replace(/\.$/, "").replace(/^./, ch => ch.toLowerCase()) + ".");
        const pz = NV.personal; if (pz && pz.personal_year === personalYear(D0, M0, inp.nowY) && pz.personal_month === personalMonth(pz.personal_year, inp.nowM)) lo.push("**This month, " + MONTHS[inp.nowM - 1] + " " + inp.nowY + ",** is personal month " + pz.personal_month + ", a month of " + PNUM_TXT[pz.personal_month] + "."); }
      nb.push({ t: "list", items: lo });
      const PYm = inp.nowY, pyA = personalYear(D0, M0, PYm), pyB = personalYear(D0, M0, PYm + 1), mts = [];
      for (let m = 1; m <= 12; m++) { const n = personalMonth(pyB, m); mts.push(MONTHS[m - 1] + ": " + PNUM_TXT[n]); }
      nb.push({ t: "p", x: "**Your personal years.** Numerology counts the calendar year, January to December." + "\n**" + PYm + ": personal year " + pyA + "**, a year of " + PNUM_TXT[pyA] + "." + "\n**" + (PYm + 1) + ": personal year " + pyB + "**, a year of " + PNUM_TXT[pyB] + ". Where it and the planets differ, the planets' month comes first." },
        { t: "p", x: "**Personal months of " + (PYm + 1) + "** (themes, not events):\n" + mts.join("\n") });
      if (old.basics) { nb.push({ t: "p", x: "**Your favourable basics.** Your ruling planet is your lagna lord; its day, colours and direction are the popular favourable basics. Use them if you like; nothing in your plan depends on them." }); nb.push(...old.basics.blocks.filter(b => b.t === "kv")); }
      nb.push({ t: "p", x: "**Left out:** crystals, feng-shui items and paid number changes. They cost money and add nothing the free habits above do not." });
      put("w_numbers", "W", "Your numbers", "अंक ज्योतिष", nb); }

    // ---------- X. CALCULATIONS ----------
    if (old.identity) put("x_birth", "X", "Birth details", "जन्म परिचय", old.identity.blocks.filter(b => b.t === "kv").map(b => ({ t: "kv", rows: b.rows.filter(r => /^(Birth-time|You told)/.test(r[0])) })));
    if (old.astro) { const SB_MIN = { Sun: 6.5, Moon: 6, Mars: 5, Mercury: 7, Jupiter: 6.5, Venus: 5.5, Saturn: 5 }, sr = (K.astrologer || {}).shadbala_rupas || {};
      const above = Object.keys(SB_MIN).filter(p => sr[p] >= SB_MIN[p]), below = Object.keys(SB_MIN).filter(p => sr[p] !== undefined && sr[p] < SB_MIN[p]);
      const CALC_DEF = { "Shadbala (rupas)": "Six-fold strength from position, direction, time, motion, nature and sight (BPHS 27). Each planet has its own minimum: Sun 6.5, Moon 6, Mars 5, Mercury 7, Jupiter 6.5, Venus 5.5, Saturn 5. In your chart " + (above.length ? joinAnd(above) + " reach their minimum" : "no planet reaches its minimum") + (below.length ? "; " + joinAnd(below) + " fall short, so they give less on their own." : "."),
        "Vimshopaka (of 20)": "Strength out of 20 across the divisional charts (BPHS 7); the higher, the more reliably a planet gives its results.",
        "Ishta minus kashta": "The share of good results (ishta) against hard results (kashta) a planet gives (BPHS 30). A plus figure leans to good results, a minus figure to hard ones.",
        "Jaimini": "The atmakaraka (planet with the highest degree) is the soul's main lesson; the karakamsa is its navamsa sign; the arudha lagna is how the world sees you; the upapada is the point read for marriage; chara dasha is Jaimini's sign-based period (Jaimini Sutras).",
        "Badhaka lord": "The planet of obstruction for your lagna (BPHS); matters it rules can meet blocks, most in its periods.",
        "House strength (bhava bala)": "The strength of each house (BPHS 27); a strong house gives its matters more easily, a weak one needs effort.",
        "Deeptadi states": "The nine moods of a planet from its sign and condition (Phaladeepika 4): Deepta bright, Swastha comfortable, Mudita happy, Shanta calm, Shakta capable, Peedita pressed, Deena low, Vikala crippled, Khala troubled. The mood colours how the planet gives its results.",
        "Rays (rashmi)": "The total rays of the planets (BPHS 'rashmi'); more rays read as more comfort and standing in life.",
        "Abda and masa lords": "The lords of your birth year and birth month, part of a planet's time strength (BPHS 27).",
        "Conditional dashas that apply": "Other period systems that apply only to charts meeting their entry rule (BPHS 46); read alongside the main Vimshottari dasha.",
        "Kalachakra dasha": "A sign-based period system counted from the birth star's quarter (BPHS 46).", "Narayana dasha": "A sign-based period system, read for events (Jaimini Sutras).",
        "Lal Kitab sleeping planets": "Planets whose sight falls on an empty house; tradition says they give little until woken (their wake-up steps are on the planet cards).",
        "Gulika": "A sensitive point ruled by Saturn (BPHS 3); its house is a place of hidden delay.", "Birth panchang yogas": "Special combinations of weekday, tithi and nakshatra on your birth day (Muhurta texts).",
        "Special lagnas": "Extra rising points: the bhava lagna for self, the hora lagna for wealth and the ghati lagna for power (BPHS 5).", "Ashtottari dasha": "A 108-year period system used for some charts (BPHS 46).",
        "SAV, houses 9-12": "The total point score of a house (BPHS 66); 28 or more is strong, under 25 is thin.", "Good solar months to start": "Months when the Sun moves through these signs are better for new starts in your chart (transit rule from your Moon sign).",
        "Next planet to mature (popular)": "The popular age at which a planet is said to give its full results; a popular belief, not a classical rule.", "Yogas formed but cancelled": "Combinations that form but are undone by another rule, so they do not work.", "Jaimini karaka notes": "Notes on Jaimini's significators (Jaimini Sutras)." };
      // v5 astrologer data: reduced ashtakavarga, year-chart extras, Jaimini sign votes, KP reader differences, variants, sensitive birth conditions
      const AX = [], num = o => Object.entries(o || {}).map(([k, v]) => k + " " + v).join(", "), TA = V5.tajika_astro;
      if (V5.av_reduced) { AX.push(["Reduced ashtakavarga (trikona and ekadhipatya shodhana)", "planet totals " + num(V5.av_reduced.reduced_total) + "; reduced SAV, houses 1 to 12: " + V5.av_reduced.reduced_sav.join(", ")]);
        AX.push(["Shodhya pinda", num(V5.av_reduced.shodhya_pinda) + ". Data for transit and longevity work; not read as a forecast"]); }
      if (TA) { AX.push(["Tri-pataki chakra (year chart " + TA.year + ")", "year lagna " + TA.tripataki.year_lagna + "; malefics in vedha " + (TA.tripataki.malefic_vedha.join(", ") || "none") + "; benefics in vedha " + (TA.tripataki.benefic_vedha.join(", ") || "none") + "; tone: " + TA.tripataki.tone]);
        AX.push(["Pancha-vargiya bala (year chart " + TA.year + ", of 20)", num(TA.pancha_vargiya) + "; year lord by this bala " + TA.year_lord_by_bala + (TA.year_lord_shadbala && TA.year_lord_shadbala !== TA.year_lord_by_bala ? " (fallback by shadbala: " + TA.year_lord_shadbala + ")" : " (shadbala picks the same)")]);
        AX.push(["Patyayini dasha (year chart " + TA.year + ")", TA.patyayini.map(x => x[0] + " to " + x[2]).join("; ")]); }
      if (V5.jaimini_votes && Object.keys(V5.jaimini_votes).length) AX.push(["Jaimini sign votes now (Chara, Narayana)", Object.entries(V5.jaimini_votes).map(([n, x]) => n.replace(/ \(Jaimini\)/, "") + " " + x.sign + " (" + ord(x.house) + ") to " + x.end + ", sign quality " + x.quality + (x.votes.length ? ", votes " + x.votes.map(v => v[0].replace(/_/g, " ") + " " + (v[1] > 0 ? "+" : "") + v[1]).join(", ") : ", no strong area vote")).join("; ")]);
      if (V5.kp_fallback && V5.kp_fallback.length) AX.push(["KP: where the Readers' house groups differ", V5.kp_fallback.map(x => x.event.replace(/_/g, " ") + ": engine '" + x.engine + "', Readers '" + x.reader + "'").join("; ")]);
      if (V5.variants && V5.variants.length) AX.push(["Text variants that apply to this chart", V5.variants.map(x => x.id.replace(/_/g, " ") + ": engine uses " + x.primary.charAt(0).toLowerCase() + x.primary.slice(1) + "; fallback " + x.fallback.charAt(0).toLowerCase() + x.fallback.slice(1)).join("; ")]);
      const shS = (V5.shanti || []).filter(x => x.sensitive);
      if (shS.length) AX.push(["Birth conditions (shanti), for the astrologer to word gently", shS.map(x => x.condition + (x.free.length ? ": " + x.free.join(" ") : "")).join("; ")]);
      { const LO = (K.connected && K.connected.lore) || null;
        if (LO) { if (LO.upagraha_verses && LO.upagraha_verses.length) AX.push(["Upagrahas in houses (BPHS 25)", LO.upagraha_verses.map(u => u.lines.map(l => l.text).join(" ") + " (" + u.refs.join(", ") + ")").join(" ") + " Weigh with the depositor (BPHS 25.86-87)"]);
          if (LO.chara_karakas_8) AX.push(["Eight chara karakas (BPHS 32, variant)", LO.chara_karakas_8.karakas.map(k => k.karaka + " " + k.planet).join(", ") + (LO.chara_karakas_8.ties.length ? "; ties " + LO.chara_karakas_8.ties.map(t => t.join("=")).join(", ") : "")]);
          if (LO.bk_second_reading) { const BK = LO.bk_second_reading;   // PR 14 second reading, kept beside the engine's own
            AX.push(["Bhava Kutuhalam states (second reading, 11.3-4 and 17.1-2)", Object.keys(BK.shayanadi_bk).map(p => p + " " + BK.shayanadi_bk[p] + (BK.shayanadi_engine[p] ? " (engine: " + BK.shayanadi_engine[p].replace(/ \(.*\)$/, "") + ")" : "") + (BK.garvitadi_bk[p] && BK.garvitadi_bk[p].length ? ", " + BK.garvitadi_bk[p].join("/") : "")).join("; ") + (BK.rules_holding.length ? ". Verses that hold: " + BK.rules_holding.join(", ") : "") + ". Second reading only; the engine's BPHS reading is not replaced"]); }
          { const PA = K.coded && K.coded.paths && K.coded.paths.axes, SN = { parashari: "Parashari", nadi: "Nadi", jaimini: "Jaimini", lal_kitab: "Lal Kitab", nakshatra: "Birth star", modern: "Modern", engine: "Engine" };
            if (PA) AX.push(["Each school read on its own, then weighed (paths 1)", Object.entries(PA).filter(([, x]) => x.combined).map(([ax, x]) => ax + ": " + (x.combined.lean === "0" ? "no clear lean" : x.combined.lean) + " (" + x.combined.score + (x.combined.firm ? ", firm" : "") + "; " +
              Object.entries(x.paths).map(([sc, y]) => SN[sc] + " " + (y.lean || "?")).join(", ") + ")").join("; ") + ". Each school is compared with its own reading of 300 random charts; weights Parashari 1, Nadi and Jaimini 0.8, Lal Kitab and birth star 0.7, modern 0.6, under 5 rules counts less"]); }
          if (LO.navatara) AX.push(["Navatara from the birth star", LO.navatara.rows.map(r => r.tara + (r.good ? " (good)" : "") + ": " + r.nakshatras.join(", ")).join("; ")]);
          if (LO.special_stars) AX.push(["Special stars (Phaladeepika 26)", LO.special_stars.rows.map(r => r.name + " " + r.nakshatra + " (" + r.matter + ")").join("; ")]);
          if (LO.dasha_lord_tara) AX.push(["Dasha lord's tara (modern, tier C)", LO.dasha_lord_tara.md_lord + " main period: " + LO.dasha_lord_tara.tara + (LO.dasha_lord_tara.good ? " (good)" : " (not a good tara)")]);
          if (LO.d9_seventh && Object.keys(LO.d9_seventh.traits).length) AX.push(["D9 7th house planets (single teacher, tier C)", Object.entries(LO.d9_seventh.traits).map(([p, t]) => p + ": " + t).join("; ") + ". Traits only, never a verdict"]);
          if (LO.paya) AX.push(["Janma paya (panchang practice, tier C)", LO.paya.paya + ": " + LO.paya.reading]);
          if (LO.sav_trikona) AX.push(["SAV by trikona (modern, tier C)", Object.entries(LO.sav_trikona.totals).map(([k, v]) => k + " " + v).join(", ") + "; lead " + LO.sav_trikona.lead + (LO.sav_wealth_balance ? "; wealth balance (2+11-12) " + LO.sav_wealth_balance.value : "") + (LO.sav_income_house ? "; highest-SAV house " + LO.sav_income_house.highest_sav_house : "")]); } }
      if (V5.saturn_pinda) AX.push(["Saturn's pindas (Sade Sati load data)", "rashi " + V5.saturn_pinda.rashi_pinda + ", graha " + V5.saturn_pinda.graha_pinda + ", shodhya " + V5.saturn_pinda.shodhya_pinda]);
      put("x_astro", "X", old.astro.title, old.astro.hi, old.astro.blocks.map(b => b.t === "kv" ? Object.assign({}, b, { rows: b.rows.map(r => CALC_DEF[r[0]] ? [r[0], r[1] + ". " + CALC_DEF[r[0]]] : r) }) : b).concat(AX.length ? [{ t: "kv", rows: AX }] : [])); }
    if (old.about) put("x_about", "H", old.about.title, old.about.hi, old.about.blocks);
    const ORDV4 = ["W", "N", "P", "Y", "T", "A", "L", "R", "X", "H"];
    NEW.forEach((s, i) => { s.ord = ORDV4.indexOf(s.ch) * 100 + i; S.push(s); });
    Object.assign(CHAPTER_LEAD, { W: "Everything about you from the chart, in one place.", N: "The period you are in and this month.", P: "The year gone by, to check the chart against your life.", T: "The crux of next year, after the detail.", Y: "Next year, transit by transit and month by month.", A: "Each part of life: the birth promise, next year and the coming periods.", L: "The big periods of your life from next year on.", R: "Each remedy once, sorted by kind, with the planet and houses it works through.", X: "Data only, no readings.", H: "" });
    R.chapters = { W: ["Who you are", "आपकी पहचान"], N: ["Where you are now", "अभी का समय"], P: ["How " + PY + " went", PY + " कैसा रहा"], T: [nY + ": the takeaways", "सार"], Y: [nY + " in detail", "वार्षिक फल"], A: ["Area by area", "जीवन के क्षेत्र"], L: ["Life beyond " + nY, "आगे का जीवन"], R: ["Remedies", "उपाय"], X: ["Calculations", "गणना"], H: ["About this report", "रिपोर्ट के बारे में"] };
    S.sort((a, b) => a.ord - b.ord);
    // print: every chapter opens on a new page (owner, 14 Dec 2026); the first one follows the cover
    S.forEach((s, i) => { if (i > 0) s.newPage = true; });   // owner, 15 Dec 2026: every sub-section (1.1, 1.2...) on a new page too
    const said = new Map(); let secNow = ""; const keyOf = t => t.replace(/\*\*/g, "").toLowerCase().replace(/[^a-z ]/g, "").replace(/\s+/g, " ").trim();
    const once = str => typeof str === "string" && str.includes("\n") ? str.split("\n").map(once1).filter(l => l && l.trim()).join("\n") : once1(str);
    const once1 = str => { if (typeof str !== "string") return str; const out = []; let cut = false;
      for (const sen of str.split(/(?<=[.;:!?]\**)\s+/)) { const k = keyOf(sen); if (k.split(" ").length >= 7) { if (said.has(k) && said.get(k) !== secNow) { cut = true; continue; } if (!said.has(k)) said.set(k, secNow); } out.push(sen); }
      while (cut && out.length && /:$/.test(out[out.length - 1])) out.pop();
      return out.join(" ").replace(/;$/, ".").replace(/;\s+(?=[A-Z])/g, ". "); };
    for (const s of S) for (const b of s.blocks) {
      secNow = s.id; if (b.t === "note") continue;
      if (b.t === "p" || b.t === "callout") b.x = once(b.x);
      else if (b.t === "cards") b.items.forEach(it => { it.x = once(it.x); });
      else if (b.t === "list") b.items = b.items.map(once);
      else if (b.t === "tones") b.items.forEach(it => { it.line = once(it.line); if (it.tip) it.tip = once(it.tip); });
      else if (b.t === "table") b.rows = b.rows.map(r => r.map((cell, i) => i === 0 ? cell : (once(cell) || "As above.")));
    }
    // owner, 15 Dec 2026: no source or method names in the client's file (books, Lal Kitab, Shadbala...); the rule ids stay in the engine
    const SRCW = "BPHS|Phaladeepika|Saravali|Jataka Parijata|Surya Siddhanta|Tajika Neelakanthi|Neelakanthi|Brihat Samhita|Mansagari|Vanshidhar|Jaimini Sutras|Muhurta texts|remedy rulebook|Cheiro|Swiss Ephemeris|Lahiri|Lal Kitab 1952";
    const SRC = new RegExp("\\b(" + SRCW + ")\\b"), SRCP = new RegExp("^\\s*(?:" + SRCW + ")[^:]*:\\s*");
    const unsrc = str => { if (typeof str !== "string") return str; let t = str
      .replace(/not in BPHS/g, "not in the classical texts").replace(/the BPHS meanings/g, "the classical meanings").replace(/\(kartari\)/g, "")
      .replace(/checked against the Swiss Ephemeris \(Lahiri ayanamsa\)/g, "checked against a standard astronomical reference");
      for (let k = 0; k < 2; k++) t = t.replace(/\s*\(([^()]*)\)/g, (m, inner) => { if (!SRC.test(inner)) return m; const parts = inner.split(/;\s*/).map(x => x.replace(SRCP, "")).filter(x => x.trim() && !SRC.test(x) && !/^\s*[\d.,\s-]+$/.test(x)); return parts.length ? " (" + parts.join("; ") + ")" : ""; });
      t = t.replace(/Lal Kitab reads \w+ in the \d+\w\w house as: /g, "Also read as: ").replace(/\(Lal Kitab ties them to (\w+)\)/g, "(tradition ties them to $1)")
        .replace(/Lal Kitab (\w+) rin \(([^)]*)\)/g, "$1 rin ($2)").replace(/\s*\(Lal Kitab practice\)/g, "").replace(/Lal Kitab: your/g, "Your").replace(/ \(Lal Kitab\)/g, "")
        .replace(/Pakka ghar\b(?! \()/g, "Pakka ghar (permanent house)").replace(/Family, Lal Kitab and nature/g, "Family and nature")
        .replace(/Lal Kitab's own cycle is in/g, "A second 35-year life cycle runs in").replace(/Lal Kitab's wake-up step/g, "the traditional wake-up step").replace(/Lal Kitab sleeping planets/g, "Sleeping planets")
        .replace(/Lal Kitab/g, "tradition").replace(/\bTajika varshaphal\b/g, "varshaphal").replace(/Tajika yogas/g, "Year-chart links").replace(/\bTajika\b ?/g, "")
        .replace(/Ashtakavarga gives it (\d) of 8 points here/g, "Its point score here is $1 of 8").replace(/your Ashtakavarga points/g, "your point scores")
        .replace(/Chaldean total (\d+)\. The Pythagorean system gives (\d) for the same name\. The two systems often disagree/g, "Letter total $1. Another letter system gives $2 for the same name. The two often disagree")
        .replace(/A second dasha system, \*\*Yogini dasha\*\*,/g, "A second period system").replace(/A second dasha system, Yogini dasha,/g, "A second period system").replace(/Jaimini's child indicator/g, "A second child indicator")
        .replace(/\bShadbala\b/g, "Strength score").replace(/^tradition/, "Tradition").replace(/([.:]\s+)tradition/g, "$1Tradition");
      return t.split("\n").map(line => line.split(/(?<=[.!?]) +(?=[A-Z*])/).filter(sen => !SRC.test(sen)).join(" ").replace(/ +([.,;:])/g, "$1").replace(/\( *\)/g, "")).filter(l => l.trim()).join("\n"); };
    const CALC_LABEL = { "Shadbala (rupas)": "Planet strength score", "Vimshopaka (of 20)": "Strength across divisional charts (of 20)", "Ishta minus kashta": "Good minus hard results", Jaimini: "Soul planet and image points",
      "Deeptadi states": "Planet moods", "Rays (rashmi)": "Rays", "Abda and masa lords": "Year and month lords", "Conditional dashas that apply": "Other period systems that apply", "Kalachakra dasha": "Sign-based period (birth-star count)",
      "Narayana dasha": "Sign-based period (events)", "Ashtottari dasha": "108-year period system", "SAV, houses 9-12": "Total point scores, houses 9 to 12", "Badhaka lord": "Obstruction planet", "House strength (bhava bala)": "House strength", "Gulika": "Hidden-delay point (gulika)" };
    const walkU = v => typeof v === "string" ? unsrc(v) : Array.isArray(v) ? v.map(walkU) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, ["t", "tone", "kind"].includes(k) ? x : walkU(x)])) : v;
    for (const s of S) { s.title = unsrc(s.title); s.basis = ""; s.blocks = s.blocks.map(b => { const nb = walkU(b); if (nb.t === "kv") nb.rows = nb.rows.map(r => [CALC_LABEL[r[0]] || unsrc(r[0]), r[1]]); return nb; }); }
    for (const s of S) { const out = []; for (const b of s.blocks) { const words = b.t === "table" ? b.rows.reduce((n, r) => n + r.join(" ").split(" ").length, 0) / Math.max(1, b.rows.length) : 0, per = words > 30 ? 4 : words > 14 ? 6 : 10;
      if (b.t === "table" && b.rows.length > per) { const n = Math.ceil(b.rows.length / per), sz = Math.ceil(b.rows.length / n); for (let i = 0; i < b.rows.length; i += sz) out.push(Object.assign({}, b, { rows: b.rows.slice(i, i + sz) })); } else out.push(b); } s.blocks = out; }
    return R;
  }
  for (const s of S) { s.ord = s.id === "remedies" && inp.scope !== "complete" ? 85 : PLAN[s.id][0]; s.ch = PLAN[s.id][1]; }
  if (input.problems && input.problems.mode === "stop") {     // crisis: the rest of the reading waits
    for (let i = S.length - 1; i >= 0; i--) if (!["identity", "questions"].includes(S[i].id)) S.splice(i, 1);
  }
  S.sort((a, b) => a.ord - b.ord); R.chapters = inp.scope === "transition" ? Object.assign({}, CHAPTERS, { b: ["From " + inp.year + " into " + (inp.year + 1), "साल का बदलाव"] }) : CHAPTERS;
  return R;
}
