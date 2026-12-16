// ================= fullread.js : Part 2 "Your full reading" (owner 8 Dec 2026: one long report, like AstroSage) =================
// Design: reviews/2026-12-full-report/DESIGN.md (reviewed). Rules built in, not left to style:
//  - one verdict per planet and area, taken from the plan's own decision (balance layer and Part 1 cards): Part 2 never
//    contradicts Part 1;
//  - debt guard: when the client has loans, every money-positive line carries "after the loans are cleared; never a
//    reason to borrow", and no month is just "Good" for money;
//  - no death, disease, accident, divorce, conception or health timing; no gems or costly pujas advised;
//  - a "not a guarantee" footer under every prediction chapter.
// Text tables are plain-language summaries of classical meanings (BPHS ch. 3-4 for signs and lagnas, Phaladeepika 9
// for the Moon, common nakshatra lore after Brihat Samhita / Muhurta Chintamani for star natures). Our own words.

const FR_LAGNA = [
  "Aries rising: quick, brave and direct. You start things fast and like to lead. Money comes through your own drive and initiative; it also goes fast when you act in a hurry. Work that rewards action suits you: your own venture, sales, property, sport or technical work. Watch: impatience and decisions made in anger.",
  "Taurus rising: steady, patient and practical, with an eye for quality and comfort. You build slowly and keep what you build. Money grows through patience, saving and trade in goods. Work in finance, food, fashion, design, land or anything that needs reliability suits you. Watch: stubbornness and comfort spending.",
  "Gemini rising: quick-minded, talkative and curious. You learn fast and juggle many things. Money comes through communication, trade, contacts and skill with numbers or words. Work in sales, media, teaching, writing, IT or brokerage suits you. Watch: scattered effort and too many deals at once.",
  "Cancer rising: caring, protective and sensitive, close to family and home. You read people's moods well. Money grows through steady service, property, food or anything that looks after people. Watch: mood-led spending and taking on others' worries.",
  "Leo rising: confident, generous and proud, with natural authority. You want to be respected for your own work. Money comes through leadership, government links, management or your own name in business. Watch: ego clashes and spending to keep up appearances.",
  "Virgo rising: careful, analytical and service-minded. You notice details others miss. Money comes through skill, accounts, health or service work, trade and planning. Watch: over-thinking, worry and being too critical of yourself.",
  "Libra rising: balanced, charming and fair, at your best in partnership. You value harmony and good taste. Money comes through partnerships, trade, design, fashion, law or anything that needs diplomacy. Watch: indecision, comfort spending and agreeing to keep the peace.",
  "Scorpio rising: intense, private and determined. You go deep and do not give up. Money comes through research, hidden resources, insurance, medicine, engineering or other people's money handled well. Watch: suspicion, secrecy and holding grudges.",
  "Sagittarius rising: open, optimistic and principled, a natural teacher. You like freedom and meaning. Money comes through teaching, advice, law, travel, religion or trade over distances. Watch: over-promising and taking risks on faith.",
  "Capricorn rising: disciplined, practical and ambitious. You rise slowly and steadily through hard work. Money comes through organisation, long-term work, government, manufacturing or land. Watch: rigidity and carrying everything yourself.",
  "Aquarius rising: independent, inventive and fair to all. You think differently and care about groups and causes. Money comes through networks, technology, science or work that serves many people. Watch: detachment and stubborn ideas.",
  "Pisces rising: kind, imaginative and spiritual, with a soft heart. You feel deeply and help easily. Money comes through service, creative work, teaching, healing or foreign links. Watch: being too trusting, lending, and avoiding hard decisions." ];
const FR_MOON = [
  "Moon in Aries: an energetic, impatient mind; feelings flare and pass quickly. You recover fast and like to act on what you feel.",
  "Moon in Taurus (its best sign): a calm, steady mind that values security and comfort. Feelings run deep and change slowly.",
  "Moon in Gemini: a busy, curious mind that needs talk and variety. Restlessness eases when you write things down.",
  "Moon in Cancer (its own sign): a caring, emotional and protective mind, strongly tied to home and mother.",
  "Moon in Leo: a proud, warm and generous mind that needs to be appreciated. Hurt pride is the main source of upset.",
  "Moon in Virgo: an analytical, careful mind that likes order. Worry comes from over-thinking; useful work calms it.",
  "Moon in Libra: a mind that seeks balance, beauty and harmony with others. Conflict unsettles you more than most.",
  "Moon in Scorpio (its weakest sign): an intense, private and deep-feeling mind. Feelings are strong and kept inside; trust is earned slowly.",
  "Moon in Sagittarius: an optimistic, idealistic mind that needs meaning and freedom. Faith and learning lift your mood.",
  "Moon in Capricorn: a practical, reserved and duty-bound mind. You hold feelings back and carry responsibility early.",
  "Moon in Aquarius: an independent, thoughtful mind that cares about people in general and needs its own space.",
  "Moon in Pisces: a sensitive, imaginative and compassionate mind. You absorb others' moods; quiet time restores you." ];
// nakshatra nature (27), our plain summary of the traditional nature and ruling deity's quality
const FR_NAK = [
  "quick to act and quick to help; a healer's and pioneer's energy", "strong-willed, responsible and able to carry heavy loads", "sharp, purifying and direct; strong drive to cut through problems",
  "creative, attractive and growth-minded; loves beauty and comfort", "gentle, curious and searching; always looking for something better", "intense and transforming; storms come before clarity",
  "kind, hopeful and resilient; things return and renew for you", "nourishing and dutiful; a protector and adviser by nature", "deep, clever and persuasive; strong instincts, needs to use them honestly",
  "proud of family and roots; a sense of tradition and authority", "warm, pleasure-loving and creative; enjoys rest and relationships", "loyal, generous and dependable in partnerships and friendship",
  "skilled with the hands, practical and resourceful; craft and dexterity", "artistic and design-minded; likes to build beautiful things", "independent and flexible like the wind; does well in trade and travel",
  "goal-driven and determined; reaches targets step by step", "devoted and friendly; succeeds through cooperation and loyalty", "protective, senior-minded and capable; takes charge in difficulty",
  "goes to the root of things; breaks old patterns to rebuild", "invincible spirit and conviction; persuasive and purposeful", "steady, principled and lasting victory through patience",
  "a good listener and learner; gains through knowledge and connection", "rhythmic, prosperous and musical; does well in groups", "healing and secretive; solves problems others give up on",
  "intense and idealistic; strong willpower for a cause", "calm, wise and deep; good at holding steady in storms", "nourishing and gentle; a guide who helps others safely across" ];
