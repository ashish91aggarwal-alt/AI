// ================= mechanism.js : "How each period works" and "Each planet: how it works and how we treat it" =================
// Data from the deep model (astro-engine/engine/planet_mechanism.py via report_pack: K.mechanism, K.period_plan).
// Owner 9 Dec 2026: periods first (dasha, sub-period, pratyantar), then what they do to the chart, then each planet's
// full working (sign, house, lordship, conjunctions, drishti cast and received, dashas it rules) with how we treat it
// (DO / OPTIONAL / LEFT OUT, the reason, the expected result, the channel and the system each remedy comes from).
// No new predictions: period readings are the timeline model's; treatments are the catalogue's; wording is fixed here.

const MX_SYSTEM = l => /^Lal Kitab/.test(l) ? "Lal Kitab" : /^(Rudraksha|Colour and day)/.test(l) ? "Folk tradition" : /^Conduct/.test(l) ? "Jyotish, conduct" : "Jyotish";
const MX_PLAIN = { "money/debt": "money", "marriage/partnership": "marriage", "property/home": "property", "career/job": "career", "disputes/court": "disputes", "foreign": "foreign links", "business": "business", "education": "studies" };
const MX_CARE = /health|mind|children/;
const MX_READ = { "strong good period": "more open", "strong hard period": "asks more care", "active, mixed": "active, mixed", "quiet": "quiet" };
const MX_LEVEL = { mahadasha: "Mahadasha", antardasha: "Sub-period (antardasha)", pratyantar: "Pratyantar" };
// areas shown in period readings: health, mind and children stay care-only (no verdict), so they are never read by period
const MX_AREAS = (prof, keys) => ["money_debt", prof.work === "business" ? "business_loss" : "career_job", "property_home", "legal_dispute", "foreign_travel"]
  .concat(prof.relation === "married" || prof.relation === "committed" ? [] : ["marriage_delay"])
  .filter((a, i, A) => A.indexOf(a) === i && (i < 2 || keys.has(a)));
const MX_KEYMAP = { money_debt: /money|debt|saving|earn|income|kharch/, business_loss: /business|trade/, career_job: /job|career|work/, property_home: /property|home|house/, legal_dispute: /court|legal|case/, foreign_travel: /abroad|foreign|visa/, marriage_delay: /marriage|shaadi/ };

