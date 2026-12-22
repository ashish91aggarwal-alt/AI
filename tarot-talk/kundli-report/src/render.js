// ================= render.js : one renderer for the web page, the PDF and the skill =================
// Theme rules (from reading research): dark text on a light ground, body 17px with 1.6 line height,
// lines kept near 65 characters, every text colour at 4.5:1 contrast or better, warm kumkum-and-haldi accents.
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
const rich0 = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
const rich = s => /\n/.test(String(s)) ? String(s).split("\n").filter(l => l.trim()).map(l => '<span class="kr-l">' + rich0(l) + "</span>").join("") : rich0(s);   // owner, 15 Dec 2026: each new inference on its own line          // **key words** in bold

// one planet, told as a story in four steps: who it is, how it behaves in this chart, strategy, what to do
const FAULT_NAME = { debilitated: "Uncomfortable sign", combust: "Too close to the Sun", afflicted: "Pressed by another planet",
  hard_lord: "Manages a hard area", hidden_house: "Placed in a hidden area", retrograde: "Moving backward (retrograde)",
  weak: "Low strength", overbright: "Too strong for its own good", pressure: "The main pressure on your questions now" };
const TAG_NAME = { daily: "daily", weekly: "weekly", once: "once", monthly: "monthly", "add-later": "add later", fallback: "plan 2" };
const cap1 = t => t ? t.charAt(0).toUpperCase() + t.slice(1) : t;
const noParen = t => (t || "").replace(/\s*\([^)]*\)/g, "").trim();
const andList = (a, sep = "; ") => a.length < 2 ? (a[0] || "") : a.slice(0, -1).join(sep) + " and " + a[a.length - 1];
const FREQ = t => /\b(daily|every day|each day|on waking|every morning)\b/i.test(t) ? "daily" : /\b(week|weekly|mondays|tuesdays|wednesdays|thursdays|fridays|saturdays|sundays)\b/i.test(t) ? "weekly" : /\bmonth/i.test(t) ? "monthly" : /^(no|never|avoid|do not|don.t)\b/i.test(t) ? "always" : "when you can";
const ordN = n => n + (n === 1 ? "st" : n === 2 ? "nd" : n === 3 ? "rd" : "th");
const PNAME = p => /^(Sun|Moon)$/.test(p) ? "the " + p : p;
function plainFact(x) {
  return x.replace(/^(\w+) is debilitated in (\w+)$/, "$2 is a sign where $1 feels uncomfortable")
    .replace(/is in its sign of fall \((\w+)\), but the fall is cancelled \([^)]*\): tradition reads it as rising after a struggle/, "is in $1, a sign where it feels uncomfortable, but other parts of your chart repair this, so results come after effort")
    .replace(/is very active in your chart but difficult for your lagna, so it can overdo its themes/, "is strong in your chart but not naturally on your side, so it tends to overdo its themes")
    .replace(/is combust \(too close to the Sun\)/, "sits too close to the Sun, so its own voice gets drowned out")
    .replace(/is joined by (\w+)/, "shares its house with $1, so the two mix their effects"); }