const FR_HOUSE0 = ["", "self, body and nature", "family money, savings and speech", "courage, effort, siblings and skills", "home, mother, property and inner peace",
  "children, learning, intelligence and past merit", "debts, rivals, daily work and routine", "marriage, partners and clients", "sudden events, research, shared money and inner change",
  "luck, father, teachers and dharma", "career, status and public life", "gains, income, friends and wishes", "expenses, foreign lands, sleep and letting go"];
const FR_SIGN_DIG = { exalted: "in its best sign (exalted)", "own sign": "in its own sign", own: "in its own sign", moolatrikona: "in its favourite sign", moolatrikona_sign: "in its favourite sign",
  debilitated: "in its weakest sign", "friend's sign": "in a friendly sign", friend: "in a friendly sign", "enemy's sign": "in an uncomfortable sign", enemy: "in an uncomfortable sign", "neutral sign": "in a neutral sign", neutral: "in a neutral sign" };
// glossary for the few terms Part 2 keeps
const FR_GLOSS = [["Lagna (rising sign)", "the sign rising in the east at birth; it sets all twelve houses"], ["House", "one of twelve life areas counted from the lagna"],
  ["Lord of a house", "the planet that rules the sign in that house"], ["Mahadasha / sub-period", "the long planetary period you are in, and the shorter period inside it"],
  ["Sade Sati", "the 7.5 years when Saturn passes over and around your Moon sign"], ["Yoga", "a classical combination of planets"], ["Retrograde", "a planet that appears to move backwards; tradition reads its results as delayed or reviewed"]];

