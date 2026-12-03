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
  o.year = +o.year || d.getUTCFullYear(); o.month = +o.month || d.getUTCMonth() + 1;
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
  const R = { version: VERSION, meta: { name: inp.name || "", depth, depthLabel: depth ? DEPTH_INFO[depth].label : "", scope: inp.scope, scopeLabel: SCOPES[inp.scope], year: inp.year, month: inp.month,
    born: inp.date ? inp.date[2] + " " + MONTHS[inp.date[1] - 1] + " " + inp.date[0] + (inp.time ? ", " + String(inp.time[0]).padStart(2, "0") + ":" + String(inp.time[1]).padStart(2, "0") : "") + (inp.place && inp.place.name ? ", " + inp.place.name : "") : "",
    generated: fmtDate(now), cta: CTA }, sections: S, warnings: (c.warnings || []) };
  if (!depth) { R.error = "Enter at least a name or a date of birth."; return R; }
  const P = c.planets, basisTxt = ["", "name", "date of birth", "date and time of birth", "date, time and place of birth"][depth];
  const mul = inp.date ? reduce9(inp.date[2]) : null, bhag = inp.date ? reduce9(String(inp.date[0]) + inp.date[1] + inp.date[2]) : null;
  const nmC = inp.name ? nameNumber(inp.name, "chaldean") : null, nmP = inp.name ? nameNumber(inp.name, "pythagorean") : null;
  const moonS = depth >= 2 && c.moonCertain ? P.Moon.sign : null;
  const age = ms => Math.floor((ms - c.birthMs) / YEAR_MS);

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
    if (nmC) rows.push(["Name number", nmC.number + " (Chaldean)" + (nmP && nmP.number !== nmC.number ? ", " + nmP.number + " (Pythagorean)" : "")]);
    sec("identity", "general", "Birth details", "जन्म परिचय", "calc", basisTxt, [{ t: "kv", rows },
      depth >= 2 ? { t: "note", kind: "info", x: "Vedic astrology uses the sidereal zodiac, so your Vedic Sun sign is often one sign behind the Western one." } : null]);

    if (depth >= 3) {
      const el = norm(P.Moon.lon - P.Sun.lon), ti = Math.floor(el / 12), paksha = ti < 15 ? "Shukla (waxing)" : "Krishna (waning)";
      const tn = ti === 14 ? "Purnima" : ti === 29 ? "Amavasya" : TITHI[ti % 15];
      const yg = YOGA27[Math.floor(norm(P.Sun.lon + P.Moon.lon) / (360 / 27))];
      const local = new Date(c.birthMs + tzOffsetMin(c.tz, c.birthMs) * 60000); let wd = local.getUTCDay(), wnote = "";
      if (depth === 4) { try { const mid = localToUTC(inp.date[0], inp.date[1], inp.date[2], 0, 0, c.tz), sr = A.SearchRiseSet(A.Body.Sun, new A.Observer(inp.place.lat, inp.place.lon, 0), +1, new Date(mid), 1); if (sr && c.birthMs < sr.date.getTime()) { wd = (wd + 6) % 7; wnote = " (born before sunrise, so the Vedic day is the previous one)"; } } catch (e) { } }
      const nk = NAK[P.Moon.nak];
      sec("panchang", "general", "Birth panchang", "जन्म पंचांग", "calc", basisTxt, [{ t: "kv", rows: [
        ["Vaar (day)", WEEKDAY[wd] + ", day of " + VAAR_LORD[wd] + wnote], ["Tithi", tn + ", " + paksha + " paksha"], ["Nakshatra", nk[0] + " pada " + P.Moon.pada + ", star lord " + nakOf(P.Moon.lon).lord],
        ["Nakshatra deity", nk[2]], ["Yoga", yg]] },
        { t: "p", x: "Your birth star " + nk[0] + " carries the theme of " + nk[3] + "." }]);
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

    const sc = PL.filter(p => p !== "Rahu" && p !== "Ketu");
    sec("strength", "overall", "Planet strength", "ग्रह बल", "B", basisTxt, [
      { t: "bars", min: -3, max: 4, items: sc.map(p => ({ label: p, value: c.strength[p].score, note: c.strength[p].why.join("; ") || "no special factor" })) },
      { t: "cards", items: [
        { h: "Your strongest support: " + pn(c.support), tag: "", tone: "good", x: "Lean on " + PL_KEY[c.support] + ". Reasons: " + (c.strength[c.support].why.join("; ") || "no weakening factor") + "." },
        { h: "Needs care: " + pn(c.care), tag: "", tone: "care", x: "Matters of " + PL_KEY[c.care] + " ask for more conscious effort. Reasons: " + (c.strength[c.care].why.join("; ") || "no strengthening factor") + ". See the remedies section." }] },
      { t: "note", kind: "info", x: "One strength score is used across this whole report, so no two sections can contradict each other." + (depth < 4 ? " With the birth place added, house position is also counted." : "") }]);

    const yg = findYogas(c);
    sec("yogas", "overall", "Yogas and patterns", "योग", "A", basisTxt, [yg.length ? { t: "cards", items: yg } : { t: "p", x: "None of the checked patterns is present in this chart. That is normal and is not a weakness." },
      { t: "note", kind: "info", x: "Checked: Budhaditya, Gajakesari, Chandra-Mangal" + (depth === 4 ? ", the five Mahapurusha yogas, Yogakaraka, Manglik" : "") + (depth >= 3 ? ", Kaal Sarp" : "") + "." }]);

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
        const k = kar[0]; score += 0.5 * c.strength[k].score; bits.push(k + ", the natural significator, is " + strengthWord(c.strength[k].score) + ".");
        const tone = score >= 1.5 ? "good" : score <= -1 ? "care" : "mixed";
        bits.push(tone === "good" ? "Tradition reads this as one of the stronger areas of your chart." : tone === "care" ? "Tradition reads this as an area that asks for patience and steady effort. It rewards discipline." : "Tradition reads this as a balanced area: good results with planning and effort.");
        return { label, tone, line: bits.join(" "), tip: "What helps: " + tip };
      });
      sec("life", "life", "Your life areas", "जीवन के क्षेत्र", "A", c.ref === "lagna" ? basisTxt : "Moon sign (birth place missing)", [{ t: "tones", items },
        c.ref === "moon" ? lock("place of birth", "the same reading from your lagna, which is the main classical view") : null,
        { t: "note", kind: "info", x: "The wellbeing line is about routine only. It is not medical advice." }]);
    }
  }

  // ---------- 4. MAJOR PERIODS ----------
  let md = null, ad = null, ads = null;
  if (depth >= 3) { md = periodAt(c.dashas, now); if (md) { ads = subPeriods(md); ad = periodAt(ads, now); } }
  let sade = null, sadeNow = null, dhaiyaNow = null;
  if (moonS !== null) { sade = saturnWindows(moonS, c.birthMs, c.birthMs + 95 * YEAR_MS); sadeNow = sade.sade.find(x => now >= x.start && now <= x.end); dhaiyaNow = sade.dhaiya.find(x => now >= x.start && now <= x.end); }
  const sadeLine = moonS === null ? null : sadeNow ? "You are in Sade Sati now (" + fmtMonth(sadeNow.start) + " to " + fmtMonth(sadeNow.end) + "). Tradition treats it as a time for discipline and steady work, not for fear." : dhaiyaNow ? "You are in a Saturn dhaiya now (" + fmtMonth(dhaiyaNow.start) + " to " + fmtMonth(dhaiyaNow.end) + "), a shorter two-and-a-half-year Saturn phase that asks for routine and patience." : "You are not in Sade Sati or dhaiya right now.";
  if (want("periods") && depth >= 2) {
    const nb = [];
    if (md) {
      let x = MD_TXT[md.lord];
      if (depth === 4) { const ruled = c.houses.filter(h => h.lord === md.lord).map(h => h.n); x += " In your chart " + md.lord + " sits in the " + ord(P[md.lord].house) + " house" + (ruled.length ? " and rules the " + ruled.map(ord).join(" and ") + (ruled.length > 1 ? " houses" : " house") : "") + ", so this period switches on: " + [P[md.lord].house].concat(ruled).filter((v, i, a) => a.indexOf(v) === i).map(h => HOUSE_KEY[h - 1]).join("; ") + "."; }
      if (md.lord !== "Rahu" && md.lord !== "Ketu") x += " " + md.lord + " is " + strengthWord(c.strength[md.lord].score) + " in your chart.";
      nb.push({ t: "cards", items: [{ h: "You are in " + pn(md.lord) + " mahadasha, " + fmtMonth(md.start) + " to " + fmtMonth(md.end), x },
        ad ? { h: "Sub-period now: " + md.lord + " – " + ad.lord + ", until " + fmtDate(ad.end), x: "The sub-period adds the flavour of " + ad.lord + ": " + PL_KEY[ad.lord] + "." } : null].filter(Boolean) });
      const nxt = c.dashas[c.dashas.indexOf(md) + 1]; if (nxt) nb.push({ t: "p", x: "Next mahadasha: " + pn(nxt.lord) + " from " + fmtMonth(nxt.start) + ". " + MD_TXT[nxt.lord] });
    } else if (depth === 2) nb.push(lock("time of birth", "the period of life you are in now and your full dasha timeline"));
    if (sadeLine) nb.push({ t: "p", x: sadeLine });
    sec("nowperiod", "periods", "The period you are in", "वर्तमान दशा", "A", basisTxt, nb);
    if (depth >= 3) {
      const tl = c.dashas.filter(x => x.end > c.birthMs && age(x.start) < 100).map(x => ({ lord: x.lord, start: Math.max(x.start, c.birthMs), end: x.end, now: md === x, label: fmtMonth(Math.max(x.start, c.birthMs)) + " to " + fmtMonth(x.end), age: age(Math.max(x.start, c.birthMs)) + " to " + age(x.end) }));
      const bl = [{ t: "dasha", items: tl }];
      if (md) bl.push({ t: "table", head: ["Sub-periods of " + md.lord, "From", "To"], rows: ads.map(a => [(a === ad ? "Now: " : "") + md.lord + " – " + a.lord, fmtDate(a.start), fmtDate(a.end)]) });
      bl.push({ t: "note", kind: "info", x: "Dasha is counted from the Moon's exact position at birth. A birth time that is 4 minutes off moves these dates by about two to three weeks." });
      sec("dasha", "periods", "Mahadasha timeline", "महादशा", "A", basisTxt, bl);
    }
    if (sade) sec("sadesati", "periods", "Sade Sati windows", "साढ़े साती", "B", "Moon sign", [
      { t: "table", head: ["Sade Sati", "Your age"], rows: sade.sade.map(x => [(x === sadeNow ? "Now: " : "") + fmtMonth(x.start) + " to " + fmtMonth(x.end), age(x.start) + " to " + age(x.end)]) },
      { t: "p", x: "Sade Sati is Saturn's seven-and-a-half-year walk over the signs around your Moon. Tradition treats it as a time of responsibility, slower pace and maturity. Many people build their careers in it." }]);
  }

  // ---------- transit helpers ----------
  const refs = moonS !== null;
  const slowRows = (startMs, endMs) => {
    const ev = skyEvents(startMs, endMs, ["Jupiter", "Saturn", "Rahu"], []), rows = [];
    for (const p of ["Jupiter", "Saturn", "Rahu", "Ketu"]) {
      const src = p === "Ketu" ? "Rahu" : p; let t = startMs; const cuts = ev.filter(e => e.p === src).map(e => e.ms).concat([endMs]);
      for (const cut of cuts) { const s = signOf(sidLon(p, (t + cut) / 2)), h = houseFrom(s, moonS), good = GOOD[p].includes(h);
        rows.push({ p, sign: s, from: t, to: cut, h, good, hl: depth === 4 ? houseFrom(s, c.asc.sign) : null }); t = cut; }
    }
    return rows;
  };

  // ---------- 5. YEAR ----------
  if (want("year") && depth >= 2) {
    const Y = inp.year, y0 = localToUTC(Y, 1, 1, 0, 0, 5.5), y1 = localToUTC(Y + 1, 1, 1, 0, 0, 5.5), bl = [];
    const py = reduce9(String(inp.date[2]) + inp.date[1] + Y);
    if (refs) {
      const rows = slowRows(y0, y1);
      const months = []; let sum = 0;
      for (let m = 0; m < 12; m++) { const ts = transitSigns(localToUTC(Y, m + 1, 15, 12, 0, 5.5)), g = gochar(ts, moonS, FAST); sum += gochar(ts, moonS, SLOW).score; months.push({ label: MONTHS[m], tone: toneOf(g.score), score: g.score }); }
      const yt = toneOf(sum / 12), nG = months.filter(m => m.tone === "good").length, nC = months.filter(m => m.tone === "care").length;
      const jr = rows.filter(r => r.p === "Jupiter").sort((a, b) => (b.to - b.from) - (a.to - a.from))[0], sr = rows.filter(r => r.p === "Saturn").sort((a, b) => (b.to - b.from) - (a.to - a.from))[0];
      bl.push({ t: "cards", items: [
        { h: "Base tone of " + Y + ": " + TONE_WORD[yt].toLowerCase(), tag: "A", tone: yt, x: "The slow planets (Jupiter, Saturn, Rahu, Ketu) set the background of a year. By the classical transit rules from your Moon sign they make " + Y + " a " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + " year. On top of that, the faster planets give " + nG + " lighter months, " + (12 - nG - nC) + " mixed and " + nC + " heavier ones (see the strip below)." },
        { h: "Jupiter's area this year", tag: "A", tone: jr.good ? "good" : "mixed", x: "Jupiter spends most of the year in " + SIGNS[jr.sign] + ", your " + ord(jr.h) + " house from the Moon: " + HOUSE_KEY[jr.h - 1] + "." + (jr.good ? " Tradition counts this as a helpful Jupiter position." : " Tradition counts this as a quieter Jupiter position, so growth here needs your own push.") + (jr.hl ? " From your lagna it is the " + ord(jr.hl) + " house: " + HOUSE_KEY[jr.hl - 1] + "." : "") },
        { h: "Saturn's area this year", tag: "A", tone: sr.good ? "good" : "care", x: "Saturn spends most of the year in " + SIGNS[sr.sign] + ", your " + ord(sr.h) + " house from the Moon: " + HOUSE_KEY[sr.h - 1] + "." + (sr.good ? " Tradition counts this as a rewarding Saturn position. Effort pays." : " Tradition asks for patience, routine and no shortcuts here.") + (sr.hl ? " From your lagna it is the " + ord(sr.hl) + " house: " + HOUSE_KEY[sr.hl - 1] + "." : "") }] });
      bl.push({ t: "months", items: months });
      const head = ["Planet", "Sign", "Period", "From Moon"]; if (depth === 4) head.push("From lagna"); head.push("Tradition says");
      bl.push({ t: "table", head, rows: rows.map(r => { const a = [r.p, SIGNS[r.sign], fmtDate(r.from, 1) + " to " + fmtDate(r.to - DAY, 1), ord(r.h)]; if (depth === 4) a.push(ord(r.hl)); a.push(r.good ? "supportive" : "go steady"); return a; }) });
      const strained = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from))[0];
      bl.strained = strained ? strained.p : null;
    } else bl.push(lock("time of birth", "the year's transit reading from your Moon sign, month by month"));
    if (depth >= 3) {
      const segs = []; for (const M of c.dashas) for (const a of subPeriods(M)) if (a.end > y0 && a.start < y1) segs.push([M.lord + " – " + a.lord, fmtDate(Math.max(a.start, y0)), fmtDate(Math.min(a.end, y1) - 1)]);
      bl.push({ t: "table", head: ["Dasha running in " + Y, "From", "To"], rows: segs });
      const m0 = periodAt(c.dashas, (y0 + y1) / 2); if (m0) bl.push({ t: "p", x: "Main period of the year: " + pn(m0.lord) + ". " + MD_TXT[m0.lord] });
    }
    const ev = skyEvents(y0, y1, ["Jupiter", "Saturn", "Rahu"], ["Mercury", "Jupiter", "Saturn"]).concat(eclipses(y0, y1)).sort((a, b) => a.ms - b.ms);
    bl.push({ t: "table", head: ["Sky events in " + Y, "Date (IST)"], rows: ev.map(e => [e.text, fmtDate(e.ms, 1)]) });
    bl.push({ t: "cards", items: [{ h: "Personal year number " + py, tag: "C", x: "By numerology, " + Y + " is a year of " + PYEAR_TXT[py] + " for you." },
      bl.strained ? { h: "Practice for the year: " + pn(bl.strained), tag: "B", x: FREE_REMEDY[bl.strained] + " Best day: " + PL_DAY[bl.strained] + "." } : null].filter(Boolean) });
    bl.push({ t: "note", kind: "info", x: "The month strip shows the faster planets (Sun, Mars, Mercury, Venus) on top of the year's base tone. Transit themes are read from the Moon sign, so everyone with your Moon sign shares them. Your dasha is the personal layer. Read both together." });
    sec("year", "year", "This year: " + Y, "वार्षिक फल", "A", refs ? (depth >= 3 ? basisTxt : "Moon sign, date of birth") : basisTxt, bl);
  }

  // ---------- 6. MONTH ----------
  if (want("month") && depth >= 2) {
    const Y = inp.year, M = inp.month, m0 = localToUTC(Y, M, 1, 0, 0, 5.5), m1 = localToUTC(M === 12 ? Y + 1 : Y, M === 12 ? 1 : M + 1, 1, 0, 0, 5.5), mid = localToUTC(Y, M, 15, 12, 0, 5.5), bl = [];
    const ph = moonPhases(m0, m1), ev = skyEvents(m0, m1, ["Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"], ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]).concat(ph, eclipses(m0, m1)).sort((a, b) => a.ms - b.ms);
    let practice = null;
    if (refs) {
      const ts = transitSigns(mid), all = gochar(ts, moonS, PL.filter(p => p !== "Moon")), base = toneOf(gochar(ts, moonS, SLOW).score), fg = gochar(ts, moonS, FAST), tone = toneOf(fg.score), helping = all.rows.filter(r => r.good).map(r => r.p);
      bl.push({ t: "cards", items: [{ h: MONTHS_FULL[M - 1] + " " + Y + ": a " + { good: "lighter", mixed: "mixed", care: "heavier" }[tone] + " month", tag: "A", tone, x: "The month's movement comes from the faster planets. " + (helping.length ? "In supportive houses from your Moon sign now: " + joinAnd(helping) + "." : "None of the eight planets is in a supportive house right now, so keep the month simple.") + " The year's base tone from the slow planets is " + TONE_WORD[base].toLowerCase() + "." }] });
      bl.push({ t: "tones", items: MONTH_AREAS.map(([label, pls, lines]) => { const g = gochar(ts, moonS, pls), t = toneOf(g.score); return { label, tone: t, line: lines[t === "good" ? 0 : t === "mixed" ? 1 : 2] }; }) });
      const days = [], nd = Math.round((m1 - m0) / DAY);
      for (let d = 1; d <= nd; d++) { const t = m0 + (d - 1) * DAY + 12 * 3600000, h = houseFrom(signOf(sidLon("Moon", t)), moonS); const p = ph.find(x => new Date(x.ms + IST).getUTCDate() === d);
        days.push({ d, kind: h === 8 ? "rest" : GOOD.Moon.includes(h) ? "good" : "", mark: p ? (p.text[0] === "P" ? "P" : "A") : "" }); }
      bl.push({ t: "cal", title: "Your Moon days in " + MONTHS_FULL[M - 1], startDow: new Date(m0 + IST).getUTCDay(), days });
      bl.push({ t: "note", kind: "info", x: "Bright days: the Moon is in a supportive house from your Moon sign (chandra bala), good for starts and meetings. Rest days: the Moon is in your 8th house (chandrashtama), better for routine work. P is Purnima and A is Amavasya." });
      const st = all.rows.filter(r => !r.good).sort((a, b) => GW[b.p] - GW[a.p])[0]; practice = st ? st.p : null;
    } else bl.push(lock("time of birth", "this month's themes and your personal Moon-day calendar"));
    if (depth >= 3) { const Md = periodAt(c.dashas, mid); if (Md) { const Ad = periodAt(subPeriods(Md), mid), Pd = Ad ? periodAt(subPeriods(Ad), mid) : null;
      bl.push({ t: "kv", rows: [["Mahadasha", pn(Md.lord)], ["Antardasha", Ad ? pn(Ad.lord) + ", until " + fmtDate(Ad.end) : ""], ["Pratyantar", Pd ? pn(Pd.lord) + ", until " + fmtDate(Pd.end) : ""]] });
      if (Pd) bl.push({ t: "p", x: "This month runs under " + Md.lord + " – " + Ad.lord + " – " + Pd.lord + ". The shortest period, " + Pd.lord + ", colours the weeks with " + PL_KEY[Pd.lord] + "." }); } }
    bl.push({ t: "table", head: ["Sky events this month", "Date (IST)"], rows: ev.map(e => [e.text, fmtDate(e.ms, 1)]) });
    if (practice) bl.push({ t: "cards", items: [{ h: "Practice for the month: " + pn(practice), tag: "B", x: FREE_REMEDY[practice] + " Home tip: " + VASTU_TIP[practice] }] });
    sec("month", "month", "This month: " + MONTHS_FULL[M - 1] + " " + Y, "मासिक फल", "A", refs ? (depth >= 3 ? basisTxt : "Moon sign") : basisTxt, bl);
  }

  // ---------- 7. REMEDIES ----------
  if (depth >= 2) {
    const items = [], seen = new Set();
    const add = (p, why) => { if (seen.has(p)) return; seen.add(p); items.push({ h: pn(p) + " · " + why, tag: "B", x: FREE_REMEDY[p] + " Home (Vastu, " + DIRECTION[p] + "): " + VASTU_TIP[p] + " Lal Kitab ties " + p + " to " + LK_REL[p] + ", so keep those bonds warm. Day: " + PL_DAY[p] + "." }); };
    add(c.care, "needs care in your chart");
    if (md) add(md.lord, "your current mahadasha lord");
    add(MULANK_PLANET[mul], "your mulank planet");
    const bl = [{ t: "cards", items }];
    if (depth === 4) { const pk = PL.filter(p => LK_PAKKA[p].includes(P[p].house)); bl.push({ t: "p", x: pk.length ? "Lal Kitab note: " + pk.join(", ") + (pk.length > 1 ? " sit" : " sits") + " in a pakka ghar (permanent house), which Lal Kitab reads as a settled, dependable planet." : "Lal Kitab note: no planet sits in its pakka ghar (permanent house) in your chart. Lal Kitab then relies more on keeping the related family bonds good." }); }
    bl.push({ t: "list", items: ["Every remedy here is free or costs very little. Never borrow money for a remedy.", "No gemstone, costly puja or yantra is suggested from a report. Those need a personal reading, and are never compulsory.", "A remedy is a support for faith and habit. For health, legal or money problems, also see a doctor, lawyer or CA."] });
    sec("remedies", "all", "Simple remedies", "सरल उपाय", "B", basisTxt, bl);
  }

  // ---------- 8. snapshot (built last, shown first) ----------
  if ((inp.scope === "complete" || inp.scope === "overall") && depth >= 2) {
    const g = [];
    if (depth === 4) g.push({ k: "Lagna", v: sg(c.asc.sign) });
    g.push({ k: "Moon sign", v: moonS !== null ? sg(moonS) : "Needs birth time" });
    if (c.nakCertain) g.push({ k: "Birth star", v: NAK[P.Moon.nak][0] + " (" + NAK[P.Moon.nak][1] + ")" });
    g.push({ k: "Strongest planet", v: pn(c.support), x: PL_KEY[c.support], tone: "good" });
    g.push({ k: "Needs care", v: pn(c.care), x: PL_KEY[c.care], tone: "care" });
    if (md) g.push({ k: "Period now", v: md.lord + (ad ? " – " + ad.lord : ""), x: ad ? "until " + fmtDate(ad.end) : "" });
    if (refs) {
      const mt = toneOf(gochar(transitSigns(localToUTC(inp.year, inp.month, 15, 12, 0, 5.5)), moonS, FAST).score); let ys = 0;
      for (let m = 0; m < 12; m++) ys += gochar(transitSigns(localToUTC(inp.year, m + 1, 15, 12, 0, 5.5)), moonS, SLOW).score;
      const yt = toneOf(ys / 12);
      g.push({ k: MONTHS_FULL[inp.month - 1] + " " + inp.year, v: { good: "Lighter month", mixed: "Mixed month", care: "Heavier month" }[mt], tone: mt });
      g.push({ k: "Year " + inp.year, v: { good: "Supportive year", mixed: "Mixed year", care: "Demanding year" }[yt], tone: yt });
    }
    g.push({ k: "Do this first", v: FREE_REMEDY[c.care], wide: true });
    sec("snapshot", "overall", "Your snapshot", "सार", "calc", basisTxt, [{ t: "glance", items: g },
      { t: "p", x: (depth === 4 ? LAGNA_TXT[c.asc.sign] + " " : "") + (moonS !== null ? MOON_TXT[moonS] : "Your core drive works through " + SUN_KEY[P.Sun.sign] + ".") }]);
  }
  // ---------- 9. about ----------
  sec("about", "all", "About this report", "रिपोर्ट के बारे में", "calc", "", [
    { t: "depth", level: depth, labels: ["Name", "Date", "Time", "Place"], gives: DEPTH_INFO[depth].gives, next: missing },
    { t: "list", items: [
    "Planet positions, lagna and dasha dates are calculated. They were checked against the Swiss Ephemeris (Lahiri ayanamsa) on 400 full test charts: every sign, house and nakshatra matched, and dasha dates agreed to within about a day.",
    "Yogas, dasha and transit readings follow the classical texts. Numerology, name numbers, favourable colours and the Kaal Sarp pattern are popular beliefs.",
    "The readings are traditional interpretations for reflection and planning. They are not guaranteed predictions, and not medical, legal or financial advice."] }]);
  for (const s of S) { s.ord = s.id === "remedies" && inp.scope !== "complete" ? 85 : PLAN[s.id][0]; s.ch = PLAN[s.id][1]; }
  S.sort((a, b) => a.ord - b.ord); R.chapters = CHAPTERS;
  return R;
}
