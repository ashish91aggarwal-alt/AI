// ================= astro.js : chart maths (checked against Swiss Ephemeris, Lahiri) =================
const D2R = Math.PI / 180, R2D = 180 / Math.PI, DAY = 86400000, YEAR_MS = 365.25 * DAY, IST = 5.5 * 3600000;
const norm = x => ((x % 360) + 360) % 360;
const jdOf = ms => ms / DAY + 2440587.5;
function ayanamsa(jd) { const T = (jd - 2451545) / 36525; return 23.8570924 + 1.396888 * T + 0.0003071 * T * T; }
// nutation in longitude (degrees). Sidereal positions are measured from the mean equinox, so it is removed.
function dpsi(jd) { const T = (jd - 2451545) / 36525, Om = (125.04452 - 1934.136261 * T) * D2R, L = (280.4665 + 36000.7698 * T) * D2R, Lm = (218.3165 + 481267.8813 * T) * D2R; return (-17.2 * Math.sin(Om) - 1.32 * Math.sin(2 * L) - 0.23 * Math.sin(2 * Lm) + 0.21 * Math.sin(2 * Om)) / 3600; }
function tropLon(body, ms) { return A.Ecliptic(A.GeoVector(A.Body[body], A.MakeTime(new Date(ms)), true)).elon; }
function meanNode(jd) { const T = (jd - 2451545) / 36525; return norm(125.0445479 - 1934.1362891 * T + 0.0020754 * T * T + T * T * T / 467441 - T * T * T * T / 60616000); }
function sidLon(p, ms) {
  const jd = jdOf(ms);
  if (p === "Rahu") return norm(meanNode(jd) - ayanamsa(jd));
  if (p === "Ketu") return norm(meanNode(jd) + 180 - ayanamsa(jd));
  return norm(tropLon(p, ms) - dpsi(jd) - ayanamsa(jd));
}
function ascendant(ms, lat, lon) {
  const gast = A.SiderealTime(A.MakeTime(new Date(ms)));
  const ramc = norm(gast * 15 + lon) * D2R, T = (jdOf(ms) - 2451545) / 36525, eps = (23.4392911 - 0.0130042 * T) * D2R;
  const asc = Math.atan2(Math.cos(ramc), -(Math.sin(ramc) * Math.cos(eps) + Math.tan(lat * D2R) * Math.sin(eps))) * R2D;
  return norm(norm(asc) - dpsi(jdOf(ms)) - ayanamsa(jdOf(ms)));
}
function tzOffsetMin(tz, ms) {
  if (typeof tz === "number") return tz * 60;
  ms = Math.floor(ms / 1000) * 1000;
  const f = new Intl.DateTimeFormat("en-US", { timeZone: tz, hourCycle: "h23", year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric" });
  const p = {}; for (const x of f.formatToParts(new Date(ms))) p[x.type] = x.value;
  return (Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour % 24, +p.minute, +p.second) - ms) / 60000;
}
function localToUTC(y, m, d, h, mi, tz) {
  const guess = Date.UTC(y, m - 1, d, h, mi);
  let off = tzOffsetMin(tz, guess); off = tzOffsetMin(tz, guess - off * 60000);
  return guess - off * 60000;
}
const signOf = lon => Math.floor(lon / 30);
const houseFrom = (sign, ref) => ((sign - ref + 12) % 12) + 1;
function nakOf(lon) { const span = 360 / 27, i = Math.floor(lon / span); return { i, pada: Math.floor((lon - i * span) / (span / 4)) + 1, lord: DASHA_SEQ[i % 9] }; }
function d9Sign(lon) { const s = signOf(lon), part = Math.floor((lon - s * 30) / (30 / 9)); return ([0, 9, 6, 3][s % 4] + part) % 12; }
function dignity(p, sign) {
  if (!(p in EXALT)) return "";
  if (EXALT[p] === sign) return "exalted";
  if ((EXALT[p] + 6) % 12 === sign) return "debilitated";
  if (OWN[p].includes(sign)) return "own sign";
  const L = SIGN_LORD[sign];
  if (FRIENDS[p].includes(L)) return "friend's sign";
  if (ENEMIES[p].includes(L)) return "enemy's sign";
  return "neutral sign";
}
function vimshottari(moonLon, birthMs) {
  const span = 360 / 27, idx = Math.floor(moonLon / span), frac = (moonLon - idx * span) / span, li = idx % 9, out = [];
  let start = birthMs - frac * DASHA_YRS[DASHA_SEQ[li]] * YEAR_MS;
  for (let k = 0; k < 10; k++) { const lord = DASHA_SEQ[(li + k) % 9], end = start + DASHA_YRS[lord] * YEAR_MS; out.push({ lord, start, end }); start = end; }
  return out;
}
function subPeriods(p) {
  const i0 = DASHA_SEQ.indexOf(p.lord), len = p.end - p.start, out = []; let s = p.start;
  for (let k = 0; k < 9; k++) { const lord = DASHA_SEQ[(i0 + k) % 9], e = s + len * DASHA_YRS[lord] / 120; out.push({ lord, start: s, end: e }); s = e; }
  return out;
}
const periodAt = (list, ms) => list.find(x => ms >= x.start && ms < x.end) || null;
function transitSigns(ms) { const o = {}; for (const p of PL) o[p] = signOf(sidLon(p, ms)); return o; }
// classical refinements from the deep model when it is available (skill): vedha (obstruction) and Ashtakavarga bindus
let TR = null;
function gocharOne(p, signs, moonSign) {
  const h = houseFrom(signs[p], moonSign); let good = GOOD[p].includes(h), vedha = null;
  if (good && TR && TR.vedha[p] && TR.vedha[p][h]) { const vh = TR.vedha[p][h];
    // a slow planet is obstructed only by slow planets; the fast Moon at one instant is never counted
    for (const o of (SLOW.includes(p) ? SLOW : PL.filter(x => x !== "Moon"))) { if (o === p || TR.no_vedha.some(x => x.includes(o) && x.includes(p)) || !(TR.vedha[o] || o === "Rahu" || o === "Ketu")) continue;
      if (houseFrom(signs[o], moonSign) === vh) { vedha = o; break; } } }
  if (vedha) good = false;
  let relieved = null;                                   // vipareeta vedha: a planet in the paired house relieves a bad position
  if (!good && !vedha && TR && TR.vedha[p]) {
    const pool = SLOW.includes(p) ? SLOW : PL.filter(x => x !== "Moon");
    for (const [gh, vh] of Object.entries(TR.vedha[p])) if (vh === h) for (const o of pool) {
      if (o === p || TR.no_vedha.some(x => x.includes(o) && x.includes(p))) continue;
      if (houseFrom(signs[o], moonSign) === +gh) { relieved = o; break; } }
  }
  if (relieved) good = true;
  const bindus = TR && TR.bav[p] ? TR.bav[p][signs[p]] : null;
  return { p, h, good, vedha, relieved, bindus, v: (good ? 1 : -1) + (bindus === null ? 0 : Math.max(-0.5, Math.min(0.5, (bindus - 4) / 8))) };
}
function gochar(signs, moonSign, planets) {
  let s = 0, w = 0; const rows = [];
  for (const p of planets) { const r = gocharOne(p, signs, moonSign); s += GW[p] * r.v; w += GW[p]; rows.push(r); }
  return { score: s / w, rows };
}
const toneOf = sc => (sc > 0.1 ? "good" : sc < -0.6 ? "care" : "mixed");
const SLOW = ["Jupiter", "Saturn", "Rahu", "Ketu"], FAST = ["Sun", "Mars", "Mercury", "Venus"];
const joinAnd = a => (a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]);
function bisect(fn, a, b, tol) { const fa = fn(a); while (b - a > tol) { const m = (a + b) / 2; if (fn(m) === fa) a = m; else b = m; } return b; }
const speedSign = (p, ms) => { const d = ((sidLon(p, ms + 3600000) - sidLon(p, ms) + 540) % 360) - 180; return d < 0 ? -1 : 1; };
function skyEvents(startMs, endMs, ingressOf, stationOf) {
  const ev = [];
  let prevS = {}, prevV = {};
  for (const p of ingressOf) prevS[p] = signOf(sidLon(p, startMs));
  for (const p of stationOf) prevV[p] = speedSign(p, startMs);
  for (let t = startMs + DAY; t <= endMs; t += DAY) {
    for (const p of ingressOf) { const s = signOf(sidLon(p, t)); if (s !== prevS[p]) { const at = bisect(x => signOf(sidLon(p, x)), t - DAY, t, 3600000); ev.push({ ms: at, kind: "ingress", p, sign: s, text: (p === "Rahu" ? "Rahu enters " + SIGNS[s] + " and Ketu enters " + SIGNS[(s + 6) % 12] : p + " enters " + SIGNS[s]) }); prevS[p] = s; } }
    for (const p of stationOf) { const v = speedSign(p, t); if (v !== prevV[p]) { const at = bisect(x => speedSign(p, x), t - DAY, t, 3600000); ev.push({ ms: at, kind: "station", p, text: p + (v < 0 ? " turns retrograde" : " turns direct") }); prevV[p] = v; } }
  }
  return ev;
}
function moonPhases(startMs, endMs) {
  const out = [];
  for (const [lon, name] of [[0, "Amavasya (new moon)"], [180, "Purnima (full moon)"]]) {
    let t = startMs;
    for (let i = 0; i < 30; i++) { const r = A.SearchMoonPhase(lon, new Date(t), 40); if (!r) break; const ms = r.date.getTime(); if (ms > endMs) break; out.push({ ms, kind: "phase", text: name }); t = ms + 5 * DAY; }
  }
  return out;
}
function eclipses(startMs, endMs) {
  const out = [];
  try {
    let e = A.SearchLunarEclipse(new Date(startMs));
    while (e.peak.date.getTime() <= endMs) { if (e.kind !== "penumbral") out.push({ ms: e.peak.date.getTime(), kind: "eclipse", text: "Lunar eclipse (" + e.kind + ")" }); e = A.NextLunarEclipse(e.peak); }
    let s = A.SearchGlobalSolarEclipse(new Date(startMs));
    while (s.peak.date.getTime() <= endMs) { out.push({ ms: s.peak.date.getTime(), kind: "eclipse", text: "Solar eclipse (" + s.kind + ")" }); s = A.NextGlobalSolarEclipse(s.peak); }
  } catch (e) { /* eclipse search is optional */ }
  return out;
}
function saturnWindows(moonSign, fromMs, toMs) {
  const STEP = 6 * DAY, raw = { sade: [], dhaiya: [] };
  let cur = { sade: null, dhaiya: null };
  for (let t = fromMs; t <= toMs; t += STEP) {
    const rel = (signOf(sidLon("Saturn", t)) - moonSign + 12) % 12;
    const st = { sade: rel === 11 || rel === 0 || rel === 1, dhaiya: rel === 3 || rel === 7 };
    for (const k of ["sade", "dhaiya"]) {
      if (st[k] && !cur[k]) cur[k] = { start: t, end: t };
      else if (st[k]) cur[k].end = t;
      else if (cur[k]) { raw[k].push(cur[k]); cur[k] = null; }
    }
  }
  for (const k of ["sade", "dhaiya"]) if (cur[k]) raw[k].push(cur[k]);
  const merge = (arr, gap) => { const o = []; for (const w of arr) { if (o.length && w.start - o[o.length - 1].end < gap) o[o.length - 1].end = w.end; else o.push({ start: w.start, end: w.end }); } return o; };
  return { sade: merge(raw.sade, 300 * DAY), dhaiya: merge(raw.dhaiya, 300 * DAY) };
}
// ---- dates shown in IST ----
function fmtDate(ms, short) { const d = new Date(ms + IST); return d.getUTCDate() + " " + MONTHS[d.getUTCMonth()] + (short ? "" : " " + d.getUTCFullYear()); }
function fmtMonth(ms) { const d = new Date(ms + IST); return MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear(); }
const reduce9 = n => { while (n > 9) n = String(n).split("").reduce((a, b) => a + +b, 0); return n; };
function nameNumber(name, sys) {
  let tot = 0; for (const ch of name.toUpperCase()) { if (ch < "A" || ch > "Z") continue; tot += sys === "pythagorean" ? ((ch.charCodeAt(0) - 65) % 9) + 1 : (CHALDEAN[ch] || 0); }
  return tot ? { total: tot, number: reduce9(tot), planet: MULANK_PLANET[reduce9(tot)] } : null;
}