function planetStory(f) {
  const P = f.planet, nm = PNAME(P), seen = new Set();
  const tag = noParen(f.metaphor.split(":")[0]);
  const who = [cap1(nm) + " is " + tag + ". It looks after " + (c => c.length < 2 ? c[0] : c.slice(0, -1).join("; ") + "; and " + c[c.length - 1])(f.in_charge_of.map(noParen)) + ".",
    "It wants " + f.drive.replace(/^to /, "to ") + (f.images && f.images[0] ? "; think of " + f.images[0] : "") + "."];
  const best = "At its best: " + f.gift + ".", worst = "When strained: " + f.shadow + ".";
  const key = h => HOUSE_KEY[h - 1];
  let place = "";
  if (f.house) {
    place = cap1(nm) + " sits in " + f.sign + ", in your " + ordN(f.house) + " house, the part of life about " + andList(key(f.house).split(", "), ", ") + ".";
    const own = (f.owns || []).filter(h => h !== f.house);
    if (own.length) place += " It also manages your " + own.map(h => ordN(h) + " house (" + key(h).split(",")[0] + ")").join(" and ") + ".";
    if (f.with && f.with.length) place += " It sits together with " + andList(f.with.map(PNAME), ", ") + ".";
  }
  const rest = f.facts.filter(x => !(place && /sits in your \d+|rules your \d+(st|nd|rd|th) house|is joined by/.test(x))).map(plainFact).map(x => x.replace(/^(Sun|Moon)\b/, "the $1").replace(/ (Sun|Moon) feels/, " the $1 feels"));
  const intro = (f.is_lagna_lord ? cap1(nm) + " is your lagna lord, the planet that stands for you yourself. " : "") + place + " " + rest.map(x => cap1(x) + ".").join(" ");
  const introT = intro.trim();
  const live = f.means.filter(m => !m.cancelled);
  const faults = live.map(m => {
    const eff = m.effects.filter(e => !seen.has(e)); eff.forEach(e => seen.add(e));
    return { name: m.fault === "afflicted" && f.with && f.with.length ? "Pressed by " + andList(f.with.map(PNAME), ", ") + ", sitting next to it" : FAULT_NAME[m.fault] || cap1(m.fault.replace("_", " ")), like: noParen(m.means), notice: eff, rule: m.your_part }; });
  const rules = [...new Set(f.means.map(x => x.your_part))].map(cap1);
  const why = "Following " + (rules.length > 1 ? "these rules" : "this rule") + " turns " + f.shadow.split(",")[0].trim() + " back into " + f.gift.split(",")[0].trim() + ".";
  const first = f.remedies.find(r => r.in_plan === "daily") || f.remedies.find(r => r.in_plan === "weekly") || f.remedies.find(r => r.in_plan) || f.remedies[0];
  const sign = faults.map(x => x.notice[0]).filter(Boolean)[0];
  const fq = first ? (first.in_plan || FREQ(first.text)) : "";
  const inPlan = first && first.in_plan;
  const check = first ? (inPlan ? "" : "This planet's steps are not in your plan yet. If you take them on, ") + (fq === "always" ? (inPlan ? "Did you keep the rule (“" : "check: did you keep the rule (“") : (inPlan ? "Did you do the first step (“" : "check: did you do the first step (“")) + first.text + "”) " + ((first.in_plan || FREQ(first.text)) === "daily" ? "on at least 20 days" : (first.in_plan || FREQ(first.text)) === "weekly" ? "at least 3 weeks out of 4" : (first.in_plan || FREQ(first.text)) === "always" ? "all month" : "as planned") + "?" + (sign ? " Have you noticed any change in this: " + sign + "?" : "") : "";
  const words = t => new Set(t.toLowerCase().match(/[a-z]{4,}/g) || []);
  const near = (a, b) => { const A = words(a), B = words(b); let n = 0; A.forEach(w => B.has(w) && n++); return n >= 3; };
  const doList = f.remedies.map(r => ({ x: cap1(r.text), tag: /doctor/i.test(r.text) ? "x:yearly" : r.in_plan || "x:" + FREQ(r.text) }));
  if (f.worship) doList.push({ x: "Worship: " + f.worship, tag: f.worship_in_plan || "x:" + FREQ(f.worship) });
  if (!f.worship && f.no_worship) doList.push({ x: f.no_worship, tag: "x:always" });
  if (!f.daan && f.no_daan) doList.push({ x: f.no_daan, tag: "x:always" });
  if (f.daan) doList.push({ x: (f.is_lagna_lord ? "Seva (instead of daan, since this is your main planet): " : "Daan: ") + f.daan.replace(/^Give /, "give "), tag: "x:" + FREQ(f.daan) });
  (f.lal_kitab || []).map(t => t.replace(/^[A-Za-z]+ in house \d+: /, "")).filter(t => !f.remedies.some(r => near(r.text, t)))
    .forEach(t => doList.push({ x: "Lal Kitab (folk tradition): " + t.toLowerCase(), tag: "x:" + FREQ(t) }));
  return { nm, tag, who, best, worst, intro: introT, faults, rules, why, check, doList, touches: (f.touches || []).map(t => t.title) };
}
const plain = s => String(s == null ? "" : s).replace(/\*\*(.+?)\*\*/g, "$1");
const REPORT_CSS = `
.kr{--bg:#fffbf3;--card:#ffffff;--sand:#f8efe0;--line:#e6d6bd;--ink:#2a1a14;--mute:#6b5a50;--red:#9b1c2e;--red2:#7a1626;--gold:#c98a1b;--goldtx:#99590a;
 --good:#1b6e45;--goodbg:#e3f3ea;--mid:#7d5700;--midbg:#fbefd0;--care:#a63f17;--carebg:#fbe4d8;
 font-family:"Mukta","Noto Sans Devanagari",system-ui,sans-serif;color:var(--ink);background:var(--bg);font-size:17px;line-height:1.6;max-width:760px;margin:0 auto;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.kr *{box-sizing:border-box}.kr h1,.kr h2,.kr h3,.kr p{margin:0}
.kr-head{padding:30px 22px 26px;background:linear-gradient(150deg,#7a1626 0%,#9b1c2e 62%,#b0362c 100%);color:#fff8ea;border-bottom:4px solid var(--gold)}
.kr-brand{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#f6d488;font-weight:600}
.kr-head h1{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:38px;line-height:1.12;margin:8px 0 8px;text-wrap:balance}
.kr-sub{font-size:17px;color:#fff1dc}.kr-sub2{font-size:14.5px;color:#f3d9c4;margin-top:2px}
.kr-top{padding:16px 20px 0}
.kr-toc{padding:16px 20px 4px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:15px}
.kr-toc b{flex-basis:100%;color:var(--mute);font-weight:600}
.kr-toc a{color:var(--red);text-decoration:none;font-weight:600;border:1px solid var(--line);background:var(--card);border-radius:8px;padding:6px 12px}
.kr-chap{padding:30px 20px 4px}
.kr-eyebrow{font-size:13px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--goldtx);margin-top:6px}
.kr-chhead{break-inside:avoid;break-after:avoid}.kr-chhead>h2,.kr-chap>h2{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:28px;line-height:1.2;color:var(--red);padding-top:16px;border-top:3px solid var(--gold);display:table;text-wrap:balance;break-after:avoid;break-inside:avoid}
.kr-chhead>h2 span,.kr-chap>h2 span{display:block;font-family:"Mukta",sans-serif;font-size:16px;font-weight:600;color:var(--goldtx);margin-top:2px}
.kr-sec{padding:18px 0 2px}
.kr-sec>h3{font-size:21px;font-weight:700;line-height:1.3;margin-bottom:12px}
.kr-sec>h3 span{font-size:15px;font-weight:600;color:var(--goldtx);margin-left:8px}
.kr-b{margin:0 0 16px}.kr-p{max-width:65ch}
.kr-glance{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.kr-tile{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:2px;min-width:0}
.kr-tile span{font-size:14px;color:var(--mute);font-weight:600}.kr-tile b{font-size:19px;line-height:1.3;font-weight:700}.kr-tile small{font-size:14.5px;color:var(--mute)}
.kr-tile.good{border-top-color:var(--good)}.kr-tile.care{border-top-color:var(--care)}.kr-tile.mixed{border-top-color:var(--mid)}
.kr-tile.wide{grid-column:1/-1;background:var(--sand);border-top-color:var(--red)}.kr-tile.wide b{font-size:17.5px;font-weight:600}
.kr-kv{display:grid;grid-template-columns:minmax(120px,38%) 1fr;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card)}
.kr-kv>div{padding:9px 14px;border-bottom:1px solid var(--line)}.kr-kv>div:nth-last-child(-n+2){border-bottom:0}.kr-kv .k{color:var(--mute);background:var(--sand);font-weight:600;font-size:15.5px}
.kr-tw{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
.kr table{border-collapse:collapse;width:100%;font-size:15.5px;font-variant-numeric:tabular-nums}
.kr th{font-weight:700;text-align:left;color:var(--red2);background:var(--sand);white-space:nowrap}.kr th,.kr td{padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:top}.kr tr:last-child td{border-bottom:0}
.kr-cards{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.kr-card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:12px;padding:13px 16px;display:flex;flex-direction:column;gap:5px}
.kr-card.good{border-left-color:var(--good)}.kr-card.care{border-left-color:var(--care)}.kr-card.mixed{border-left-color:var(--mid)}
.kr-card h3{font-size:17.5px;font-weight:700;line-height:1.35}.kr-card p{font-size:16.5px}
.kr-note{border-radius:12px;padding:11px 15px;font-size:15.5px;background:var(--sand);border:1px dashed #d5bf9c;color:var(--mute)}
.kr-note b{color:var(--ink);font-weight:700;margin-right:6px}.kr-note.lock{border-color:var(--gold)}.kr-note.lock b{color:var(--goldtx)}.kr-note.warn{border-color:var(--care);background:var(--carebg);color:var(--ink)}.kr-note.warn b{color:var(--care)}.kr-note.safety{border-color:var(--care);background:var(--carebg);color:var(--ink)}.kr-note.safety b{color:var(--care)}
.kr-depth{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px}
.kr-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}
.kr-step{font-size:14px;text-align:center;color:var(--mute);padding-top:9px;border-top:5px solid var(--line)}.kr-step.on{color:var(--ink);font-weight:700;border-top-color:var(--red)}
.kr-depth p{font-size:16px}.kr-depth .next{color:var(--goldtx);font-weight:600;margin-top:6px}
.kr-kundli{display:flex;flex-direction:column;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}.kr-kundli svg{width:100%;max-width:360px;height:auto}
.kr-cap{font-size:14.5px;color:var(--mute);text-align:center}
.kr-bars{display:grid;gap:10px}.kr-bar{display:grid;grid-template-columns:84px 1fr;gap:3px 10px;align-items:center;font-size:16px;font-weight:600}
.kr-track{height:12px;border-radius:6px;background:#efe2cc;position:relative;overflow:visible}.kr-fill{position:absolute;top:0;bottom:0;border-radius:6px;background:var(--gold)}.kr-fill.neg{background:var(--care)}
.kr-bar small{grid-column:2;color:var(--mute);font-size:14.5px;font-weight:400}
.kr-dasha{display:flex;height:38px;border-radius:10px;overflow:hidden;border:1px solid var(--line);margin-bottom:10px}
.kr-dasha div{display:flex;align-items:center;justify-content:center;font-size:13.5px;font-weight:600;color:var(--mute);background:var(--sand);border-right:1px solid #fff;min-width:0;overflow:hidden}
.kr-dasha div.now{background:var(--red);color:#fff}
.kr table.kr-grid{font-size:13px;text-align:center;table-layout:fixed}.kr-grid th,.kr-grid td{padding:7px 1px;text-align:center;overflow:hidden}.kr-grid th{font-size:12px;white-space:nowrap}.kr-grid th:first-child,.kr-grid td:first-child{width:40px}.kr-grid td:first-child{font-weight:700;text-align:left;padding-left:8px}.kr-grid td.good{background:var(--goodbg);color:var(--good);font-weight:700}.kr-grid td.care{background:var(--carebg);color:var(--care);font-weight:700}.kr-grid td.mixed{color:var(--mid)}
.kr-months{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.kr-mon{border-radius:10px;padding:8px 4px;text-align:center;background:var(--card);border:1px solid var(--line);border-bottom-width:5px}
.kr-mon b{display:block;font-weight:700;font-size:15.5px}.kr-mon span{font-size:13px;color:var(--mute)}
.kr-mon.good{border-bottom-color:var(--good);background:var(--goodbg)}.kr-mon.care{border-bottom-color:var(--care);background:var(--carebg)}.kr-mon.mixed{border-bottom-color:#d9b453}
.kr-cal{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;max-width:400px}
.kr-cal i{font-style:normal;text-align:center;font-size:13.5px;color:var(--mute);font-weight:600}
.kr-day{aspect-ratio:1;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:16px;position:relative;background:var(--sand);color:var(--mute);font-variant-numeric:tabular-nums}
.kr-day.good{background:var(--goodbg);color:var(--good);font-weight:700;border:1.5px solid var(--good)}.kr-day.rest{background:var(--card);border:1.5px dashed var(--care);color:var(--care)}
.kr-day sup{position:absolute;top:0;right:4px;font-size:10.5px;font-weight:700;color:var(--red)}
.kr-tones{display:grid;gap:10px}.kr-tone{display:grid;grid-template-columns:1fr auto;gap:5px 10px;padding:13px 16px;background:var(--card);border:1px solid var(--line);border-radius:12px}
.kr-tone h3{font-size:18px;font-weight:700}.kr-tone p{grid-column:1/-1;font-size:16.5px}.kr-tone p.tip{color:var(--goldtx);font-weight:600;font-size:16px}
.kr-pill{font-size:13.5px;border-radius:999px;padding:2px 12px;align-self:start;white-space:nowrap;font-weight:700}
.kr-pill.good{background:var(--goodbg);color:var(--good)}.kr-pill.care{background:var(--carebg);color:var(--care)}.kr-pill.mixed,.kr-pill.split{background:var(--midbg);color:var(--mid)}.kr-pill.careonly{background:#e9eff5;color:#2f4357}
.kr-list{margin:0;padding-left:22px;display:grid;gap:7px;max-width:65ch}
.kr-foot{padding:26px 20px 32px;display:grid;gap:12px}
.kr-cta{border-radius:14px;padding:18px 20px;background:linear-gradient(150deg,#7a1626,#9b1c2e);color:#fff8ea;border-bottom:4px solid var(--gold)}
.kr-cta a{color:#f6d488;font-weight:700}.kr-cta strong{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:22px;display:block;margin-bottom:4px}
.kr-small{font-size:14px;color:var(--mute)}
.kr-chhead>.kr-eyebrow{font-size:13px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--goldtx);margin-bottom:2px}
.kr-lead{font-size:18px;line-height:1.5;color:var(--ink);margin:10px 0 6px;max-width:62ch;font-weight:600}
.kr-h4{display:flex;align-items:center;gap:10px;margin:22px 0 10px;font-size:18.5px;font-weight:700;color:var(--red2);break-after:avoid}
.kr-h4 i{font-style:normal;flex:0 0 28px;height:28px;border-radius:50%;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px}
.kr-h4 small{font-weight:600;font-size:14.5px;color:var(--mute);margin-left:auto}
.kr-ans{border:1px solid #e6dcc8;border-left:6px solid var(--gold);border-radius:12px;padding:14px 18px;margin:14px 0;break-inside:avoid}.kr-ans.good{border-left-color:#2e6b3a}.kr-ans.care{border-left-color:#a4472c}.kr-ans h3{margin:0 0 6px;font-size:20px}.kr-ans h3 span{font-weight:400;font-size:15px;margin-left:8px;color:#5b4a3a}.kr-ans-s{font-size:18px;margin:8px 0}.kr-ans-h{font-weight:700;margin:10px 0 2px}.kr-ans-p{background:#fbf5e8;border-radius:8px;padding:8px 12px;margin:10px 0 0}.kr-ans-c{font-size:16px;color:#4a3b2c;margin:8px 0 0}.kr-why{display:block;font-size:15px;color:#5b4a3a;margin-top:2px}
.kr-callout{border-radius:12px;padding:14px 18px;background:#fff6e2;border-left:6px solid var(--gold);font-size:17px}
.kr-callout b,.kr-callout strong{color:var(--red2)}
.kr-fault{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.kr-fh{display:flex;align-items:center;gap:10px;padding:12px 16px;background:var(--sand);border-bottom:1px solid var(--line)}
.kr-fid{font-weight:700;font-size:13px;background:var(--red);color:#fff;border-radius:6px;padding:2px 8px}
.kr-fh h3{font-size:19px;font-weight:700;line-height:1.25}.kr-fh h3 span{font-weight:600;color:var(--goldtx);font-size:15px;margin-left:6px}
.kr-chips{display:flex;flex-wrap:wrap;gap:6px;margin-left:auto}.kr-chip{font-size:12.5px;font-weight:700;border-radius:999px;padding:2px 10px;background:var(--carebg);color:var(--care)}
.kr-chip.soft{background:var(--goodbg);color:var(--good)}.kr-chip.you{background:var(--red);color:#fff}
.kr-fb{padding:12px 16px;display:grid;gap:8px}
.kr-meta{font-size:15.5px;color:var(--mute);font-style:italic}
.kr-dl{display:grid;grid-template-columns:132px 1fr;gap:6px 14px;font-size:16px}.kr-dl dt{font-weight:700;color:var(--red2)}.kr-dl dd{margin:0}
.kr-pst{margin:12px 0 4px}.kr-pst h5{font-size:16.5px;font-weight:700;color:var(--red);display:flex;align-items:center;gap:8px;margin-bottom:4px}
.kr-pst h5 i{font-style:normal;font-size:12.5px;color:#fff;background:var(--gold);border-radius:50%;width:21px;height:21px;display:inline-flex;align-items:center;justify-content:center}
.kr-pst p{margin:4px 0}.kr-two{display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:15.5px}.kr-two span{border-radius:8px;padding:6px 10px}.kr-two .g{background:var(--goodbg)}.kr-two .s{background:var(--carebg)}
.kr-flt{margin:6px 0;padding-left:18px}.kr-flt li{margin:4px 0}.kr-small{font-size:15px;color:var(--mute)}
.kr-todo{list-style:none;padding:0;margin:4px 0;display:grid;gap:6px}.kr-todo li{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;padding:7px 10px;border-radius:9px;background:#fffdf8;border:1px solid var(--line);font-size:16px}
@media(max-width:560px){.kr-two{grid-template-columns:1fr}}
.kr-rem{list-style:none;margin:4px 0 0;padding:0;display:grid;gap:6px}
.kr-rem li{display:grid;grid-template-columns:86px 1fr auto;gap:8px;align-items:start;padding:7px 10px;border-radius:9px;background:#fffdf8;border:1px solid var(--line);font-size:16px}
.kr-rem li b{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--goldtx);padding-top:2px}
.kr-tag{font-size:12.5px;font-weight:700;border-radius:999px;padding:1px 9px;background:var(--goodbg);color:var(--good);white-space:nowrap}.kr-tag.off{background:var(--sand);color:var(--mute)}
.kr-q{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--mid);border-radius:12px;padding:12px 16px;display:grid;gap:8px;break-inside:avoid}
.kr-q.good{border-left-color:var(--good)}.kr-q.care{border-left-color:var(--care)}
.kr-qh{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.kr-qh h3{font-size:18.5px;font-weight:700;margin-right:auto}
.kr-sides{display:grid;grid-template-columns:1fr 1fr;gap:8px}.kr-side{border-radius:9px;padding:8px 10px;font-size:15px;background:var(--goodbg)}.kr-side.adv{background:var(--carebg)}
.kr-side b{display:block;font-size:12.5px;text-transform:uppercase;letter-spacing:.06em}.kr-side.pos b{color:var(--good)}.kr-side.adv b{color:var(--care)}
.kr-why{margin:0;padding-left:20px;font-size:15.5px;color:var(--mute);display:grid;gap:4px}
.kr-do{margin:0;padding:0;list-style:none;display:grid;gap:5px}.kr-do li{padding-left:24px;position:relative;font-size:16.5px}.kr-do li:before{content:"→";position:absolute;left:2px;color:var(--red);font-weight:700}
.kr-plan{display:grid;gap:10px}
.kr-pcol{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;break-inside:avoid}
.kr-pcol h4{margin:0 0 8px;font-size:16px;text-transform:uppercase;letter-spacing:.08em;color:var(--red2);display:flex;gap:8px;align-items:center}
.kr-pcol h4 small{text-transform:none;letter-spacing:0;color:var(--mute);font-weight:600;margin-left:auto;font-size:14px}
.kr-check{list-style:none;margin:0;padding:0;display:grid;gap:6px}.kr-check li{padding-left:28px;position:relative;font-size:16.5px}
.kr-check li:before{content:"";position:absolute;left:2px;top:4px;width:15px;height:15px;border:2px solid var(--gold);border-radius:4px}
.kr-check li em{font-style:normal;font-size:13.5px;color:var(--goldtx);font-weight:600}
.kr-ladder{list-style:none;margin:0;padding:0 0 0 18px;border-left:3px solid var(--line);display:grid;gap:12px}
.kr-ladder>li{position:relative;padding-left:14px}.kr-ladder>li:before{content:attr(data-n);position:absolute;left:-33px;top:0;width:26px;height:26px;border-radius:50%;background:var(--gold);color:#fff;font-weight:700;font-size:13.5px;display:flex;align-items:center;justify-content:center}
.kr-ladder h5{margin:0 0 4px;font-size:16.5px;font-weight:700}.kr-ladder ul{margin:0;padding-left:18px;display:grid;gap:4px;font-size:16px}
@media(max-width:560px){.kr-dl{grid-template-columns:1fr}.kr-dl dt{margin-top:4px}.kr-sides{grid-template-columns:1fr}.kr-rem li{grid-template-columns:1fr}.kr-chips{margin-left:0}}
@media print{.kr-fault,.kr-q,.kr-pcol{break-inside:auto}.kr-fh,.kr-qh,.kr-meta,.kr-sec>h3,.kr-h4,.kr-pcol h4,.kr-cap{break-after:avoid-page}
 .kr-fh{break-inside:avoid}.kr-fault .kr-fb>*:first-child,.kr-q>*:nth-child(2){break-before:avoid-page}.kr-rem li,.kr-dl dd,.kr-callout,.kr-ladder>li,.kr-sides,.kr-check li,.kr-calw,.kr-todo li,.kr-flt li,.kr-two{break-inside:avoid}.kr-pst h5{break-after:avoid-page}
 .kr-ladder{border-left-color:transparent}.kr-ladder>li{border-left:3px solid var(--line);margin-left:-21px;padding-left:32px}.kr-ladder>li:before{left:-14px}}
.kr-marks{margin-top:10px;border-top:1px dashed var(--line);padding-top:8px}.kr-marks h4{break-after:avoid;page-break-after:avoid;font-size:15px;color:var(--goldtx);font-weight:700;margin:0 0 6px}.kr-mark{margin:0 0 10px;break-inside:avoid}.kr-mark b{display:block;font-size:16px;color:var(--red2)}.kr-mark dl{display:grid;grid-template-columns:118px 1fr;gap:2px 10px;margin:4px 0 0;font-size:15.5px}.kr-mark dt{color:var(--mute);font-weight:600}.kr-mark dd{margin:0}
.kr-l{display:block}.kr-l+.kr-l{margin-top:6px}
.kr-num{font-style:normal;font-size:14px;font-weight:700;color:#fff;background:var(--gold);border-radius:6px;padding:1px 7px;margin-right:9px;vertical-align:2px}
.kr-trad{font-size:15.5px;background:#fbf3e2;border-left:3px solid var(--gold);border-radius:6px;padding:6px 10px}
.kr-astro{font-size:14px;color:var(--mute);background:var(--sand);border-radius:8px;padding:6px 10px}.kr-astro b{color:var(--goldtx)}
.kr-zero{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--mute)}
@media(max-width:480px){.kr-head h1{font-size:31px}.kr-months{grid-template-columns:repeat(4,1fr)}.kr-chap{padding:26px 16px 2px}.kr-head,.kr-foot,.kr-top,.kr-toc{padding-left:16px;padding-right:16px}.kr-chhead>h2{font-size:25px}}
@media print{.kr{max-width:none;zoom:1.44}.kr-chap{padding-bottom:0!important}.kr-sec:last-child{padding-bottom:0}.kr-sec:last-child>*:last-child,.kr-sec:last-child>*:last-child>*:last-child{margin-bottom:0!important}.kr-card.kr-long{break-inside:auto!important;page-break-inside:auto!important}.kr-toc{display:none}.kr-tw table{table-layout:fixed}.kr td,.kr th{overflow-wrap:break-word;hyphens:auto}.kr th{white-space:normal!important}.kr-cards{grid-template-columns:1fr}.kr-glance{grid-template-columns:1fr 1fr}.kr-bars{break-inside:avoid}.kr-card,.kr-tone,.kr-tile,.kr-kundli,.kr-bar,.kr-note,.kr-depth,tr,.kr-months,.kr-cal,.kr-tw,.kr-tw table{break-inside:avoid;page-break-inside:avoid}.kr-chap>h2,.kr-sec>h3{break-after:avoid}}
`;
const HPOS = [[150, 78], [75, 34], [34, 78], [75, 152], [34, 228], [75, 272], [150, 228], [225, 272], [266, 228], [225, 152], [266, 78], [225, 34]];
const NPOS = [[150, 132], [75, 64], [60, 78], [132, 154], [60, 228], [75, 244], [150, 176], [225, 244], [240, 228], [168, 154], [240, 78], [225, 64]];
function kundliSVG(houses, top) {
  // colours are written on each element so the chart survives being drawn into a PDF
  const F = ' font-family="Mukta, sans-serif" text-anchor="middle"';
  let s = '<svg viewBox="0 0 300 300" role="img" aria-label="Kundli chart" xmlns="http://www.w3.org/2000/svg"><rect x="2" y="2" width="296" height="296" fill="#fffdf8" stroke="#c98a1b" stroke-width="2"/><path d="M2 2L298 298M298 2L2 298M150 2L2 150L150 298L298 150Z" fill="none" stroke="#c98a1b" stroke-width="1.5"/>';
  houses.forEach((h, i) => {
    s += "<text" + F + ' fill="#99590a" font-size="11" x="' + NPOS[i][0] + '" y="' + NPOS[i][1] + '">' + h.sign + "</text>";
    const pl = h.planets, side = [2, 4, 8, 10].includes(i), per = side ? 2 : 3, rows = [];
    for (let k = 0; k < pl.length; k += per) rows.push(pl.slice(k, k + per));
    rows.forEach((r, k) => { s += "<text" + F + ' fill="#2a1a14" font-weight="700" font-size="' + (side ? 12 : 13.5) + '" x="' + (side ? (HPOS[i][0] < 150 ? 38 : 262) : HPOS[i][0]) + '" y="' + (HPOS[i][1] + k * 14 - (rows.length - 1) * 7) + '">' + esc(r.join(" ")) + "</text>"; });
  });
  return s + "<text" + F + ' fill="#9b1c2e" font-size="10" font-weight="600" x="150" y="18">' + esc(top || "1st house") + "</text></svg>";
}
function blockHTML(b) {
  switch (b.t) {
    case "p": return '<p class="kr-b kr-p">' + rich(b.x) + "</p>";
    case "answers": return b.items.map(a => '<div class="kr-b kr-ans ' + a.tone + '"><h3>' + esc(a.h) + (a.hi ? "<span>" + esc(a.hi) + "</span>" : "") + '</h3><b class="kr-pill ' + a.tone + '">' + CTONE[a.tone] + '</b>' + (a.short ? '<p class="kr-ans-s">' + rich(a.short) + "</p>" : "") + (a.why ? '<p class="kr-ans-w">' + rich(a.why) + "</p>" : "") +
      (a.diag && a.diag.length ? '<p class="kr-ans-h">What your chart shows</p><ul class="kr-list">' + a.diag.map(x => "<li>" + rich(x) + "</li>").join("") + "</ul>" : "") + (a.side ? '<p class="kr-ans-p"><b>On your side:</b> ' + rich(a.side) + ".</p>" : "") +
      (a.steps && a.steps.length ? '<p class="kr-ans-h">' + (a.rem && a.rem.length ? "Do first" : "What to do") + '</p><ul class="kr-check">' + a.steps.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
      (a.rem && a.rem.length ? '<p class="kr-ans-h">Jyotish remedies for this</p><ul class="kr-check">' + a.rem.map(r => "<li>" + rich(r.x) + '<small class="kr-why">Why: ' + esc(r.why) + "</small></li>").join("") + "</ul>" : "") +
      (a.cond && a.cond.length ? '<p class="kr-ans-h">Live it from your chart</p><ul class="kr-check">' + a.cond.map(r => "<li>" + rich(r.x) + '<small class="kr-why">Why: ' + esc(r.why) + "</small></li>").join("") + "</ul>" : "") +
      (a.safe ? '<p class="kr-ans-c">' + rich(a.safe) + "</p>" : "") + (a.phase ? '<p class="kr-ans-p">' + rich(a.phase) + "</p>" : "") + (a.care ? '<p class="kr-ans-c">' + rich(a.care) + "</p>" : "") + "</div>").join("");
    case "h4": return '<h4 class="kr-h4">' + (b.n ? "<i>" + esc(b.n) + "</i>" : "") + esc(b.x) + (b.sub ? "<small>" + esc(b.sub) + "</small>" : "") + "</h4>";
    case "callout": return '<div class="kr-b kr-callout">' + rich(b.x) + "</div>";
    case "fault": { const f = b.f, S = planetStory(f), tg = t => t ? '<span class="kr-tag' + (/^x:/.test(t) ? " off" : "") + '">' + esc(TAG_NAME[t] || t.replace(/^x:/, "")) + "</span>" : "";
      const step = (n, h, body) => '<div class="kr-pst"><h5><i>' + n + "</i>" + esc(h) + "</h5>" + body + "</div>";
      return '<div class="kr-b kr-fault"><div class="kr-fh"><span class="kr-fid">' + esc(f.id) + "</span><h3>" + esc(f.planet) + "<span>" + esc(f.hi || "") + "</span></h3>" +
        '<div class="kr-chips">' + (f.is_lagna_lord ? '<span class="kr-chip you">your main planet (lagna lord)</span>' : "") + "</div></div>" +
        '<div class="kr-fb"><p class="kr-meta">' + esc(cap1(S.tag)) + "</p>" +
        step(1, "Who " + S.nm + " is", "<p>" + esc(S.who.join(" ")) + '</p><p class="kr-two"><span class="g">' + esc(S.best) + '</span><span class="s">' + esc(S.worst) + "</span></p>") +
        step(2, "How " + S.nm + " behaves in your chart", "<p>" + esc(S.intro) + "</p>" + (S.faults.length ? '<ul class="kr-flt">' +
          S.faults.map(x => "<li><b>" + esc(x.name) + ".</b> Like " + esc(x.like) + "." + (x.notice.length ? " It can show as " + esc(x.notice.join("; ")) + "." : "") + "</li>").join("") + "</ul>" : "") +
          (S.touches.length ? '<p class="kr-small">Shows up in your questions: <b>' + esc(S.touches.join(", ")) + "</b>.</p>" : "")) +
        step(3, "Your strategy", '<p><b>Your rule' + (S.rules.length > 1 ? "s" : "") + ".</b> " + esc(S.rules.join(". ")) + ". " + esc(S.why) + "</p>" + (S.check ? '<p><b>Day-30 check.</b> ' + esc(S.check) + "</p>" : "")) +
        step(4, "What to do", '<ul class="kr-todo">' + S.doList.map(r => "<li><span>" + esc(r.x) + ".</span>" + tg(r.tag) + "</li>").join("") + "</ul>") +
        "</div></div>"; }
    case "qcard": { const a = b.a;
      return '<div class="kr-b kr-q ' + a.tone + '"><div class="kr-qh"><h3>' + esc(a.title) + '</h3><span class="kr-pill ' + a.tone + '">' + TONE_WORD[a.tone] + "</span>" + (a.conf ? '<span class="kr-pill mixed">sure: ' + esc(a.conf) + "</span>" : "") + (a.faults && a.faults.length ? '<span class="kr-pill mixed">' + esc(a.faults.join(" ")) + "</span>" : "") + "</div>" +
        (a.sides ? '<div class="kr-sides"><div class="kr-side pos"><b>Helps · ' + esc(a.sides[0].level) + "</b>" + esc(a.sides[0].what) + "</div><div class=\"kr-side adv\"><b>Presses · " + esc(a.sides[1].level) + "</b>" + esc(a.sides[1].what) + "</div></div>" : "") +
        (a.line ? "<p>" + rich(a.line) + "</p>" : "") +
        (a.why && a.why.length ? '<ul class="kr-why">' + a.why.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
        (a.do && a.do.length ? '<ul class="kr-do">' + a.do.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
        (a.practice && a.practice.length ? '<p class="kr-trad"><b>Traditional practice (optional):</b> ' + esc(a.practice.join("; or ")) + ".</p>" : "") +
        (a.notes && a.notes.length ? '<p class="kr-astro"><b>For your astrologer:</b> ' + esc(a.notes.join(" ")) + "</p>" : "") +
        (a.care ? '<p class="kr-meta">' + esc(a.care) + "</p>" : "") + "</div>"; }
    case "plan": return '<div class="kr-b kr-plan">' + b.cols.filter(c => c.items.length).map(c => '<div class="kr-pcol"><h4>' + esc(c.h) + (c.sub ? "<small>" + esc(c.sub) + "</small>" : "") + '</h4><ul class="kr-check">' + c.items.map(x => "<li>" + esc(x).replace(/\(([A-Z][a-z]+ card)\)$/, "<em>$1</em>") + "</li>").join("") + "</ul></div>").join("") + "</div>";
    case "ladder": return '<ol class="kr-b kr-ladder">' + b.items.map((st, i) => '<li data-n="' + (i + 1) + '"><h5>' + esc(st.when) + "</h5><ul>" + st.do.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul></li>").join("") + "</ol>";
    case "glance": return '<div class="kr-b kr-glance">' + b.items.map(g => '<div class="kr-tile ' + (g.tone || "") + (g.wide ? " wide" : "") + '"><span>' + esc(g.k) + "</span><b>" + esc(g.v) + "</b>" + (g.x ? "<small>" + esc(g.x) + "</small>" : "") + "</div>").join("") + "</div>";
    case "kv": return '<div class="kr-b kr-kv">' + b.rows.map(r => '<div class="k">' + esc(r[0]) + "</div><div>" + rich(r[1]) + "</div>").join("") + "</div>";
    case "table": return '<div class="kr-b kr-tw"><table><thead><tr>' + b.head.map(h => "<th>" + esc(h) + "</th>").join("") + "</tr></thead><tbody>" + b.rows.map(r => "<tr>" + r.map(x => "<td>" + rich(x) + "</td>").join("") + "</tr>").join("") + "</tbody></table></div>";
    case "cards": return '<div class="kr-b kr-cards">' + b.items.map(c => '<div class="kr-card ' + (c.tone || "") + (String(c.x || "").length > 700 || c.marks ? " kr-long" : "") + '"><h3>' + esc(c.h) + "</h3><p>" + rich(c.x) + "</p>" + (c.marks ? '<div class="kr-marks"><h4>Marks in this chart, explained</h4>' + c.marks.map(m => '<div class="kr-mark"><b>' + esc(m.term) + '</b><dl><dt>Means</dt><dd>' + rich(m.means) + '</dd><dt>How it affects you</dt><dd>' + rich(m.affects) + '</dd><dt>What we do</dt><dd>' + rich(m.act) + '</dd><dt>What to expect</dt><dd>' + rich(m.expect) + "</dd></dl></div>").join("") + "</div>" : "") + "</div>").join("") + "</div>";
    case "note": return '<div class="kr-b kr-note ' + b.kind + '"><b>' + esc(b.label || { lock: "Locked", warn: "Please check", info: "Note", safety: "Important" }[b.kind]) + "</b>" + rich(b.x) + "</div>";
    case "list": return '<ul class="kr-b kr-list">' + b.items.map(x => "<li>" + rich(x) + "</li>").join("") + "</ul>";
    case "depth": return '<div class="kr-b kr-depth"><p class="kr-cap" style="text-align:left;margin-bottom:6px">Details you gave (filled = given)</p><div class="kr-steps">' + b.labels.map((l, i) => '<div class="kr-step' + (i < b.level ? " on" : "") + '">' + l + "</div>").join("") + "</div><p><b>Depth " + b.level + " of 4.</b> This report covers: " + esc(b.gives) + ".</p>" + (b.next ? '<p class="next">' + esc(b.next) + "</p>" : "") + "</div>";
    case "kundli": return '<figure class="kr-b kr-kundli" style="margin-left:0;margin-right:0">' + kundliSVG(b.houses, b.top) + '<figcaption class="kr-cap">' + esc(b.title) + esc(b.cap !== undefined ? b.cap : ". Small numbers are signs (1 Aries to 12 Pisces).") + "</figcaption></figure>";
    case "bars": return '<div class="kr-b kr-bars">' + b.items.map(it => { const span = b.max - b.min, z = (0 - b.min) / span * 100, v = (Math.max(b.min, Math.min(b.max, it.value)) - b.min) / span * 100, l = Math.min(z, v), w = Math.max(Math.abs(v - z), 1.5);
      return '<div class="kr-bar"><span>' + esc(it.label) + '</span><div class="kr-track"><div class="kr-fill' + (it.value < 0 ? " neg" : "") + '" style="left:' + l.toFixed(1) + "%;width:" + w.toFixed(1) + '%"></div><i class="kr-zero" style="left:' + z.toFixed(1) + '%"></i></div><small>' + esc(it.note) + "</small></div>"; }).join("") + "</div>";
    case "dasha": { const t0 = b.items[0].start, t1 = b.items[b.items.length - 1].end;
      return '<div class="kr-b"><div class="kr-dasha">' + b.items.map(d => '<div class="' + (d.now ? "now" : "") + '" style="flex:' + ((d.end - d.start) / (t1 - t0) * 100).toFixed(2) + ' 0 0">' + ((d.end - d.start) / (t1 - t0) > 0.045 ? ABBR[d.lord] : "") + "</div>").join("") + '</div><div class="kr-tw"><table><thead><tr><th>Mahadasha</th><th>Period</th><th>Age</th></tr></thead><tbody>' + b.items.map(d => "<tr><td>" + (d.now ? "Now: " : "") + esc(d.lord) + "</td><td>" + esc(d.label) + "</td><td>" + esc(d.age) + "</td></tr>").join("") + "</tbody></table></div></div>"; }
    case "grid": return '<div class="kr-b"><p class="kr-cap" style="margin-bottom:8px;text-align:left">' + esc(b.title) + '</p><div class="kr-tw"><table class="kr-grid"><thead><tr><th></th>' + b.cols.map(x => "<th>" + esc(x) + "</th>").join("") + "</tr></thead><tbody>" + b.rows.map(r => "<tr><td>" + r.label + "</td>" + r.cells.map(t => '<td class="' + t + '">' + { good: "Good", mixed: "Mix", care: "Slow" }[t] + "</td>").join("") + "</tr>").join("") + "</tbody></table></div><p class=\"kr-cap\" style=\"margin-top:6px;text-align:left\">Good: supportive. Mix: mixed. Slow: go steady.</p></div>";
    case "months": return '<div class="kr-b kr-months">' + b.items.map(m => '<div class="kr-mon ' + m.tone + '"><b>' + m.label + "</b><span>" + TONE_WORD[m.tone] + "</span></div>").join("") + "</div>";
    case "cal": return '<div class="kr-b kr-calw"><p class="kr-cap" style="margin-bottom:8px;text-align:left">' + esc(b.title) + '</p><div class="kr-cal">' + ["S", "M", "T", "W", "T", "F", "S"].map(d => "<i>" + d + "</i>").join("") + "<span></span>".repeat(b.startDow) + b.days.map(d => '<div class="kr-day ' + d.kind + '">' + d.d + (d.mark ? "<sup>" + d.mark + "</sup>" : "") + "</div>").join("") + "</div></div>";
    case "tones": return '<div class="kr-b kr-tones">' + b.items.map(t => '<div class="kr-tone"><h3>' + esc(t.label) + '</h3><span class="kr-pill ' + t.tone + '">' + TONE_WORD[t.tone] + "</span><p>" + rich(t.line) + "</p>" + (t.tip ? '<p class="tip">' + rich(t.tip) + "</p>" : "") + "</div>").join("") + "</div>";
  }
  return "";
}
function chapterGroups(R) { const g = []; for (const s of R.sections) { const l = g[g.length - 1]; if (l && l.ch === s.ch) l.items.push(s); else g.push({ ch: s.ch, items: [s] }); } for (const x of g) x.title = x.items.length === 1 ? [x.items[0].title, x.items[0].hi] : R.chapters[x.ch]; return g; }
const CTONE = { good: "Supported", mixed: "Some help, some effort", care: "Needs more effort", careonly: "Care steps", split: "Chart: supportive · You: hard" };
function renderHTML(R) {
  if (R.error) return '<article class="kr"><div class="kr-top"><div class="kr-note warn"><b>Please check</b>' + esc(R.error) + "</div></div></article>";
  const m = R.meta, G = chapterGroups(R);
  let h = '<article class="kr"><div class="kr-head"><div class="kr-brand">' + esc(m.cta.name) + "</div><h1>" + esc(m.name || "Your kundli report") + '</h1><p class="kr-sub">' + esc(m.scopeLabel) + (m.born ? " · " + esc((m.ui && m.ui.born) || "Born") + " " + esc(m.born) : "") + '</p><p class="kr-sub2">' + esc(m.ui && m.ui.made ? m.ui.made + ": " : "Kundli report, made on ") + esc(m.generated) + "</p></div>";
  if (R.warnings.length) h += '<div class="kr-top">' + R.warnings.map(w => blockHTML({ t: "note", kind: "warn", x: w })).join("") + "</div>";
  if (G.length > 3) h += '<nav class="kr-toc"><b>' + esc((m.ui && m.ui.toc) || "In this report") + '</b>' + G.map(g => '<a href="#krc-' + g.ch + '">' + esc(g.title[0]) + "</a>").join("") + "</nav>";
  G.forEach((g, gi) => {
    const lead = (typeof CHAPTER_LEAD !== "undefined" && CHAPTER_LEAD[g.ch]) || "";
    h += '<section class="kr-chap' + (/^Part 3/.test(g.items[0].eyebrow || "") ? " kr-calc" : "") + '" id="krc-' + g.ch + '"' + (g.items[0].newPage ? ' style="break-before:page;page-break-before:always"' : "") + '><header class="kr-chhead"><div class="kr-eyebrow">' + esc(g.items[0].eyebrow || "Part " + (gi + 1)) + "</div><h2>" + esc(g.title[0]) + "<span>" + esc(g.title[1]) + "</span></h2>" + (lead ? '<p class="kr-lead">' + esc(lead) + "</p>" : "") + "</header>";
    g.items.forEach((s, si) => { h += '<div class="kr-sec" id="kr-' + s.id + '"' + (si > 0 && s.newPage ? ' style="break-before:page;page-break-before:always"' : "") + '>' + (g.items.length > 1 ? '<h3><i class="kr-num">' + (gi + 1) + "." + (si + 1) + "</i>" + esc(s.title) + "<span>" + esc(s.hi) + "</span></h3>" : "") + s.blocks.map(blockHTML).join("") + "</div>"; });
    h += "</section>";
  });
  h += '<div class="kr-foot"><div class="kr-cta"><strong>' + esc((m.ui && m.ui.ctaHead) || "Talk it through with Sakshi") + '</strong>' + esc((m.ui && m.ui.cta) || m.cta.line) + ' WhatsApp <a href="' + m.cta.url + '" target="_blank" rel="noopener">' + m.cta.phone + '</a>.</div><p class="kr-small">' + esc((m.ui && m.ui.foot) || "Traditional guidance for reflection, not a prediction.") + ' Report engine v' + R.version + ".</p></div></article>";
  return h;
}
function blockText(b) {
  switch (b.t) {
    case "p": return plain(b.x);
    case "answers": return b.items.map(a => "## " + a.h + " [" + CTONE[a.tone] + "]" + (a.short ? "\n" + plain(a.short) : "") + (a.why ? "\n" + plain(a.why) : "") + (a.diag && a.diag.length ? "\nWhat your chart shows:\n" + a.diag.map(x => "  - " + plain(x)).join("\n") : "") + (a.side ? "\nOn your side: " + plain(a.side) + "." : "") + (a.steps && a.steps.length ? "\n" + (a.rem && a.rem.length ? "Do first:" : "What to do:") + "\n" + a.steps.map(x => "  [ ] " + x).join("\n") : "") + (a.rem && a.rem.length ? "\nJyotish remedies for this:\n" + a.rem.map(r => "  [ ] " + plain(r.x) + "\n      Why: " + r.why).join("\n") : "") + (a.cond && a.cond.length ? "\nLive it from your chart:\n" + a.cond.map(r => "  [ ] " + plain(r.x) + "\n      Why: " + r.why).join("\n") : "") + (a.safe ? "\n(Practical) " + plain(a.safe) : "") + (a.phase ? "\n" + plain(a.phase) : "") + (a.care ? "\n(Care) " + plain(a.care) : "")).join("\n\n");
    case "h4": return "### " + (b.n ? b.n + ". " : "") + b.x + (b.sub ? " (" + b.sub + ")" : "");
    case "callout": return "> " + plain(b.x);
    case "fault": { const f = b.f, S = planetStory(f);
      return "[" + f.id + "] " + f.planet + (f.is_lagna_lord ? " (your lagna lord)" : "") + " · " + S.tag +
        "\n  1. Who " + S.nm + " is: " + S.who.join(" ") + " " + S.best + " " + S.worst +
        "\n  2. In your chart: " + S.intro + S.faults.map(x => "\n   · " + x.name + ". Like " + x.like + "." + (x.notice.length ? " It can show as " + x.notice.join("; ") + "." : "")).join("") +
        (S.touches.length ? "\n   Shows up in: " + S.touches.join(", ") + "." : "") +
        "\n  3. Strategy: " + S.rules.join(". ") + ". " + S.why + (S.check ? " Day-30 check: " + S.check : "") +
        "\n  4. What to do:" + S.doList.map(r => "\n   -> " + r.x + " [" + (TAG_NAME[r.tag] || r.tag.replace(/^x:/, "extra, ")) + "]").join(""); }
    case "qcard": { const a = b.a;
      return "[" + a.title + "] " + TONE_WORD[a.tone] + (a.conf ? " · sure: " + a.conf : "") + (a.faults && a.faults.length ? " · " + a.faults.join(" ") : "") +
        (a.sides ? "\n  Helps (" + a.sides[0].level + "): " + a.sides[0].what + "; presses (" + a.sides[1].level + "): " + a.sides[1].what : "") +
        (a.line ? "\n  " + plain(a.line) : "") + (a.why || []).map(x => "\n  · " + x).join("") + (a.do || []).map(x => "\n  -> " + x).join("") + (a.practice && a.practice.length ? "\n  Traditional practice (optional): " + a.practice.join("; or ") : "") + (a.notes && a.notes.length ? "\n  For your astrologer: " + a.notes.join(" ") : "") + (a.care ? "\n  " + a.care : ""); }
    case "plan": return b.cols.filter(c => c.items.length).map(c => c.h + (c.sub ? " (" + c.sub + ")" : "") + ":\n" + c.items.map(x => "  [ ] " + x).join("\n")).join("\n");
    case "ladder": return b.items.map((st, i) => (i + 1) + ". " + st.when + "\n" + st.do.map(x => "   - " + x).join("\n")).join("\n");
    case "glance": return b.items.map(g => "- " + g.k + ": " + g.v + (g.x ? " (" + g.x + ")" : "")).join("\n");
    case "kv": return b.rows.map(r => "- " + r[0] + ": " + r[1]).join("\n");
    case "table": return b.head.join(" | ") + "\n" + b.rows.map(r => r.join(" | ")).join("\n");
    case "cards": return b.items.map(c => "- " + c.h + "\n  " + c.x + (c.marks ? c.marks.map(m => "\n  * " + m.term + ". Means: " + m.means + " How it affects you: " + m.affects + " What we do: " + m.act + " What to expect: " + m.expect).join("") : "")).join("\n");
    case "note": return "(" + (b.label || { lock: "Locked", warn: "Please check", info: "Note", safety: "Important" }[b.kind]) + ") " + plain(b.x);
    case "list": return b.items.map(x => "- " + plain(x)).join("\n");
    case "depth": return "Depth " + b.level + " of 4. Covers: " + b.gives + "." + (b.next ? "\n" + b.next : "");
    case "kundli": return b.title + ":\n" + b.houses.map((h, i) => (b.hi ? "  भाव " + (i + 1) + " (" + SIGNS_HI[h.sign - 1] + "): " : "  House " + (i + 1) + " (" + SIGNS[h.sign - 1] + "): ") + (h.planets.join(" ") || "-")).join("\n");
    case "bars": return b.items.map(i => "- " + i.label + ": " + (Math.round(i.value * 10) / 10) + " (" + i.note + ")").join("\n");
    case "dasha": return b.items.map(d => (d.now ? "> " : "- ") + d.lord + ": " + d.label + " (age " + d.age + ")").join("\n");
    case "months": return b.items.map(m => m.label + ": " + TONE_WORD[m.tone]).join(", ");
    case "grid": return b.title + "\n" + ["Month"].concat(b.cols).join(" | ") + "\n" + b.rows.map(r => [r.label].concat(r.cells.map(t => ({ good: "Good", mixed: "Mix", care: "Slow" }[t]))).join(" | ")).join("\n");
    case "cal": return b.title + "\n  Bright days: " + b.days.filter(d => d.kind === "good").map(d => d.d).join(", ") + "\n  Rest days: " + (b.days.filter(d => d.kind === "rest").map(d => d.d).join(", ") || "none");
    case "tones": return b.items.map(t => "- " + t.label + " [" + TONE_WORD[t.tone] + "]: " + t.line + (t.tip ? " " + t.tip : "")).join("\n");
  }
  return "";
}
function renderText(R) {
  if (R.error) return R.error;
  const m = R.meta; let o = "KUNDLI REPORT: " + (m.name || "") + "\n" + m.scopeLabel + (m.born ? " · " + ((m.ui && m.ui.born) || "Born") + " " + m.born : "") + " · " + ((m.ui && m.ui.made) || "made on") + " " + m.generated + "\n";
  for (const w of R.warnings) o += "\n(Please check) " + w + "\n";
  for (const g of chapterGroups(R)) {
    o += "\n# " + g.title[0] + (g.title[1] ? " (" + g.title[1] + ")" : "") + "\n";
    for (const s of g.items) o += (g.items.length > 1 ? "\n## " + s.title + (s.hi ? " (" + s.hi + ")" : "") + "\n" : "") + s.blocks.map(blockText).join("\n\n") + "\n";
  }
  return o + "\n" + ((m.ui && m.ui.cta) || m.cta.line) + " WhatsApp " + m.cta.phone + " (" + m.cta.url + ")\n" + ((m.ui && m.ui.foot) || "Traditional guidance for reflection, not a prediction.") + "\n";
}
const FONT_LINK = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;600;700&family=Rozha+One&display=swap" rel="stylesheet">';
// Phone page (client copy): the PDF page is phone-shaped (108 x 192 mm, about 400 CSS px wide), so a phone shows it
// at about 100% zoom with no pinching. Body text 19px, nothing below 15px (phone reading guidance: 16px minimum body).
const PHONE_CSS = "@page{size:108mm 192mm;margin:5mm 4mm}" +
  ".kr p,.kr li,.kr td,.kr dd,.kr-kv div,.kr-ans-s,.kr-callout,.kr-card p,.kr-tone p{font-size:19px!important;line-height:1.55!important}" +
  ".kr-note,.kr-note b,.kr-ans-c{font-size:17px!important;line-height:1.5!important}.kr small,.kr-cap,.kr-why,.kr-tag,.kr-pill,.kr-sub,.kr-sub2,.kr-eyebrow,.kr-brand,.kr-small,.kr-ans h3 span,.kr-tile span,.kr-tile small{font-size:15.5px!important}" +
  ".kr-ans h3,.kr-sec>h3{font-size:21px!important}.kr-chap>header h2,.kr-chhead h2{font-size:27px!important}.kr-head h1{font-size:30px!important}" +
  ".kr-chhead,.kr-sec>h3{break-after:avoid;page-break-after:avoid}.kr-calc .kr-tw{overflow:visible!important}.kr-calc table{table-layout:auto}.kr-calc td,.kr-calc th{font-size:15.5px!important;line-height:1.35!important;padding:5px 4px!important;word-break:normal}" +
  ".kr-ans-h{font-size:18px!important}.kr-chap{padding:18px 10px 2px!important}.kr-head,.kr-foot,.kr-top{padding-left:12px!important;padding-right:12px!important}.kr-ans{padding:12px 12px!important}";
function renderDocument(R, opts) {
  const phone = opts && opts.phone;
  return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kundli report' + (R.meta && R.meta.name ? " - " + esc(R.meta.name) : "") + "</title>" + FONT_LINK + "<style>html,body{margin:0;background:#fffbf3}" + (phone ? "" : "@page{size:A4;margin:12mm}") + REPORT_CSS + (phone ? PHONE_CSS : "") + "</style></head><body>" + renderHTML(R) + "</body></html>";
}