function fullReading(ctx) {
  const { R, Q, K, prof, cards, groups, week, BAL, hidden, IN, secular } = ctx, c = R.chart || {}, P = c.planets || {};
  const TAGS = new Set((IN && IN.tags) || []);
  if (!c.houses || !c.asc) return [];
  const out = [], debt = prof.debt === "yes" || !!(IN && (IN.tags || []).includes("loans:yes")) || (Q.areas || []).some(a => /debt/.test(a.key));
  const GUARD = "after the loans are cleared; never a reason to borrow or to spend ahead of the money";
  const sec = (id, title, hi, bottom, blocks, pred) => { blocks = blocks.filter(Boolean); if (!blocks.length) return;
    out.push({ id: "fr_" + id, ch: "fr_" + id, title, hi, eyebrow: "Part 2 · Your full reading", blocks: [{ t: "p", x: "**Bottom line:** " + bottom }].concat(blocks, pred ? [{ t: "note", kind: "info", x: PRED_FOOT }] : []) }); };
  const KS = (K.strength && K.strength.planets) || {}, WN = (Q.why_not && Q.why_not.planets) || [];
  const stateOf = p => (WN.find(x => x.planet === p) || {}).state || null;
  const weekP = new Set([...(ctx.planPl || []), ...week.map(r => r.planet)].filter(Boolean));
  for (const cd of cards) for (const r of (cd.rem || [])) { const m = String(r.x || r.text || "").match(/^(?:Support|Calm|Strengthen)(?: the)? (Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b/); if (m) weekP.add(m[1]); }
  const faultP = new Set(groups.flatMap(G => G.j ? G.j.lines.map(l => l.planet) : []));
  // ONE verdict per planet (the plan's own decision first; the strength table only for planets the plan does not touch)
  const verdictOverride = {};
  const verdict = p => { if (verdictOverride[p]) return verdictOverride[p]; const st = stateOf(p);
    if (weekP.has(p)) return "bears on your questions; its remedy is in your plan";
    if (faultP.has(p)) return "presses on your questions (Part 1 shows where); handled by conduct";
    return { calm: "presses on your questions; handled by conduct for now", channel: "shows a little too much in your life; your plan puts it to use", line: "is right at the enough line; kept steady by conduct",
      strengthen: "needs support", strong: "is one of your supports", leave: "is steady; best left as it is", block_cross: "is left as it is (building it would pull other areas down)",
      block_dusthana: "is left as it is (building it would also build a hard house)" }[st] || ({ "works for you": "is one of your supports", "neutral for you": "is neutral for you", "works against you": "needs care in your chart" }[(KS[p] || {}).role] || "is neutral for you"); };
  const strWord = p => P[p] && P[p].dignity === "debilitated" ? ((KS[p] || {}).why || []).some(w => /repaired|neecha/i.test(w)) ? "weak sign, partly repaired" : "weak sign" : ({ strong: "strong", good: "good", average: "average", weak: "low" })[(KS[p] || {}).word] || (KS[p] || {}).word || "average";
  const money = t => t;   // the guard is now one note per chapter (judges: once, not 15 times), added in the last pass and gated
  const asc = c.asc.sign, moon = P.Moon, nk = NAK[moon.nak] || [];
  const FR_HOUSE = FR_HOUSE0.slice(); if (!(prof.kids === "yes" || TAGS.has("kids:yes"))) FR_HOUSE[5] = "learning, creativity, intelligence and past merit"; if (TAGS.has("siblings:none")) FR_HOUSE[3] = "courage, effort and skills";

  // 0. at a glance (the five points a client remembers)
  const helper = ctx.helper && !weekP.has(ctx.helper) && !faultP.has(ctx.helper) ? ctx.helper : null;   // the same helper Part 1 names
  if (helper) verdictOverride[helper] = "is your strongest support";
  const md = R.chart.dashas ? periodAt(R.chart.dashas, R.nowMs) : null, ad = md ? periodAt(subPeriods(md), R.nowMs) : null;

  // 1. who you are
  sec("who", "Who you are", "आप कौन हैं", "your rising sign sets your nature, your Moon sign your mind, your birth star your instincts.", [
    { t: "p", x: "**Your rising sign (lagna): " + SIGNS[asc] + " (" + SIGNS_HI[asc] + ").** " + FR_LAGNA[asc] },
    { t: "p", x: "**Your ruling planet: " + SIGN_LORD_NAME(asc) + ",** in your " + ord(P[SIGN_LORD_NAME(asc)].house) + " house (" + FR_HOUSE[P[SIGN_LORD_NAME(asc)].house] + "). Your own energy goes most naturally into these matters; " + SIGN_LORD_NAME(asc) + " " + verdict(SIGN_LORD_NAME(asc)) + "." },
    { t: "p", x: "**Your Moon sign: " + SIGNS[moon.sign] + " (" + SIGNS_HI[moon.sign] + ").** " + cap1(FR_MOON[moon.sign].replace(/^Moon in [^:]+: /, "")) + " Your Moon sits in your " + ord(moon.house) + " house, so " + FR_HOUSE[moon.house] + " stay close to your heart." },
    { t: "p", x: "**Your birth star (nakshatra): " + nk[0] + " (" + nk[1] + "), pada " + moon.pada + ".** Ruled by " + nk[2] + ". By nature: " + FR_NAK[moon.nak] + "." },
    { t: "p", x: "**Sun in " + SIGNS[P.Sun.sign] + ",** in your " + ord(P.Sun.house) + " house: your will and sense of self show most through " + FR_HOUSE[P.Sun.house] + "." }]);

  // 2. your planets: one line each, one verdict (no bare scores)
  sec("planets", "Your nine planets", "आपके नौ ग्रह", "where each planet sits, how strong it is, and what it means for your questions.", [
    { t: "list", items: PL.map(p => { const pl = P[p], dg = FR_SIGN_DIG[pl.dignity] || "";
      const pih = (PIH[p] && PIH[p][pl.house - 1]) || "";
      return "**" + p + "** in " + SIGNS[pl.sign] + (dg ? ", " + dg : "") + ", your " + ord(pl.house) + " house (" + FR_HOUSE[pl.house] + ")" + (pl.retro && !["Rahu", "Ketu"].includes(p) ? ", retrograde" : "") + ". "
        + (debt && [2, 11].includes(pl.house) && /gain|money|wealth|earn/i.test(pih) ? money(cap1(pih)) : cap1(pih).replace(/\.?$/, ".")) + " " + (KS[p] ? "Strength: " + strWord(p) + "; it " : "It ") + verdict(p) + "."; }) }]);

  // 3. your houses: what each life area does and where its lord takes it
  const HL = (K.house_lords || []).slice().sort((a, b) => a.house - b.house);
  if (HL.length) sec("houses", "Your twelve houses", "बारह भाव", "each life area, its ruling planet, and where that planet takes the area.", [
    { t: "list", items: HL.map(h => { const asked = (Q.areas || []).some(a => FR_HOUSE_KEYS[h.house] && FR_HOUSE_KEYS[h.house].test(a.key));
      let line = "**" + ord(h.house) + " house, " + cap1(FR_HOUSE[h.house]) + "** (" + h.sign + ", ruled by " + h.lord + " in your " + ord(h.in) + "): " + h.text.replace(/life path grow\b/, "life path grows").replace(/\.?$/, ".");
      if (asked) line += " This is one of the areas you asked about: what to do is in Part 1.";
      if (debt && [2, 11].includes(h.house) && h.verdict === "good") line = money(line);
      return line; }) }]);

  // 4. yogas in plain words (money yogas carry the debt guard; popular rules named as popular)
  const YG = (K.yogas || []).filter(y => y.kind !== "pattern" && y.level !== "pattern" && y.level !== "cancelled" && String(y.meaning || "").trim() && !/mangal/i.test(y.name) && (y.members || []).length)
    .map(y => /daridra/i.test(y.name) ? Object.assign({}, y, { name: "Money-planning pattern" }) : y);
  if (YG.length) sec("yogas", "Special combinations (yogas)", "योग", "classical combinations in your chart, and how strongly each one works.", [
    { t: "list", items: YG.map(y => { const lvl = { strong: "works strongly", moderate: "works moderately", mild: "a mild effect", popular: "a popular rule, not in the classical texts" }[y.level] || y.level;
      let t = "**" + y.name.replace(/\s*\(.*\)$/, "") + "** (" + (y.members || []).join(" and ") + "; " + lvl + "): " + cap1(String(y.meaning || "").replace(/\.$/, "")) + ".";
      if (/dhana|money/i.test(y.name + y.meaning)) t = money(t);
      return t; }) }]);

  // 5. life areas: lifetime promise; the asked areas take Part 1's verdict
  const lifeS = R.sections.find(x => x.id === "life"), tones = lifeS && lifeS.blocks.find(b => b.t === "tones");
  if (tones) {
    const cardFor = label => { for (let i = 0; i < groups.length; i++) if (groups[i].areas.some(a => (FR_LIFE_KEYS[label] || /^$/).test(a.key))) return cards[i]; return null; };
    const items = tones.items.map(t => { const cd = cardFor(t.label); let tone = t.tone, line = t.line.replace(/ How sure: \w+\./, "");
      if (cd) { tone = { good: "good", mixed: "mixed", care: "care", split: "care" }[cd.tone] || tone; line += " You asked about this: Part 1 reads it as " + (CTONE[cd.tone] || "").toLowerCase() + " for you now, and gives the steps."; }
      if (debt && /money|gains|income/i.test(t.label)) line = money(line);
      const tip = prof.work === "business" ? String(t.tip || "").replace(/Keep seniors informed in writing\./, "Keep key clients and suppliers informed in writing.") : t.tip;
      return Object.assign({}, t, { tone, line, tip }); });
    sec("life", "Your life, area by area", "जीवन के क्षेत्र", "what your chart promises over a lifetime in each area; what to do now is in Part 1.", [{ t: "tones", items },
      K.work && prof.work !== "business" ? { t: "p", x: "**Work direction:** your chart points to " + K.work.direction + "." } : K.work ? { t: "p", x: "**Business direction:** your chart favours " + K.work.direction + " (for new lines within your present work; not a reason to change or start a business)." } : null,
      K.marriage && prof.relation === "married" ? { t: "p", x: "**Marriage:** " + K.marriage.lord_text + " Read this for harmony, not timing." } : K.marriage && prof.relation === "single" ? { t: "p", x: "**Marriage:** your 7th house is " + K.marriage.seventh_sign + ", ruled by " + K.marriage.seventh_lord + ". " + K.marriage.lord_text } : null,
      K.children && prof.kids === "yes" ? { t: "p", x: "**Children:** your 5th house is " + K.children.fifth_sign + ", ruled by " + K.children.fifth_lord + " in your " + ord(K.children.lord_in) + " house; read it for your bond with your children and their learning." } : null,
      { t: "p", x: "**Health:** read for care only, never judged from the chart; see a doctor for anything medical." }]);
  }

  // 6. your money (lifetime, now, months, periods)
  const mo = fullMoney({ R, Q, K, P, c, debt, GUARD, verdict, money, cards, groups, md, ad });
  if (mo) sec("money", "Your money", "आपका धन", mo.bottom, mo.blocks, true);

  // 7. year ahead (month by month, one verdict per cell, no health column)
  const yr = fullYear({ R, Q, debt, cards, groups });
  if (yr) sec("year", "Your year ahead", "आने वाला वर्ष", yr.bottom, yr.blocks, true);

  // 8. your periods (all sub-periods of the current mahadasha, the next mahadasha, the life timeline)
  if (md) {
    const owns = p => c.houses.filter(h => h.lord === p).map(h => h.n), themes = p => owns(p).concat([P[p].house]).filter((x, i, A) => A.indexOf(x) === i).map(h => FR_HOUSE[h]);
    const per = p => p + " brings forward " + andList(themes(p), ", ") + "; in your chart " + p + " " + verdict(p) + ".";
    const ads = subPeriods(md).filter(x => x.end > R.nowMs);
    sec("periods", "Your periods (dasha)", "आपकी दशा", "the planetary period you are in, every sub-period ahead in it, and what each one brings.", [
      { t: "p", x: "**Now: " + md.lord + " mahadasha, " + fmtMonth(md.start) + " to " + fmtMonth(md.end) + ".** " + MD_TXT[md.lord] + " " + per(md.lord) },
      { t: "p", x: "**Sub-periods ahead in it:**" },
      { t: "list", items: ads.map(a => "**" + md.lord + " – " + a.lord + "** (" + fmtMonth(a.start) + " to " + fmtMonth(a.end) + ")" + (ad && a.lord === ad.lord && a.start === ad.start ? " (now)" : "") + ": " + per(a.lord)) },
      (() => { const i = R.chart.dashas.indexOf(md), nx = R.chart.dashas[i + 1]; return nx ? { t: "p", x: "**Next: " + nx.lord + " mahadasha from " + fmtMonth(nx.start) + ".** " + MD_TXT[nx.lord] + " " + per(nx.lord) } : null; })(),
      K.yogini ? { t: "p", x: "**Second system (Yogini dasha):** " + K.yogini.lord + "'s period runs until " + fmtMonth(Date.parse(K.yogini.end)) + ", adding " + PL_KEY[K.yogini.lord] + " as a background theme." } : null,
      debt ? { t: "p", x: "**With loans:** a stronger period is the time to clear debt faster, not to take new loans." } : null], true);
  }

  // 8b. periods at three levels and each planet's full working (src/mechanism.js; owner 9 Dec 2026)
  const cat = fullCatalogue({ Q, week: [...weekP].map(p => ({ planet: p })), BAL, P, secular, verdict, facts: { partnered: prof.relation === "married" || prof.relation === "committed", fatherPassed: TAGS.has("father:passed"), motherPassed: TAGS.has("mother:passed"), noSiblings: TAGS.has("siblings:none") } });
  out.push(...mechanismChapters({ K, P, R, verdict, weekP, faultP, KS, prof, debt, Q, cat, FR_HOUSE, secular, cards }));

  // 9. doshas, checked one by one (popular rules named as popular; never fear)
  sec("doshas", "Doshas, checked one by one", "दोष जाँच", "the doshas people ask about, a clear yes or no for each, and what to do.", [{ t: "list", items: fullDoshas({ R, P, c, K, secular }) }], true);

  // 10. Lal Kitab
  const LK = K.lal_kitab || {};
  if (LK.effects && !secular) sec("lalkitab", "Lal Kitab reading", "लाल किताब", "how Lal Kitab reads each planet in its house, family debts (rin), and sleeping houses.", [
    { t: "list", items: PL.filter(p => LK.effects[p]).map(p => "**" + p + " in your " + ord(P[p].house) + " house:** " + cap1(LK.effects[p].replace(/money/i, m => m)).replace(/\.?$/, ".") ) },
    (LK.sleeping_houses || []).length ? { t: "p", x: "**Sleeping houses:** " + LK.sleeping_houses.map(s => "your " + ord(s.house) + " house (woken by " + s.awaken_with + ")").join("; ") + ". In Lal Kitab, a sleeping house waits for its planet's matters to be activated through effort." } : null,
    (K.lal_kitab_rin || []).length ? { t: "p", x: "**Family debts (rin):** " + K.lal_kitab_rin.map(r => r.rin.replace(/\s*\(daughter\/sister\)/i, " (the girls of the family)") + " (" + r.planets.join(" and ") + ")").join("; ") + ". The small shared family remedy is in Part 1." } : { t: "p", x: "**Family debts (rin):** none found in your chart." },
    LK.dasha_now ? { t: "p", x: "**Lal Kitab's 35-year cycle:** " + LK.dasha_now.lord + " leads now, until " + fmtMonth(Date.parse(LK.dasha_now.end)) + "." } : null]);

  // 11. numerology: the full numbers chapter (src/numero.js; owner 9 Dec 2026), synced with the plan
  let NUMF = null;
  { const inp = R.inp || {}, dt = inp.date;
    if (dt) { const mul = red9(digitSum(dt[2])), bhag = red9(digitSum(String(dt[0]) + dt[1] + dt[2]));
      const bas0 = R.sections.find(x => x.id === "basics"), basRow = bas0 && (bas0.blocks.find(b => b && b.t === "kv") || { rows: [] }).rows.find(r => /ruling planet/i.test(r[0]));
      const basicsP = basRow ? String(basRow[1]).replace(/[^A-Za-z].*$/, "") : null;
      const yrS = R.sections.find(s => s.blocks.some(b => b.t === "grid")), g = yrS && yrS.blocks.find(b => b.t === "grid"), allI = g ? g.cols.indexOf("All") : -1;
      const yrY = yrS ? +((String(yrS.title).match(/(\d{4})/) || [])[1] || inp.nowY) : inp.nowY;
      const yearRows = g ? g.rows.map(r => ({ Y: yrY, m: MONTHS.indexOf(r.label) + 1, overall: allI >= 0 ? r.cells[allI] : null })) : [];
      // a numerology year is softened only when the jyotish reading itself calls that year demanding and no year chart of it reads as growth
      const careYears = {}, growthY = new Set();
      for (const S0 of R.sections) for (const b of S0.blocks || []) if (b && b.t === "cards") for (const it of b.items) {
        const m = String(it.h || "").match(/^Overall energy of (\d{4}): demanding/); if (m) careYears[+m[1]] = "In your jyotish reading the slow planets make " + m[1] + " a demanding year";
        const v = String(it.h || "").match(/^Your year chart .* from .*?(\d{4})/); if (v && it.tone === "good") growthY.add(+v[1]); }
      if ((R.calcData && R.calcData.sade || []).some(x => x[2] === "now")) careYears[inp.nowY] = "Sade Sati is running in your jyotish reading";
      for (const Y of growthY) if (careYears[Y] && !/Sade Sati/.test(careYears[Y])) delete careYears[Y];
      const jy = p => weekP.has(p) ? { cls: "plan" } : faultP.has(p) || stateOf(p) === "calm" ? { cls: "conduct" } : ["channel", "line"].includes(stateOf(p)) ? { cls: "enough" }
        : p !== helper && ["leave", "block_cross", "block_dusthana"].includes(stateOf(p)) ? { cls: "leave" } : p === helper || stateOf(p) === "strong" || (KS[p] || {}).role === "works for you" ? { cls: "support" } : { cls: "neutral" };
      const age = IN && IN.age ? +IN.age : Math.floor((R.nowMs - c.birthMs) / (365.25 * 864e5));
      const NIN = {}; for (const k of ["daily_name", "phone", "vehicle"]) NIN[k] = (IN && IN[k]) || (ctx.numbersIn && ctx.numbersIn[k]) || null;
      const nc = numbersChapter({ inp, R, mul, bhag, jy, careYears, planDates: ctx.planDates || [], basicsP, debt, minor: age < 18, IN: NIN, yearRows });
      if (nc) { NUMF = nc.facts || null; sec("numbers", "Your numbers (numerology)", "अंक ज्योतिष", nc.bottom, nc.blocks); } } }

  // 12. remedy catalogue (Batch C)
  if (cat) sec("catalogue", "Every remedy, planet by planet", "हर ग्रह के सभी उपाय", "for each planet, every remedy you may hear about, and whether it is for you: DO, OPTIONAL or LEFT OUT, with the reason.", cat.blocks);

  // 13. favourable basics + glossary
  const bas = R.sections.find(x => x.id === "basics");
  sec("basics", "Favourable basics and words used", "शुभ संकेत और शब्द", "your colours, days and directions, and the few astrology words this report uses.", (bas ? bas.blocks.filter(b => b && b.kind !== "lock" && !(b.t === "note" && /gem/i.test(b.x || ""))) : []).concat([
    { t: "p", x: "**Words used:**" }, { t: "list", items: FR_GLOSS.map(g => "**" + g[0] + ":** " + g[1] + ".") }]));

  // Kundli Phal (src/phal.js; owner 9 Dec 2026): the direct, organised report in English and Hindi, from the same decisions
  try { const pctx = { R, K, P, c, KS, verdict, weekP, faultP, prof, debt, cat, helper, NUMF, secular };
    R._phal = { en: phalReport(pctx, "en"), hi: phalReport(pctx, "hi") }; } catch (e) { R._phal = { error: String(e && e.stack || e) }; }
  // the strongest helper and the period now, for the at-a-glance box
  out.unshift({ id: "fr_glance", ch: "fr_glance", title: "Part 2: Your full reading", hi: "भाग 2: आपकी पूरी रीडिंग", eyebrow: "Part 2 · Your full reading", newPage: true, blocks: [
    { t: "note", kind: "info", x: DISCLAIMER },
    { t: "p", x: "**At a glance:**" },
    { t: "list", items: [SIGNS[asc] + " rising, Moon in " + SIGNS[moon.sign] + ", birth star " + nk[0] + ".",
      helper ? "Your strongest support: " + helper + " (" + PL_KEY[helper] + ")." : null,
      md ? "You are in " + md.lord + "'s period until " + fmtMonth(md.end) + (ad ? "; sub-period " + ad.lord + " until " + fmtMonth(ad.end) : "") + "." : null,
      [...weekP].length ? "Your remedies: " + andList([...weekP], ", ") + " (Part 1)." : null,
      debt ? "Money: clear the costliest loan first; every good money month in this part is a month to repay faster, not to borrow." : null].filter(Boolean) },
    { t: "p", x: "**In this part:**" }, { t: "list", items: out.map(x => x.title) }] });
  // relevance: a clause that needs a fact this client does not have is dropped (single, no children, no siblings, parent passed, work)
  const married = prof.relation === "married", partnered = married || prof.relation === "committed", kids = prof.kids === "yes" || TAGS.has("kids:yes");
  const DROP = [[!partnered, /\b(spouse|husband|wife|married life|in-laws|sasural|partner feels)\b|discuss money openly/i], [!kids, /\b(children|child|kids|son|daughter)\b/i],
    [TAGS.has("siblings:none") || prof.siblings === "none", /\b(brothers?|sisters?|siblings?)\b/i], [TAGS.has("mother:passed"), /\b(serve|sit with|time with|your) mother\b/i],
    [TAGS.has("father:passed"), /\b(serve|your) father\b/i], [prof.work !== "business", /separate business money/i], [prof.work !== "job", /keep seniors informed/i],
    [TAGS.has("money_control:no"), /discuss money openly|track every rupee/i]].filter(d => d[0]).map(d => d[1]);
  const fit = t => { if (typeof t !== "string" || !DROP.length || /^\*\*(DO|OPTIONAL|LEFT OUT)\*\* · /.test(t)) return t; const parts = t.split(/(?<=[.;])\s+/); const kept = parts.filter(x => !DROP.some(re => re.test(x) && !/^\*\*\d+(st|nd|rd|th) house/.test(x)));
    const fixed = kept.map((x, i) => /;$/.test(x) && parts.indexOf(kept[i + 1]) !== parts.indexOf(x) + 1 ? x.replace(/;$/, ".") : x);
    return (kept.length ? fixed.join(" ") : t.split(/(?<=[.;:])\s+/)[0]).replace(/;\s*$/, ".").replace(/What helps:\s*$/, "").trim(); };
  // last pass: no fear or over-promise wording anywhere in Part 2 (judge 8 Dec 2026)
  const SOFT = [[/large gains/gi, "gains"], [/pleasures fulfilled/gi, "enjoyment, kept in balance"], [/works against you/gi, "needs care in your chart"], [/hard struggles/gi, "effort and patience"], [/say yes to/gi, "make room for"], [/\bdebilitated\b/gi, "in its weakest sign"], [/\ban enemy's sign/gi, "an uncomfortable sign"], [/enemy's sign/gi, "uncomfortable sign"], [/\. make room for/g, ". Make room for"]];
  if (!kids) SOFT.push([/children and learning/gi, "learning and creativity"], [/through children and learning/gi, "through learning and creativity"]);
  const soft = t => typeof t === "string" ? fit(SOFT.reduce((a, [re, w]) => a.replace(re, w), t)) : t;
  const walk = b => !b ? b : Object.assign({}, b, b.x !== undefined ? { x: soft(b.x) } : {}, b.items ? { items: b.items.map(it => typeof it === "string" ? soft(it) : Object.assign({}, it, it.x ? { x: soft(it.x) } : {}, it.line ? { line: soft(it.line) } : {}, it.tip ? { tip: soft(it.tip) } : {}, it.h ? { h: soft(it.h) } : {})) } : {});
  const MONEY_POS = /\b(gains?|wealth|prosperit\w*|income grows|livelihood|money-making|riches|earns?)\b/i;
  let loanNoteShown = false;                     // owner rule: no repeats; the loan caveat appears once, in the first chapter that reads gains
  return out.map(x => { const blocks = x.blocks.map(walk);
    if (debt && !loanNoteShown && x.id !== "fr_glance" && MONEY_POS.test(JSON.stringify(blocks)) && (loanNoteShown = true)) blocks.splice(1, 0, { t: "note", kind: "warn", x: "With your loans: any gain read in this chapter comes " + GUARD + "." });
    return Object.assign({}, x, { blocks }); });
}
const SIGN_LORD_NAME = s => ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"][s];
const FR_HOUSE_KEYS = { 2: /saving|debt/, 6: /debt|health/, 7: /marit|marriage/, 10: /career|business/, 11: /earning|income|business/, 12: /expense/, 4: /family|property|home/, 5: /child|education/ };
const FR_LIFE_KEYS = { "Money and savings": /saving|debt|expense/, "Gains and network": /earning|income/, "Career and work": /career|business/, "Marriage and partnerships": /marit|marriage/,
  "Home, mother and property": /family|property|home/, "Children and learning": /child|education/, "Daily routine and wellbeing": /health/ };

function fullMoney({ R, Q, K, P, c, debt, GUARD, verdict, money, cards, groups, md, ad }) {
  const lord = h => c.houses[h - 1].lord, HL = K.house_lords || [], hl = h => HL.find(x => x.house === h);
  const sav = K.transits && K.transits.sav, flow = K.transits && K.transits.sav_flow || {};
  const dh = (K.yogas || []).filter(y => /dhana/i.test(y.name));
  const card = cards.find((cd, i) => groups[i].areas.some(a => /saving|debt|earning|expense/.test(a.key)));
  const bl = [
    { t: "p", x: "**Your money nature.** Your savings house (2nd) is " + SIGNS[c.houses[1].sign] + ", ruled by " + lord(2) + ", which sits in your " + ord(P[lord(2)].house) + " house" + (hl(2) ? ": " + hl(2).text.replace(/\.?$/, ".") : ".") + " " + lord(2) + " " + verdict(lord(2)) + "." },
    { t: "p", x: "**Income and gains (11th):** " + SIGNS[c.houses[10].sign] + ", ruled by " + lord(11) + " in your " + ord(P[lord(11)].house) + " house" + (hl(11) ? ": " + hl(11).text.replace(/\.?$/, ".") : ".") },
    { t: "p", x: "**Debt (6th):** " + SIGNS[c.houses[5].sign] + ", ruled by " + lord(6) + " in your " + ord(P[lord(6)].house) + " house. " + lord(6) + " " + verdict(lord(6)) + ". " + (debt ? "Tradition reads loans through this house; steady repayment on fixed dates is how this house is mastered." : "Keep borrowing small and planned.") },
    { t: "p", x: "**Expenses (12th):** " + SIGNS[c.houses[11].sign] + ", ruled by " + lord(12) + "." + (c.houses[11].planets.length ? " " + andList(c.houses[11].planets, ", ") + " sit" + (c.houses[11].planets.length > 1 ? "" : "s") + " here, so money also flows to " + FR_HOUSE0[12] + "." : "") },
    sav ? { t: "p", x: "**Ashtakavarga points:** income house " + sav[c.houses[10].sign] + ", expenses house " + sav[c.houses[11].sign] + ". " + (sav[c.houses[10].sign] > sav[c.houses[11].sign] ? "Income is stronger than outgo in your chart: the leak can be closed." : "Outgo is as strong as income: written limits matter more for you than for most.") } : null,
    dh.length ? { t: "p", x: money("**Money combinations (dhana yoga):** " + dh.map(y => (y.members || []).join(" and ") + " (" + ({ strong: "strong", moderate: "moderate", mild: "mild" }[y.level] || y.level) + ")").join("; ") + ". They give in proportion to their strength and your effort.") } : null,
    card ? { t: "p", x: "**Right now (from Part 1):** " + (CTONE[card.tone] || "").toLowerCase() + ". The plan in Part 1 is the main lever; the months below show when to push harder." } : null];
  // money month by month from the year grid (one verdict, always with its action)
  const yr = R.sections.find(s => s.blocks.some(b => b.t === "grid")), g = yr && yr.blocks.find(b => b.t === "grid");
  if (g) { const ci = g.cols.indexOf("Money");
    if (ci >= 0) bl.push({ t: "p", x: "**Money, month by month" + ((((g.title || "") + " " + (yr.title || "")).match(/\d{4}/) || [])[0] ? " (" + (((g.title || "") + " " + (yr.title || "")).match(/\d{4}/) || [])[0] + ")" : "") + ":**" }, { t: "list", items: g.rows.map(r => { const v = r.cells[ci];
      return "**" + r.label + ":** " + (v === "good" ? (debt ? "stronger month: pay extra on your costliest loan" : "stronger month: save more and collect dues") : v === "care" ? "go-steady month: no new commitments, keep every payment on time" : "mixed month: keep to your written limits"); }) }); }
  if (md && ad) bl.push({ t: "p", x: "**Money in your periods:** " + md.lord + "–" + ad.lord + " until " + fmtMonth(ad.end) + ". " + (lord(2) === ad.lord || lord(11) === ad.lord ? ad.lord + " rules your money houses, so money matters are active now; " + (debt ? "use it to repay." : "use it to save.") : "Money follows your effort and the plan in this phase.") });
  bl.push({ t: "note", kind: "warn", x: "Never borrow, invest or stock up because of any month or period in this report." });
  return { bottom: debt ? "your chart can earn; the leak is in keeping money. Clear loans first; every stronger month below is a month to repay faster." : "how money comes, stays and goes in your chart, and when to push.", blocks: bl };
}

function fullYear({ R, Q, debt, cards, groups }) {
  const yr = R.sections.find(s => s.blocks.some(b => b.t === "grid")); if (!yr) return null;
  const g = yr.blocks.find(b => b.t === "grid"), keep = g.cols.map((cn, i) => [cn, i]).filter(([cn]) => !/health/i.test(cn));
  // plan wins: an asked area that Part 1 reads as hard is never shown as plain "Good"
  const COL_KEYS = { Money: /saving|debt|earning|expense/, Biz: /business|career/, Love: /marit|marriage/, Family: /family|in_laws/ };
  const hardCol = cn => COL_KEYS[cn] && cards.some((cd, i) => ["care", "split"].includes(cd.tone) && groups[i].areas.some(a => COL_KEYS[cn].test(a.key)));
  const word = (cn, v) => v === "good" ? (hardCol(cn) || (debt && cn === "Money") ? "Better*" : "Good") : v === "care" ? "Steady" : "Mixed";
  const head = ["Month"].concat(keep.map(([cn]) => ({ All: "Overall", Love: "Marriage", Biz: "Work/business", Money: "Money", Family: "Family", Self: "Self" })[cn] || cn));
  const soft = t => String(t || "").replace(/Growth comes easily here\.?/g, "Tradition reads this as helpful.").replace(/It is a year to expand and say yes\./, "It is a year to build steadily on your plan.")
    .replace(/\s*Tajika yogas:.*$/, "").replace(/ \(sahams\)/, "").replace(/\(Tajika varshaphal\)/, "(varshphal)").replace(/(\d) of the four/, "$1 of the four slow planets");
  const texts = yr.blocks.filter(b => b.t === "cards" || b.t === "p").filter(b => !/health|energy may dip|doctor/i.test(JSON.stringify(b)))
    .filter(b => !(b.t === "p" && /:\s*$/.test(b.x || ""))).map(b => b.t === "p" ? Object.assign({}, b, { x: soft(b.x) }) : Object.assign({}, b, { items: b.items.map(it => Object.assign({}, it, { x: soft(it.x) })) }));
  return { bottom: "the year by month and area; Good means push, Steady means hold, and Better* means a stronger month for an area your plan treats as hard (use it for the plan's steps).",
    blocks: texts.map(b => b.t === "cards" ? Object.assign({}, b, { items: b.items.filter(it => !/^(Jupiter|Saturn|Rahu|Ketu)\b/.test(it.h || "")) }) : b).filter(b => b.t !== "cards" || b.items.length).slice(0, 6)
      .concat([{ t: "list", items: g.rows.map(r => "**" + r.label + ":** " + keep.map(([cn, i], k) => head[k + 1] + " " + word(cn, r.cells[i])).join(" · ")) },
      { t: "p", x: "*Better: a stronger month for an area your plan treats as hard: use it for the plan's steps" + (debt ? " and to repay faster" : "") + ", never to borrow." },
      { t: "note", kind: "info", x: "Months come from the planets' movement over your Moon sign, so people with the same Moon sign share them; your periods and plan come first." }]) };
}

function fullDoshas({ R, P, c, K, secular }) {
  const L = [], h = p => P[p].house, moonH = p => ((P[p].sign - P.Moon.sign + 12) % 12) + 1, MH = [1, 2, 4, 7, 8, 12];
  const ky = (K.yogas || []).find(y => /mangal/i.test(y.name)), fromL = MH.includes(h("Mars")), fromM = MH.includes(moonH("Mars"));
  const mdPresent = ky ? ky.level !== "cancelled" : (fromL || fromM);
  const why = fromL ? "Mars in your " + ord(h("Mars")) + " house from the lagna" : fromM ? "Mars in the " + ord(moonH("Mars")) + " house counted from your Moon" : "";
  L.push("**Mangal dosha:** " + (mdPresent && !why ? "present by the popular rule." + " It is a popular rule, not in BPHS, and it is not a reason to fear or delay marriage" + (secular ? "." : "; Hanuman Chalisa on Tuesdays is the usual simple remedy.") : mdPresent && why ? "present by the popular rule (" + why + "). It is a popular rule, not in BPHS, and it is not a reason to fear or delay marriage" + (secular ? "." : "; Hanuman Chalisa on Tuesdays is the usual simple remedy.") : ky && ky.level === "cancelled" ? "cancelled in your chart." : "not present."));
  const r = P.Rahu.lon, k = P.Ketu.lon, inArc = (x, a, b) => ((x - a + 360) % 360) < ((b - a + 360) % 360);
  const ks = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"].every(p => inArc(P[p].lon, r, k)) || ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"].every(p => inArc(P[p].lon, k, r));
  L.push("**Kaal Sarp:** " + (ks ? "present by the popular rule (all planets on one side of Rahu and Ketu). It is not in the classical texts; no costly puja is needed. " + (secular ? "" : "A Shiva prayer on Mondays is the simple remedy.") : "not present."));
  const pitra = ["Rahu", "Ketu", "Saturn"].some(m => P[m].sign === P.Sun.sign) || h("Rahu") === 9;
  L.push("**Pitra dosha:** " + (pitra ? "present by the popular rule (the Sun with Rahu, Ketu or Saturn, or Rahu in the 9th)." + (secular ? " Remembering your ancestors with gratitude is the simple practice." : " Honour ancestors simply: water and a lamp on Amavasya.") : "not present by the popular rule."));
  const sn = (R.calcData && R.calcData.sade || []).find(x => x[2] === "now"), nx = (R.calcData && R.calcData.sade || []).find(x => !x[2]);
  L.push("**Sade Sati:** " + (sn ? "running now (" + sn[0] + "). A time for steady work and patience, not fear; Saturn's conduct (punctual, honest, helpful to workers) is the remedy." : "not running now." + (nx ? " Next: " + nx[0] + "." : "")));
  return L;
}