// ---- the chart ----
function depthOf(inp) {
  const hasDate = Array.isArray(inp.date) && inp.date.length === 3, hasTime = Array.isArray(inp.time), hasPlace = !!(inp.place && isFinite(inp.place.lat) && isFinite(inp.place.lon));
  if (!hasDate) return inp.name ? 1 : 0;
  return hasTime && hasPlace ? 4 : hasTime ? 3 : 2;
}
function computeChart(inp) {
  const depth = depthOf(inp); if (depth < 2) return { depth };
  const tz = (inp.place && inp.place.tz != null ? inp.place.tz : inp.tz != null ? inp.tz : "Asia/Kolkata");
  const [y, m, d] = inp.date, [h, mi] = inp.time || [12, 0];
  const birthMs = localToUTC(y, m, d, h, mi, tz);
  const c = { depth, tz, birthMs, date: [y, m, d], time: inp.time || null, planets: {}, warnings: [] };
  for (const p of PL) {
    const lon = sidLon(p, birthMs), sign = signOf(lon), nk = nakOf(lon);
    c.planets[p] = { name: p, lon, sign, deg: lon - sign * 30, nak: nk.i, pada: nk.pada, dignity: dignity(p, sign), d9: d9Sign(lon),
      retro: p === "Rahu" || p === "Ketu" ? true : (p === "Sun" || p === "Moon" ? false : speedSign(p, birthMs) < 0) };
    c.planets[p].vargottama = c.planets[p].d9 === sign;
  }
  const sun = c.planets.Sun.lon;
  for (const p of ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]) { const dd = Math.abs(((c.planets[p].lon - sun + 540) % 360) - 180); c.planets[p].combust = dd < 8; }
  const moon = c.planets.Moon;
  c.moonCertain = true; c.nakCertain = true;
  if (depth === 2) {
    const a = sidLon("Moon", localToUTC(y, m, d, 0, 0, tz)), b = sidLon("Moon", localToUTC(y, m, d, 23, 59, tz));
    c.moonCertain = signOf(a) === signOf(b); c.nakCertain = nakOf(a).i === nakOf(b).i;
    c.moonAlt = [signOf(a), signOf(b)]; c.nakAlt = [nakOf(a).i, nakOf(b).i];
    for (const p of ["Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]) {
      const s1 = signOf(sidLon(p, localToUTC(y, m, d, 0, 0, tz))), s2 = signOf(sidLon(p, localToUTC(y, m, d, 23, 59, tz)));
      if (s1 !== s2) { c.planets[p].edge = true; c.warnings.push(p + " changed sign on this day (" + SIGNS[s1] + " to " + SIGNS[s2] + "). Birth time is needed to be sure."); }
    }
  } else {
    const nfrac = (moon.lon % (360 / 27)); if (nfrac < 0.05 || nfrac > 360 / 27 - 0.05) c.warnings.push("The Moon is at the very edge of a nakshatra. A few minutes' error in birth time can change the birth star and the whole dasha timeline. Confirm the time before relying on the periods section.");
    for (const p of PL) { const dg = c.planets[p].deg; if (dg < 0.2 || dg > 29.8) { c.planets[p].edge = true; c.warnings.push(p + " is at the very edge of " + SIGNS[c.planets[p].sign] + " (" + dg.toFixed(2) + "°). A few minutes' error in birth time can move it to the next sign."); } }
  }
  if (depth === 4) {
    const { lat, lon } = inp.place, al = ascendant(birthMs, lat, lon), s = signOf(al), nk = nakOf(al);
    c.asc = { lon: al, sign: s, deg: al - s * 30, nak: nk.i, pada: nk.pada };
    let before = null, after = null;
    for (let k = 1; k <= 130; k++) { if (after === null && signOf(ascendant(birthMs + k * 60000, lat, lon)) !== s) after = k; if (before === null && signOf(ascendant(birthMs - k * 60000, lat, lon)) !== s) before = k; if (before !== null && after !== null) break; }
    c.asc.marginMin = Math.min(before === null ? 999 : before, after === null ? 999 : after);
    if (c.asc.marginMin <= 10) c.warnings.push("The lagna changes sign within " + c.asc.marginMin + " minutes of your birth time. If the recorded time is rough, house-based sections may shift. Confirm the time from a hospital record if you can.");
    c.ref = "lagna"; c.refSign = s;
  } else if (c.moonCertain) { c.ref = "moon"; c.refSign = moon.sign; } else { c.ref = null; }
  if (c.ref) {
    c.houses = [];
    for (let i = 0; i < 12; i++) c.houses.push({ n: i + 1, sign: (c.refSign + i) % 12, lord: SIGN_LORD[(c.refSign + i) % 12], planets: [] });
    for (const p of PL) { const hh = houseFrom(c.planets[p].sign, c.refSign); c.planets[p].house = hh; c.houses[hh - 1].planets.push(p); }
  }
  // strength (one score used everywhere, so sections cannot contradict each other)
  c.strength = {};
  for (const p of PL) {
    const pl = c.planets[p]; let s = 0; const why = [];
    const dv = { exalted: 2, "own sign": 1.5, "friend's sign": 0.5, "enemy's sign": -0.5, debilitated: -2 }[pl.dignity] || 0;
    if (dv) { s += dv; why.push(pl.dignity); }
    if (depth === 4) {
      const hh = pl.house;
      if ([1, 4, 7, 10].includes(hh)) { s += 1; why.push("in an angle house (kendra)"); }
      else if ([5, 9].includes(hh)) { s += 1; why.push("in a trine house (trikona)"); }
      else if ([6, 8, 12].includes(hh)) { if (MALEFIC.has(p) && hh === 6) { s += 0.5; why.push("firm planet in the 6th: fights well"); } else { s -= 1; why.push("in a difficult house (6/8/12)"); } }
      if (MALEFIC.has(p) && (hh === 3 || hh === 11)) { s += 0.5; why.push("in a growth house: improves with time"); }
      if (DIG[p] === hh) { s += 1; why.push("directional strength"); }
    }
    if (pl.vargottama) { s += 0.5; why.push("same sign in navamsa (vargottama)"); }
    if (pl.combust) { s -= 0.5; why.push("close to the Sun (combust)"); }
    c.strength[p] = { score: s, why };
  }
  const order = PL.filter(p => p !== "Rahu" && p !== "Ketu").sort((a, b) => c.strength[b].score - c.strength[a].score);
  c.support = order[0]; c.care = order[order.length - 1];
  if (depth >= 3) { c.dashas = vimshottari(moon.lon, birthMs); }
  return c;
}
