// ================= render.js : one renderer for the web page and the skill =================
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
const REPORT_CSS = `
.kr{--bg:#14112b;--surface:#1d1940;--raise:#262155;--line:#3b3572;--ink:#f1ecdf;--mute:#aca5cf;--gold:#d8b25c;--sindoor:#e8694a;--good:#7fd1a6;--care:#f2a55e;--mixed:#b9b3e0;
 font-family:"Mukta","Noto Sans Devanagari",system-ui,sans-serif;color:var(--ink);background:var(--bg);font-size:16px;line-height:1.55;max-width:760px;margin:0 auto}
.kr *{box-sizing:border-box}.kr h1,.kr h2,.kr h3,.kr p{margin:0}
.kr-head{padding:28px 20px 22px;border-bottom:1px solid var(--line);background:radial-gradient(120% 90% at 85% 0%,#2c2466 0%,transparent 60%)}
.kr-brand{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.kr-head h1{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:34px;line-height:1.1;margin:6px 0 10px;text-wrap:balance}
.kr-head h1 small{display:block;font-family:"Mukta",sans-serif;font-size:15px;color:var(--mute);font-weight:400;margin-top:6px}
.kr-meta{display:flex;flex-wrap:wrap;gap:6px 8px;font-size:13px}
.kr-chip{border:1px solid var(--line);border-radius:999px;padding:2px 10px;color:var(--mute);white-space:nowrap}
.kr-chip.t-calc{color:var(--good);border-color:#3f6f63}.kr-chip.t-A{color:var(--gold);border-color:#6d5c33}.kr-chip.t-B{color:var(--mixed)}.kr-chip.t-C{color:var(--care);border-color:#6f5238}
.kr-sec{padding:26px 20px 6px;border-bottom:1px solid var(--line)}
.kr-sec>header{display:flex;flex-direction:column;gap:6px;margin-bottom:14px}
.kr-sec h2{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:23px;line-height:1.2;text-wrap:balance}
.kr-sec h2 span{font-family:"Mukta",sans-serif;font-size:15px;color:var(--gold);margin-left:8px}
.kr-scope{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--sindoor)}
.kr-b{margin:0 0 16px}.kr-p{max-width:65ch}
.kr-kv{display:grid;grid-template-columns:minmax(120px,38%) 1fr;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.kr-kv>div{padding:8px 12px;border-bottom:1px solid var(--line)}.kr-kv>div:nth-last-child(-n+2){border-bottom:0}.kr-kv .k{color:var(--mute);background:var(--surface)}
.kr-tw{overflow-x:auto;border:1px solid var(--line);border-radius:10px}
.kr table{border-collapse:collapse;width:100%;font-size:14.5px;font-variant-numeric:tabular-nums}
.kr th{font-weight:600;text-align:left;color:var(--gold);background:var(--surface);white-space:nowrap}.kr th,.kr td{padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}.kr tr:last-child td{border-bottom:0}
.kr-cards{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(250px,1fr))}
.kr-card{background:var(--surface);border:1px solid var(--line);border-left:3px solid var(--line);border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:6px}
.kr-card.good{border-left-color:var(--good)}.kr-card.care{border-left-color:var(--care)}.kr-card.mixed{border-left-color:var(--mixed)}
.kr-card h3{font-size:16px;font-weight:600;line-height:1.3}.kr-card p{font-size:15px;color:#ddd6ee}.kr-card .kr-chip{align-self:flex-start;font-size:11.5px}
.kr-note{border-radius:10px;padding:10px 14px;font-size:14.5px;background:var(--surface);border:1px dashed var(--line);color:var(--mute)}
.kr-note b{color:var(--ink);font-weight:600;margin-right:6px}.kr-note.lock{border-color:var(--gold)}.kr-note.lock b{color:var(--gold)}.kr-note.warn{border-color:var(--care)}.kr-note.warn b{color:var(--care)}
.kr-depth{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px}
.kr-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}
.kr-step{font-size:12.5px;text-align:center;color:var(--mute);padding-top:9px;border-top:4px solid var(--line)}.kr-step.on{color:var(--ink);border-top-color:var(--gold)}
.kr-depth p{font-size:14.5px}.kr-depth .next{color:var(--gold);margin-top:6px}
.kr-kundli{display:flex;flex-direction:column;align-items:center;gap:6px}.kr-kundli svg{width:100%;max-width:340px;height:auto}
.kr-kundli .ln{stroke:var(--gold);stroke-width:1.4;fill:none}.kr-kundli .sn{fill:var(--mute);font-size:11px}.kr-kundli .pt{fill:var(--ink);font-size:13.5px;font-weight:600}.kr-kundli .l1{fill:var(--sindoor);font-size:10px}
.kr-cap{font-size:13px;color:var(--mute)}
.kr-bars{display:grid;gap:8px}.kr-bar{display:grid;grid-template-columns:78px 1fr;gap:4px 10px;align-items:center;font-size:14.5px}
.kr-track{height:10px;border-radius:5px;background:var(--raise);position:relative;overflow:hidden}.kr-fill{position:absolute;top:0;bottom:0;border-radius:5px;background:var(--gold)}.kr-fill.neg{background:var(--care)}
.kr-bar small{grid-column:2;color:var(--mute);font-size:13px}
.kr-dasha{display:flex;height:34px;border-radius:8px;overflow:hidden;border:1px solid var(--line);margin-bottom:10px}
.kr-dasha div{display:flex;align-items:center;justify-content:center;font-size:12px;color:var(--mute);background:var(--surface);border-right:1px solid var(--bg);min-width:0;overflow:hidden}
.kr-dasha div.now{background:var(--gold);color:#201a05;font-weight:700}
.kr-months{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.kr-mon{border-radius:8px;padding:8px 4px;text-align:center;font-size:13px;background:var(--surface);border:1px solid var(--line);border-bottom-width:4px}
.kr-mon b{display:block;font-weight:600}.kr-mon span{font-size:11px;color:var(--mute)}
.kr-mon.good{border-bottom-color:var(--good)}.kr-mon.care{border-bottom-color:var(--care)}.kr-mon.mixed{border-bottom-color:var(--mixed)}
.kr-cal{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;max-width:380px}
.kr-cal i{font-style:normal;text-align:center;font-size:11.5px;color:var(--mute)}
.kr-day{aspect-ratio:1;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:14px;position:relative;background:var(--surface);color:var(--mute);font-variant-numeric:tabular-nums}
.kr-day.good{background:#2f5a4f;color:#eafff3;font-weight:600}.kr-day.rest{background:transparent;border:1px dashed var(--care);color:var(--care)}
.kr-day sup{position:absolute;top:1px;right:4px;font-size:9px;color:var(--gold)}
.kr-tones{display:grid;gap:10px}.kr-tone{display:grid;grid-template-columns:1fr auto;gap:4px 10px;padding:12px 14px;background:var(--surface);border:1px solid var(--line);border-radius:10px}
.kr-tone h3{font-size:16px;font-weight:600}.kr-tone p{grid-column:1/-1;font-size:15px;color:#ddd6ee}.kr-tone p.tip{color:var(--gold);font-size:14.5px}
.kr-pill{font-size:12px;border-radius:999px;padding:2px 10px;align-self:start;white-space:nowrap;font-weight:600}
.kr-pill.good{background:#2f5a4f;color:#eafff3}.kr-pill.care{background:#5c3d22;color:#ffe2c4}.kr-pill.mixed{background:#3a3570;color:#e6e2ff}
.kr-list{margin:0;padding-left:20px;display:grid;gap:6px;max-width:65ch}
.kr-foot{padding:24px 20px 30px;display:grid;gap:10px}
.kr-cta{border:1px solid var(--gold);border-radius:12px;padding:16px;background:var(--surface)}
.kr-cta a{color:var(--gold);font-weight:600}.kr-cta strong{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:19px;display:block;margin-bottom:4px}
.kr-small{font-size:12.5px;color:var(--mute)}
@media(max-width:480px){.kr-head h1{font-size:28px}.kr-months{grid-template-columns:repeat(4,1fr)}.kr-sec{padding:22px 16px 4px}.kr-head,.kr-foot{padding-left:16px;padding-right:16px}}
@media print{.kr{--bg:#fff;--surface:#f6f3ea;--raise:#e9e4d6;--line:#cfc8b4;--ink:#1c1830;--mute:#5c5670;--gold:#8a6a17;--sindoor:#b8431f;--good:#1f7a55;--care:#a85a12;--mixed:#4b4690;max-width:none}
 .kr-head{background:none}.kr-card p,.kr-tone p{color:var(--ink)}.kr-sec{break-inside:avoid-page}.kr-day.good{background:#cfeadd;color:#123}.kr-pill.good{background:#cfeadd;color:#123}.kr-pill.care{background:#f6dcc2;color:#421}.kr-pill.mixed{background:#dedbf5;color:#223}.kr-dasha div.now{color:#fff}}
`;
const HPOS = [[150, 78], [75, 34], [34, 78], [75, 152], [34, 228], [75, 272], [150, 228], [225, 272], [266, 228], [225, 152], [266, 78], [225, 34]];
const NPOS = [[150, 132], [75, 64], [60, 78], [132, 154], [60, 228], [75, 244], [150, 176], [225, 244], [240, 228], [168, 154], [240, 78], [225, 64]];
function kundliSVG(houses) {
  let s = '<svg viewBox="0 0 300 300" role="img" aria-label="Kundli chart"><rect class="ln" x="2" y="2" width="296" height="296"/><path class="ln" d="M2 2L298 298M298 2L2 298M150 2L2 150L150 298L298 150Z"/>';
  houses.forEach((h, i) => {
    s += '<text class="sn" text-anchor="middle" x="' + NPOS[i][0] + '" y="' + NPOS[i][1] + '">' + h.sign + "</text>";
    const pl = h.planets, side = [2, 4, 8, 10].includes(i), per = side ? 2 : 3, rows = [];
    for (let k = 0; k < pl.length; k += per) rows.push(pl.slice(k, k + per));
    rows.forEach((r, k) => { s += '<text class="pt" text-anchor="middle"' + (side ? ' style="font-size:12px"' : "") + ' x="' + (side ? (HPOS[i][0] < 150 ? 38 : 262) : HPOS[i][0]) + '" y="' + (HPOS[i][1] + k * 14 - (rows.length - 1) * 7) + '">' + esc(r.join(" ")) + "</text>"; });
  });
  return s + '<text class="l1" text-anchor="middle" x="150" y="18">1st house</text></svg>';
}
function blockHTML(b) {
  switch (b.t) {
    case "p": return '<p class="kr-b kr-p">' + esc(b.x) + "</p>";
    case "kv": return '<div class="kr-b kr-kv">' + b.rows.map(r => '<div class="k">' + esc(r[0]) + "</div><div>" + esc(r[1]) + "</div>").join("") + "</div>";
    case "table": return '<div class="kr-b kr-tw"><table><thead><tr>' + b.head.map(h => "<th>" + esc(h) + "</th>").join("") + "</tr></thead><tbody>" + b.rows.map(r => "<tr>" + r.map(x => "<td>" + esc(x) + "</td>").join("") + "</tr>").join("") + "</tbody></table></div>";
    case "cards": return '<div class="kr-b kr-cards">' + b.items.map(c => '<div class="kr-card ' + (c.tone || "") + '"><h3>' + esc(c.h) + "</h3><p>" + esc(c.x) + "</p>" + (c.tag ? '<span class="kr-chip t-' + c.tag + '">' + TIER_LABEL[c.tag] + "</span>" : "") + "</div>").join("") + "</div>";
    case "note": return '<div class="kr-b kr-note ' + b.kind + '"><b>' + ({ lock: "Locked", warn: "Check", info: "Note" }[b.kind]) + "</b>" + esc(b.x) + "</div>";
    case "list": return '<ul class="kr-b kr-list">' + b.items.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>";
    case "depth": return '<div class="kr-b kr-depth"><div class="kr-steps">' + b.labels.map((l, i) => '<div class="kr-step' + (i < b.level ? " on" : "") + '">' + l + "</div>").join("") + "</div><p><b>Depth " + b.level + " of 4.</b> This report covers: " + esc(b.gives) + ".</p>" + (b.next ? '<p class="next">' + esc(b.next) + "</p>" : "") + "</div>";
    case "kundli": return '<figure class="kr-b kr-kundli" style="margin-left:0;margin-right:0">' + kundliSVG(b.houses) + '<figcaption class="kr-cap">' + esc(b.title) + ". Small numbers are signs (1 Aries to 12 Pisces).</figcaption></figure>";
    case "bars": return '<div class="kr-b kr-bars">' + b.items.map(it => { const span = b.max - b.min, z = (0 - b.min) / span * 100, v = (Math.max(b.min, Math.min(b.max, it.value)) - b.min) / span * 100, l = Math.min(z, v), w = Math.max(Math.abs(v - z), 1.5);
      return '<div class="kr-bar"><span>' + esc(it.label) + '</span><div class="kr-track"><div class="kr-fill' + (it.value < 0 ? " neg" : "") + '" style="left:' + l.toFixed(1) + "%;width:" + w.toFixed(1) + '%"></div></div><small>' + esc(it.note) + "</small></div>"; }).join("") + "</div>";
    case "dasha": { const t0 = b.items[0].start, t1 = b.items[b.items.length - 1].end;
      return '<div class="kr-b"><div class="kr-dasha">' + b.items.map(d => '<div class="' + (d.now ? "now" : "") + '" style="flex:' + ((d.end - d.start) / (t1 - t0) * 100).toFixed(2) + ' 0 0">' + ((d.end - d.start) / (t1 - t0) > 0.045 ? ABBR[d.lord] : "") + "</div>").join("") + '</div><div class="kr-tw"><table><thead><tr><th>Mahadasha</th><th>Period</th><th>Age</th></tr></thead><tbody>' + b.items.map(d => "<tr><td>" + (d.now ? "▶ " : "") + esc(d.lord) + "</td><td>" + esc(d.label) + "</td><td>" + esc(d.age) + "</td></tr>").join("") + "</tbody></table></div></div>"; }
    case "months": return '<div class="kr-b kr-months">' + b.items.map(m => '<div class="kr-mon ' + m.tone + '"><b>' + m.label + "</b><span>" + TONE_WORD[m.tone] + "</span></div>").join("") + "</div>";
    case "cal": return '<div class="kr-b"><p class="kr-cap" style="margin-bottom:8px">' + esc(b.title) + '</p><div class="kr-cal">' + ["S", "M", "T", "W", "T", "F", "S"].map(d => "<i>" + d + "</i>").join("") + "<span></span>".repeat(b.startDow) + b.days.map(d => '<div class="kr-day ' + d.kind + '">' + d.d + (d.mark ? "<sup>" + d.mark + "</sup>" : "") + "</div>").join("") + "</div></div>";
    case "tones": return '<div class="kr-b kr-tones">' + b.items.map(t => '<div class="kr-tone"><h3>' + esc(t.label) + '</h3><span class="kr-pill ' + t.tone + '">' + TONE_WORD[t.tone] + "</span><p>" + esc(t.line) + "</p>" + (t.tip ? '<p class="tip">' + esc(t.tip) + "</p>" : "") + "</div>").join("") + "</div>";
  }
  return "";
}
function renderHTML(R) {
  if (R.error) return '<article class="kr"><div class="kr-sec"><div class="kr-note warn"><b>Check</b>' + esc(R.error) + "</div></div></article>";
  const m = R.meta; let h = '<article class="kr"><div class="kr-head"><div class="kr-brand">' + esc(m.cta.name) + " · Kundli report</div><h1>" + esc(m.name || "Your report") + "<small>" + esc(m.scopeLabel) + (m.born ? " · born " + esc(m.born) : "") + '</small></h1><div class="kr-meta"><span class="kr-chip">Depth ' + m.depth + " of 4: " + esc(m.depthLabel) + '</span><span class="kr-chip">Made on ' + esc(m.generated) + "</span></div></div>";
  for (const s of R.sections) {
    h += '<section class="kr-sec" id="kr-' + s.id + '"><header>' + (s.scope !== "all" ? '<div class="kr-scope">' + esc(SCOPES[s.scope]) + "</div>" : "") + "<h2>" + esc(s.title) + "<span>" + esc(s.hi) + '</span></h2><div class="kr-meta"><span class="kr-chip t-' + s.tier + '">' + TIER_LABEL[s.tier] + "</span>" + (s.basis ? '<span class="kr-chip">Uses: ' + esc(s.basis) + "</span>" : "") + "</div></header>" + s.blocks.map(blockHTML).join("") + "</section>";
  }
  h += '<div class="kr-foot"><div class="kr-cta"><strong>Talk it through with Sakshi</strong>' + esc(m.cta.line) + ' WhatsApp <a href="' + m.cta.url + '" target="_blank" rel="noopener">' + m.cta.phone + '</a>.</div><p class="kr-small">Traditional guidance for reflection, not a prediction. Report engine v' + R.version + ".</p></div></article>";
  return h;
}
function blockText(b) {
  switch (b.t) {
    case "p": return b.x;
    case "kv": return b.rows.map(r => "- " + r[0] + ": " + r[1]).join("\n");
    case "table": return b.head.join(" | ") + "\n" + b.rows.map(r => r.join(" | ")).join("\n");
    case "cards": return b.items.map(c => "- " + c.h + (c.tag ? " [" + TIER_LABEL[c.tag] + "]" : "") + "\n  " + c.x).join("\n");
    case "note": return "(" + ({ lock: "Locked", warn: "Check", info: "Note" }[b.kind]) + ") " + b.x;
    case "list": return b.items.map(x => "- " + x).join("\n");
    case "depth": return "Depth " + b.level + " of 4. Covers: " + b.gives + "." + (b.next ? "\n" + b.next : "");
    case "kundli": return b.title + ":\n" + b.houses.map((h, i) => "  House " + (i + 1) + " (" + SIGNS[h.sign - 1] + "): " + (h.planets.join(" ") || "-")).join("\n");
    case "bars": return b.items.map(i => "- " + i.label + ": " + (Math.round(i.value * 10) / 10) + " (" + i.note + ")").join("\n");
    case "dasha": return b.items.map(d => (d.now ? "> " : "- ") + d.lord + ": " + d.label + " (age " + d.age + ")").join("\n");
    case "months": return b.items.map(m => m.label + ": " + TONE_WORD[m.tone]).join(", ");
    case "cal": return b.title + "\n  Bright days: " + b.days.filter(d => d.kind === "good").map(d => d.d).join(", ") + "\n  Rest days: " + (b.days.filter(d => d.kind === "rest").map(d => d.d).join(", ") || "none");
    case "tones": return b.items.map(t => "- " + t.label + " [" + TONE_WORD[t.tone] + "]: " + t.line + (t.tip ? " " + t.tip : "")).join("\n");
  }
  return "";
}
function renderText(R) {
  if (R.error) return R.error;
  const m = R.meta; let o = "# Kundli report: " + (m.name || "") + "\n" + m.scopeLabel + (m.born ? " · born " + m.born : "") + " · depth " + m.depth + " of 4 (" + m.depthLabel + ") · made on " + m.generated + "\n";
  for (const s of R.sections) o += "\n## " + s.title + " (" + s.hi + ")\n[" + TIER_LABEL[s.tier] + (s.basis ? "; uses: " + s.basis : "") + "]\n" + s.blocks.map(blockText).join("\n\n") + "\n";
  return o + "\n" + m.cta.line + " WhatsApp " + m.cta.phone + " (" + m.cta.url + ")\nTraditional guidance for reflection, not a prediction.\n";
}
const FONT_LINK = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;600;700&family=Rozha+One&display=swap" rel="stylesheet">';
function renderDocument(R) {
  return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kundli report' + (R.meta && R.meta.name ? " - " + esc(R.meta.name) : "") + "</title>" + FONT_LINK + "<style>html,body{margin:0;background:#14112b}@media print{html,body{background:#fff}}" + REPORT_CSS + "</style></head><body>" + renderHTML(R) + "</body></html>";
}