// Batch C: every remedy that exists for each planet, marked DO / OPTIONAL / LEFT OUT with the chart's reason
const FR_RUDRA = { Sun: "1 or 12 mukhi", Moon: "2 mukhi", Mars: "3 mukhi", Mercury: "4 mukhi", Jupiter: "5 mukhi", Venus: "6 mukhi", Saturn: "7 mukhi", Rahu: "8 mukhi", Ketu: "9 mukhi" };
const FR_DEITY = { Sun: "Surya (water to the rising Sun, Aditya Hridayam)", Moon: "Shiva (water on a Shivling, Om Namah Shivaya)", Mars: "Hanuman (Hanuman Chalisa)", Mercury: "Ganesha or Vishnu (Vishnu Sahasranama)",
  Jupiter: "Vishnu or Guru (Guru stotra, Vishnu Sahasranama)", Venus: "Lakshmi (Sri Suktam)", Saturn: "Shani or Hanuman (Shani stotra)", Rahu: "Durga (Durga prayer)", Ketu: "Ganesha (Ganesha prayer)" };
const FR_COLOUR = { Sun: "red, saffron", Moon: "white", Mars: "red", Mercury: "green", Jupiter: "yellow", Venus: "white, pink", Saturn: "dark blue, black", Rahu: "dark blue, grey", Ketu: "grey, multicolour" };
function fullCatalogue({ Q, week, BAL, P, secular, verdict, facts }) {
  const conduct = t => { t = String(t || "").split(" / ")[0].replace(/respect sisters, daughters, aunts/i, "respect the women of the family");
    if (facts && facts.fatherPassed) t = t.replace(/respect and serve father and seniors/i, "respect seniors").replace(/father and /i, "");
    if (facts && facts.motherPassed) t = t.replace(/serve and take blessings of mother/i, "honour your mother's memory");
    if (facts && facts.noSiblings) t = t.replace(/good relations with brothers; /i, "");
    if (facts && !facts.partnered) t = t.replace(/respect spouse and women/i, "respect women");
    return t; };
  const WN = (Q.why_not && Q.why_not.planets) || []; if (!WN.length) return null;
  const weekP = new Set(week.map(r => r.planet)), rows = [];
  for (const x of WN) { const p = x.planet, sh = x.sheet || {}, b = BAL[p] || {}, inPlan = weekP.has(p), why = n => (x.not.find(m => m[0].startsWith(n)) || [])[1];
    const st = x.state, prayOK = inPlan || b.prayer_ok;
    const L = [];
    if (!secular) L.push(["Prayer: " + FR_DEITY[p], inPlan ? "DO" : prayOK ? "OPTIONAL" : "LEFT OUT", inPlan ? "it is in your remedy week (Part 1)" : prayOK ? "allowed for your chart; add it only in place of another step" : (why("prayer to build") || "conduct keeps this planet steady")]);
    if (sh.mantra && !secular) L.push(["Beeja mantra (" + sh.mantra + "), " + (sh.japa || "") + " japa", inPlan ? "OPTIONAL" : prayOK ? "OPTIONAL" : "LEFT OUT", inPlan ? "108 times on its day is enough; the full count is traditional, not needed" : prayOK ? "only with a teacher for pronunciation" : "this planet needs no ritual push"]);
    L.push(["Daan (" + (x.daan_items || sh.daan || "its items") + ")", b.daan_ok ? "OPTIONAL" : "LEFT OUT", b.daan_ok ? "small giving within your means, on its day" : (why("daan of") || "not needed")]);
    L.push(["Fast on " + (sh.day || "its day").split(" / ")[0], "LEFT OUT", "not needed here"]);
    L.push(["Gem (" + (x.gem || "") + ")", "LEFT OUT", x.not[0] ? x.not[0][1] : "no gems in our practice"]);
    L.push(["Rudraksha (" + FR_RUDRA[p] + ")", "LEFT OUT", "costs money; no added benefit over your own steady " + (secular ? "practice" : "prayer")]);
    if (sh.lalkitab && !secular) L.push(["Lal Kitab (general): " + sh.lalkitab.split(" / ")[0], "LEFT OUT", "only the Lal Kitab remedy for this planet's house in your chart is used (Part 1), if any"]);
    L.push(["Conduct: " + conduct(sh.behaviour), st === "calm" || inPlan || st === "channel" ? "DO" : "OPTIONAL", "living a planet's virtue is the steadiest remedy and costs nothing"]);
    L.push(["Colour and day: " + FR_COLOUR[p] + ", " + (sh.day || "").split(" / ")[0], "OPTIONAL", "harmless if you like it; not needed"]);
    L.push(["Costly puja, shanti or yantra", "LEFT OUT", "costs money; never borrow for a remedy"]);
    rows.push({ p, L, label: inPlan ? (secular ? "its step is in your plan" : "its prayer is in your plan") : verdict ? verdict(p) : x.doing }); }
  return { rows, blocks: [{ t: "p", x: "Fasting is never needed in this plan; if you choose to fast, skip it with any medical condition or medicine." + (secular ? "" : " Systems: prayer, mantra, daan, fasting and conduct come from Jyotish; Lal Kitab lines from Lal Kitab; rudraksha and colours are folk tradition.") }].concat(rows.flatMap(r => [{ t: "p", x: "**" + r.p + "** (" + r.label + "):" }, { t: "list", items: r.L.map(l => "**" + l[1] + "** · " + l[0] + ": " + l[2] + ".") }])) };
}