const MX_H = ["", "self", "savings", "effort", "home", "children and learning", "debts and daily work", "marriage and partners", "sudden change", "luck", "career", "gains", "expenses"];
function mechanismChapters(ctx) {
  const { K, P, R, verdict, weekP, faultP, KS, prof, debt, Q, cat, FR_HOUSE, secular, cards } = ctx;
  // Part 1's chosen steps per planet (remedies and daily conduct), so each card shows the same plan as Part 1
  const PLANNED = {}; const addP = (p, t) => { if (!p || !t) return; (PLANNED[p] = PLANNED[p] || []); if (!PLANNED[p].includes(t)) PLANNED[p].push(t); };
  const plOf = t => (String(t || "").match(/\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b/) || [])[1];
  for (const cd of cards || []) { for (const r of cd.rem || []) addP(plOf(r.x) || plOf(r.why), String(r.x || "").replace(/^(Support|Calm|Strengthen|Steady)( the)? \w+: /, ""));
    for (const r of cd.cond || []) addP(plOf(r.why), r.x); }
  const M = K && K.mechanism, PP = K && K.period_plan;
  if (!M || !PP || !M.planets) return [];
  const H = h => "your " + ord(h) + " house (" + FR_HOUSE[h] + ")", Hs = h => ord(h) + " (" + (h === 5 && !/children/.test(FR_HOUSE[5]) ? "learning" : MX_H[h]) + ")";
  const fmtD = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const asked = new Set(); for (const a of (Q.areas || [])) for (const k in MX_KEYMAP) if (MX_KEYMAP[k].test(a.key + " " + (a.title || "").toLowerCase())) asked.add(k);
  const areas = MX_AREAS(prof, asked);
  const roleWord = p => ({ "works for you": "works for you", "works against you": "works against you", "neutral for you": "is neutral for you" })[(KS[p] || {}).role] || "is mixed for you";
  const touchWord = t => ({ helps: "support", presses: "pressure", light: "a light touch" })[t];
  const book = typeof RULEBOOK !== "undefined" ? RULEBOOK.planets : {};
  const persona = p => (book[p] && book[p].persona) || {};
  const rowsOf = p => ((cat && cat.rows) || []).find(r => r.p === p);
  // how we treat a period lord (BPHS: the lord of an adverse period is propitiated; a helpful lord's period is used, not treated)
  const treatPeriod = p => weekP.has(p) ? (secular ? "its step in your plan leads in this period" : "its prayer in your plan leads in this period; keep it on " + ((book[p] || {}).day || "its day"))
    : "as on its card, " + p + " " + (verdict ? verdict(p) : "is kept steady by conduct") + (persona(p).shadow && (faultP.has(p) || (KS[p] || {}).role === "works against you") ? "; watch for " + persona(p).shadow : "");
  const short = p => { const m = M.planets[p]; return p + " sits in your " + Hs(m.house) + (m.owns.length ? ", rules the " + andList(m.owns.map(Hs), ", ") : "") + " and looks at the " + andList(m.casts.map(c => Hs(c.house)), ", ") + "."; };

  const out = [], sec = (id, title, hi, bottom, blocks) => out.push({ id: "fr_" + id, ch: "fr_" + id, title, hi, eyebrow: "Part 2 · Your full reading",
    blocks: [{ t: "p", x: "**Bottom line:** " + bottom }].concat(blocks.filter(Boolean), [{ t: "note", kind: "info", x: PRED_FOOT }]) });

  // A. the periods, three levels, with what each does to the chart
  const rows = PP.rows || [];
  const tbl = { t: "table", head: ["Level", "Planet", "From", "To"], rows: rows.map(r => [MX_LEVEL[r.level].replace(" (antardasha)", "") + (r.running ? ", now" : ""), r.chain.join(" – "), fmtD(r.start), fmtD(r.end)]) };
  const card = r => { const p = r.lord, rd = areas.map(a => [MX_PLAIN[PP.area_names[a]] || PP.area_names[a], r.areas[a] ? r.areas[a].reading : "quiet"]);
    const care = rd.filter(x => x[1] === "strong hard period").map(x => x[0]), open = rd.filter(x => x[1] === "strong good period").map(x => x[0]), mix = rd.filter(x => x[1] === "active, mixed").map(x => x[0]);
    const what = care.length || open.length || mix.length ? [care.length ? "asks more care for " + andList(care, ", ") : null, open.length ? "more open for " + andList(open, ", ") : null, mix.length ? "active but mixed for " + andList(mix, ", ") : null].filter(Boolean).join("; ") : "is quiet for the areas you asked about";
    const pr = r.level === "pratyantar";
    if (r.level === "mahadasha") return "**" + p + " mahadasha** (" + fmtD(r.start) + " to " + fmtD(r.end) + (r.running ? ", now" : "") + "). " + short(p) + " It sets the long theme; its effect on money and work shows through the sub-periods below. **Treat:** " + treatPeriod(p) + ".";
    return "**" + (pr ? r.lord : r.chain.join(" – ")) + "** (" + fmtD(r.start) + " to " + fmtD(r.end) + (r.running ? ", now" : "") + "). " + (pr ? "" : short(p) + " Its role for you: " + ({ "works for you": "helpful", "works against you": "difficult", "neutral for you": "neutral" }[(KS[p] || {}).role] || "mixed") + ". ") + (pr ? cap1(what.replace(/^is /, "")) : "With the other period planets and the slow planets, this period " + what)
      + (care.length && (KS[p] || {}).role === "works for you" ? " (from the other period planets and the slow planets, not " + p + ")" : "") + ". **Treat:** " + treatPeriod(p) + "."; };
  const lvl = l => rows.filter(r => r.level === l);
  sec("periodplan", "Your periods and what they do", "दशा और उसका असर", "your periods at three levels, what each one switches on in your chart, and how the plan treats its planet.", [
    { t: "p", x: "**Your periods (Vimshottari dasha).** The mahadasha (main period, many years) sets the long theme, the antardasha (sub-period, months to years) the chapter, and the pratyantar (the period inside a sub-period, weeks to months) the near term. Your lagna is your rising sign; a planet's role for it decides whether it helps or needs care." }, tbl,
    { t: "p", x: "**What each period does.** A period's planet brings forward the houses it sits in, rules and looks at. Each reading combines the three period planets with the slow planets (Jupiter, Saturn, Rahu). Health, mind and children are never read by period." },
    { t: "list", items: lvl("mahadasha").concat(lvl("antardasha")).map(card) },
    { t: "p", x: "**Pratyantars (the shorter periods)** inside " + andList(lvl("antardasha").slice(0, 2).map(r => r.lord + "'s sub-period"), " and ") + ". Each planet's full working is in the next chapter." }, { t: "list", items: lvl("pratyantar").map(card) },
    debt && rows.some(r => areas.some(a => r.areas[a] && r.areas[a].reading === "strong hard period" && a === "money_debt")) ? { t: "p", x: "**In every period that asks more care for money:** repay on fixed dates and take no new loans." } : null,
    PP.next_mahadasha ? { t: "p", x: "**Next mahadasha:** " + PP.next_mahadasha.lord + " from " + fmtD(PP.next_mahadasha.start) + ". " + short(PP.next_mahadasha.lord) } : null,
    { t: "note", kind: "info", x: "Two layers of timing exist. This chapter reads your periods (dasha), which are personal. Month tones read from the planets' movement over your Moon sign are shared by everyone with your Moon sign. If a month reads lighter inside a period that asks more care, use that month to repay and tidy up, not to expand." },
    debt ? { t: "note", kind: "warn", x: "Never borrow, invest or stock up because of any period in this report." } : null]);

  // B. each planet: how it works, and how we treat it
  const ORDER = PL.slice().sort((a, b) => (weekP.has(b) - weekP.has(a)) || (faultP.has(b) - faultP.has(a)));
  const blocks = [{ t: "p", x: "**How to read this.** Each planet: how it behaves, what it touches (houses it rules, planets with it, its look or drishti), the periods it runs, how we treat it (with the system each step comes from), what to expect and the channel." },
    { t: "p", x: "**Drishti (a planet's look).** Every planet looks at the 7th sign from itself. Mars also looks at the 4th and 8th, Jupiter at the 5th and 9th, Saturn at the 3rd and 10th (BPHS 26). Rahu and Ketu are given the 5th and 9th by common practice; the texts differ. A planet with a helpful role supports what it looks at; one with a difficult role presses on it." }];
  for (const p of ORDER) { const m = M.planets[p], pe = persona(p), r = rowsOf(p) || { L: [] }, d = m.dashas;
    const dig = P[p] && P[p].dignity ? { exalted: ", exalted", debilitated: ", in its weakest sign", own: ", in its own sign", moolatrikona: ", in its own sign" }[P[p].dignity] || "" : "";
    const why = ((KS[p] || {}).why || []).filter(w => !/pushkara|lucky degree|both sides/i.test(w));
    const behave = cap1(m.sign) + dig + ", your " + Hs(m.house) + (m.retrograde && !["Rahu", "Ketu"].includes(p) ? ", retrograde" : "") + "; " + "strength " + ((KS[p] || {}).word || "average") + (why.length ? " (" + why.join("; ") + ")" : "") + "; role for your rising sign: " + ({ "works for you": "helpful", "works against you": "difficult, so it needs care", "neutral for you": "neutral" }[(KS[p] || {}).role] || "mixed") + "." + ((KS[p] || {}).role === "works for you" && faultP.has(p) ? " Even so, its placement presses on your questions, so its card treats it with care." : "");
    const look = "Looks at your " + andList(m.casts.map(c => Hs(c.house) + (c.planets.length ? " with " + andList(c.planets, ", ") : "")), ", ") + (p === "Rahu" || p === "Ketu" ? " (common practice)" : "") + ": " + touchWord(m.tone) + ".";
    const touch = (m.owns.length ? "Rules your " + andList(m.owns.map(Hs), ", ") + ". " : "Rules no house; acts through its house and companions. ") + (m.joined.length ? "Sits with " + andList(m.joined, ", ") + ". " : "") + look
      + (m.received.length ? " Looked at by " + andList(m.received.map(x => x.from + " (" + touchWord(x.tone) + ")"), ", ") + "." : "") + (m.areas.filter(a => !MX_CARE.test(a.name)).length ? " Most involved in " + andList(m.areas.filter(a => !MX_CARE.test(a.name)).map(a => MX_PLAIN[a.name] || a.name), ", ") + "." : "");
    const runs = [d.mahadasha ? "mahadasha " + fmtD(d.mahadasha.start) + " to " + fmtD(d.mahadasha.end) + (d.mahadasha.running ? " (now)" : "") : null]
      .concat(d.antardashas.map(a => "sub-period " + fmtD(a.start) + " to " + fmtD(a.end) + (a.running ? " (now)" : "")))
      .concat(d.pratyantars.map(a => "pratyantar " + fmtD(a.start) + " to " + fmtD(a.end) + (a.running ? " (now)" : ""))).filter(Boolean);
    const planned = (PLANNED[p] || []).map(t => t.replace(/\.$/, "") + " [" + (/chalisa|prayer|stotra|mantra|namah|hridayam|arghya|worship/i.test(t) ? "Jyotish" : /lal kitab/i.test(t) ? "Lal Kitab" : "Jyotish, conduct") + "]");
    const extra = r.L.filter(l => l[1] === "DO" && !planned.some(x => x.toLowerCase().includes(l[0].replace(/^(Prayer|Conduct): /, "").split(/[ (;]/)[0].toLowerCase()))).map(l => l[0].replace(/^(Prayer|Conduct): /, "") + " [" + MX_SYSTEM(l[0]) + "]");
    const DO = planned;
    const opt = book[p] && book[p].vastu_tip ? book[p].vastu_tip.replace(/\.?$/, "").replace(/\. .*$/, "") + " [Vastu, optional]" : null;
    const nOut = r.L.filter(l => l[1] === "LEFT OUT").length;
    const dos = DO.length, chan = [...new Set(DO.map(t => /\[Jyotish\]/.test(t) ? "prayer" : /Lal Kitab/.test(t) ? "Lal Kitab practice" : "conduct"))];
    const sh = pe.shadow ? pe.shadow.split(",")[0] : "";
    const expect = pe.shadow && pe.gift ? "tradition reads steady practice as turning " + pe.shadow + " into " + pe.gift + (dos ? "; day-30 check: plan steps kept on 20 of 30 days, and less " + sh + "?" : "; nothing in your plan to check for it") : "kept as it is";
    blocks.push({ t: "h4", x: p + " (" + PL_HI[p] + ")", sub: verdict(p) },
      { t: "list", items: ["**Behaves:** " + behave, "**Touches:** " + touch, "**Runs:** " + (runs.length ? andList(runs, "; ") + "." : "no period of its own in the coming years."),
        "**We treat it:** " + verdict(p) + "." + (DO.length ? " In your plan (Part 1): " + DO.join("; ") + "." : "") + (extra.length ? " Other traditional options: " + extra.join("; ") + "." : "") + (opt ? " Optional: " + opt + "." : "") + (pe.shadow ? " Don't: " + pe.shadow + "." : "") + (nOut ? " Left out: " + nOut + " usual remedies, each with its reason in \"Every remedy, planet by planet\"." : ""),
        "**Expect:** " + expect + (/\?$/.test(expect) ? "" : ".") + " **Channel:** " + (chan.length ? andList(chan, ", ") : "none needed") + "."].map(x => secular ? x.replace(/Lal Kitab/g, "folk tradition") : x) }); }
  blocks.push({ t: "note", kind: "info", x: M.note + (secular ? "" : " Systems named: Jyotish (BPHS, Phaladeepika), Lal Kitab and Vastu are traditions; colours and rudraksha are folk beliefs; numerology (in \"Your numbers\") gives habits only, never a planet remedy.") + " None of it replaces a doctor, lawyer or financial adviser." });
  sec("mechanism", "Each planet: how it works and how we treat it", "हर ग्रह: कैसे काम करता है और उपाय", "every planet's place, the houses and planets it rules, sits with and looks at (drishti), the periods it runs, and how the plan treats it.", blocks);
  return out;
}
