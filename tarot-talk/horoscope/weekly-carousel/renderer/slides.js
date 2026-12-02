// TT Ivory Gold — weekly horoscope carousel slides.
// Look: Lemo-Opuscar "gilded-illumination" (lib.js from that style: gold leaf in squares, ink outlines,
// white-lead pearls, ultramarine + vermilion pigments), adapted to a light vellum-ivory page.
// Layout grid is 1080 x 1350 units, drawn at 2x (2160 x 2700 px).
'use strict';
const U = 2;                       // px per layout unit
const PAGE = '#FBF6EC', TXT = '#2B2118', MAROON = '#7A1F2B', GOLD_D = '#A8801A';
const ZOD = ['♈', '♉', '♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓'];
const REPORT = []; window.REPORT = REPORT;
let D = null, LANG = 'en';

const T = {
  en: { page: 'Tarot Talk By Sakshi', pageCaps: 'TAROT TALK BY SAKSHI', title: ['WEEKLY', 'HOROSCOPE'], swipe: 'All 12 signs inside — swipe',
    sky: "THIS WEEK'S SKY", find: 'FIND YOUR SIGN', want: 'Want your personal reading?', link: 'LINK IN BIO', save: 'Save this and share it with your family',
    weekly: 'WEEKLY HOROSCOPE', remedy: 'WEEKLY REMEDY', book: 'Monthly personal reading at just ₹99', callLine: 'Book your monthly reading at just ₹99', foot: 'Monthly reading ₹99: ', vedicNote: 'Not sure of your sign? Find it by your birth date.', labels: { work: 'WORK', love: 'LOVE', money: 'MONEY', family: 'FAMILY', health: 'HEALTH', travel: 'TRAVEL', personal: 'PERSONAL' } },
  hi: { page: 'टैरो टॉक बाय साक्षी', pageCaps: 'टैरो टॉक बाय साक्षी', title: ['साप्ताहिक राशिफल'], swipe: 'सभी 12 राशियाँ अंदर — आगे देखें',
    sky: 'इस हफ्ते के ग्रह', find: 'अपनी राशि खोजें', want: 'अपनी निजी रीडिंग चाहिए?', link: 'लिंक बायो में', save: 'इसे सेव करें और परिवार के साथ शेयर करें',
    weekly: 'साप्ताहिक राशिफल', remedy: 'इस हफ्ते का उपाय', book: 'मासिक निजी रीडिंग सिर्फ़ ₹99 में', callLine: 'सिर्फ़ ₹99 में मासिक रीडिंग बुक करें', foot: 'मासिक रीडिंग ₹99: ', vedicNote: 'राशि नहीं पता? जन्म तिथि से खोजें।', labels: { work: 'काम', love: 'प्रेम', money: 'धन', family: 'परिवार', health: 'सेहत', travel: 'यात्रा', personal: 'स्वयं' } }
};
// Vedic (sidereal) Sun-sign birth dates, for readers who do not know their Moon rashi
const BORN = {   // Western (tropical) Sun-sign birth dates — the owner's choice: most readers know these
  en: ['21 Mar – 19 Apr', '20 Apr – 20 May', '21 May – 20 Jun', '21 Jun – 22 Jul', '23 Jul – 22 Aug', '23 Aug – 22 Sep', '23 Sep – 22 Oct', '23 Oct – 21 Nov', '22 Nov – 21 Dec', '22 Dec – 19 Jan', '20 Jan – 18 Feb', '19 Feb – 20 Mar'],
  hi: ['21 मार्च – 19 अप्रैल', '20 अप्रैल – 20 मई', '21 मई – 20 जून', '21 जून – 22 जुलाई', '23 जुलाई – 22 अगस्त', '23 अगस्त – 22 सितंबर', '23 सितंबर – 22 अक्टूबर', '23 अक्टूबर – 21 नवंबर', '22 नवंबर – 21 दिसंबर', '22 दिसंबर – 19 जनवरी', '20 जनवरी – 18 फ़रवरी', '19 फ़रवरी – 20 मार्च'] };
const BORN_PRE = { en: 'Born ', hi: 'जन्म ' };
const PHONE = '70429 07118';
const OFFER = { en: ['Personal reading with Sakshi', 'Book now: ' + PHONE], hi: ['साक्षी से निजी रीडिंग', 'बुक करें: ' + PHONE] };
const AREAS = ['work', 'love', 'money', 'family', 'health', 'travel', 'personal'];

// ---------------------------------------------------------------- fonts per language
const F = {
  title: s => LANG === 'en' ? `700 ${s}px Cinzel` : `${s}px Tiro`,
  sub:   s => LANG === 'en' ? `600 ${s}px Cinzel` : `${s}px Tiro`,
  body:  s => LANG === 'en' ? `400 ${s}px PoppinsT` : `500 ${s}px MuktaT`,
  med:   s => LANG === 'en' ? `500 ${s}px PoppinsT` : `600 ${s}px MuktaT`,
  label: s => LANG === 'en' ? `700 ${s}px PoppinsT` : `700 ${s}px MuktaT`,
};
const hiScale = k => LANG === 'hi' ? k : 1;   // Devanagari reads small at the same px; nudge up

// ---------------------------------------------------------------- textures
let PAPER = null;
function makePaper() {
  const c = cnv(W, H), g = c.getContext('2d'), im = g.createImageData(W, H), d = im.data, R = mulberry(3);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const n = fbm(x / 260, y / 260, 4), m = vn(x / 9, y / 9), r = R();
    let v = (n - .5) * 9 + (m - .5) * 5 + (r < .012 ? -14 : r > .994 ? 8 : 0);
    const i = (y * W + x) * 4; d[i] = clamp(251 + v, 0, 255); d[i + 1] = clamp(246 + v * .97, 0, 255); d[i + 2] = clamp(236 + v * .9, 0, 255); d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  // very soft warm edge, never dark
  const vg = g.createRadialGradient(W / 2, H / 2, H * .3, W / 2, H / 2, H * .78);
  vg.addColorStop(0, 'rgba(214,178,110,0)'); vg.addColorStop(1, 'rgba(214,178,110,.16)');
  g.fillStyle = vg; g.fillRect(0, 0, W, H);
  return c;
}

// ---------------------------------------------------------------- text helpers (layout units)
function setFont(g, f, ls = 0) { g.font = f; g.letterSpacing = ls ? ls + 'px' : '0px'; }
function tw(g, s) { return g.measureText(s).width; }
function wrap(g, text, maxW) {
  const words = text.split(' '), lines = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (tw(g, t) <= maxW || !cur) cur = t; else { lines.push(cur); cur = w; } }
  if (cur) lines.push(cur); return lines;
}
// balanced wrap: same number of lines, but no lonely last word
function wrapBal(g, text, maxW) {
  // prefer a break right after a comma or semicolon when both halves fit
  const m = text.match(/^(.+?[,;،])\s(.+)$/);
  if (m && tw(g, text) > maxW && tw(g, m[1]) <= maxW && tw(g, m[2]) <= maxW) return [m[1], m[2]];
  const n = wrap(g, text, maxW).length; if (n < 2) return wrap(g, text, maxW);
  let lo = maxW * .4, hi = maxW;
  for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (wrap(g, text, m).length > n) lo = m; else hi = m; }
  return wrap(g, text, hi);
}
function fitSize(g, text, fontFn, start, min, maxW, ls = 0) {
  for (let s = start; s >= min; s -= 1) { setFont(g, fontFn(s), ls); if (tw(g, text) <= maxW) return s; }
  REPORT.push({ slide: CUR, issue: 'too wide at min size', text }); return min;
}
function txt(g, s, x, y, align = 'left', col = TXT) { g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillStyle = col; g.fillText(s, x, y); }
let CUR = '';

// ---------------------------------------------------------------- painted parts
function background(g) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(PAPER, 0, 0); g.setTransform(U, 0, 0, U, 0, 0);
}
function quatrefoil(g, cx, cy, r) {
  const p = P2(q => { for (const [dx, dy] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) { q.moveTo(cx + dx * r * .62 + r * .62, cy + dy * r * .62); q.arc(cx + dx * r * .62, cy + dy * r * .62, r * .62, 0, TAU); } });
  gold(g, p, [cx - r * 1.4, cy - r * 1.4, r * 2.8, r * 2.8], { lw: 2, rimW: 3 });
  const c = P2(q => q.arc(cx, cy, r * .42, 0, TAU)); shape(g, c, ULTRA, INK, 1.6);
  g.fillStyle = 'rgba(255,252,240,.95)'; g.beginPath(); g.arc(cx, cy, r * .14, 0, TAU); g.fill();
}
function border(g) {
  const o = 40, i = 53, w = 1080, h = 1350;
  const band = P2(q => { q.rect(o, o, w - 2 * o, h - 2 * o); q.rect(i, i, w - 2 * i, h - 2 * i); });
  gold(g, band, [o, o, w - 2 * o, h - 2 * o], { rule: 'evenodd', lw: 2, rimW: 3 });
  const vl = P2(q => q.rect(64, 64, w - 128, h - 128));
  g.strokeStyle = VERM; g.lineWidth = 2.6; g.stroke(vl);
  for (const [x, y] of [[o + 6, o + 6], [w - o - 6, o + 6], [o + 6, h - o - 6], [w - o - 6, h - o - 6]]) quatrefoil(g, x, y, 22);
}
function glow(g, cx, cy, r) {
  const gr = g.createRadialGradient(cx, cy, r * .2, cx, cy, r);
  gr.addColorStop(0, 'rgba(214,170,70,.20)'); gr.addColorStop(1, 'rgba(214,170,70,0)');
  g.fillStyle = gr; g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
}
// the zodiac medallion (cover style "H"): gold-leaf ring, vermilion fillet, ultramarine disc
function medallion(g, cx, cy, R, o = {}) {
  glow(g, cx, cy, R * 1.55);
  const ring = P2(q => { q.arc(cx, cy, R, 0, TAU); q.moveTo(cx + R * .74, cy); q.arc(cx, cy, R * .74, 0, TAU); });
  gold(g, ring, [cx - R, cy - R, 2 * R, 2 * R], { rule: 'evenodd', lw: 2.6, rimW: Math.max(3, R * .03) });
  pearls(g, cx, cy, R * .955, Math.round(R * .26), Math.max(1.4, R * .011));
  const fil = P2(q => { q.arc(cx, cy, R * .74, 0, TAU); q.moveTo(cx + R * .69, cy); q.arc(cx, cy, R * .69, 0, TAU); });
  g.fillStyle = VERM; g.fill(fil, 'evenodd'); ink(g, P2(q => q.arc(cx, cy, R * .69, 0, TAU)), 2);
  const disc = P2(q => q.arc(cx, cy, R * .69, 0, TAU));
  g.fillStyle = ULTRA; g.fill(disc);
  g.save(); g.clip(disc); g.globalAlpha = .16; g.globalCompositeOperation = 'multiply';
  const gp = g.createPattern(GRAINC, 'repeat'); gp.setTransform(new DOMMatrix().scale(.5)); g.fillStyle = gp; g.fill(disc); g.restore();
  rimShade(g, disc, ULTRA_D, R * .05); ink(g, disc, 2);
  pearls(g, cx, cy, R * .62, Math.round(R * .22), Math.max(1.2, R * .009));
  if (o.ring) {   // twelve signs on the gold ring, ink on leaf
    setFont(g, `600 ${Math.round(R * .15)}px ZodiacT`);
    for (let k = 0; k < 12; k++) { const a = -Math.PI / 2 + k * TAU / 12, x = cx + Math.cos(a) * R * .87, y = cy + Math.sin(a) * R * .87;
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = INK; g.fillText(ZOD[k] + '︎', x, y + R * .01); }
  }
  if (o.glyph != null) {
    setFont(g, `600 ${Math.round(R * .78)}px ZodiacT`); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = R * .05; g.strokeStyle = ULTRA_D; g.lineJoin = 'round'; g.strokeText(ZOD[o.glyph] + '︎', cx, cy + R * .03);
    g.fillStyle = 'rgba(255,252,238,.97)'; g.fillText(ZOD[o.glyph] + '︎', cx, cy + R * .03);
  } else {
    const st = P2(q => star8(q, cx, cy, R * .44, .45, 0, 8));
    gold(g, st, [cx - R * .44, cy - R * .44, R * .88, R * .88], { lw: 2.2, rimW: 3 });
    const c = P2(q => q.arc(cx, cy, R * .12, 0, TAU)); shape(g, c, VERM, INK, 2);
    pearls(g, cx, cy, R * .085, 6, Math.max(1, R * .008));
  }
}
function divider(g, cy, w) {
  const x0 = 540 - w / 2, x1 = 540 + w / 2;
  leafCord(g, P2(q => { q.moveTo(x0, cy); q.lineTo(540 - 26, cy); q.moveTo(540 + 26, cy); q.lineTo(x1, cy); }), 3, { ink: 1.4 });
  const dm = P2(q => { q.moveTo(540, cy - 14); q.lineTo(554, cy); q.lineTo(540, cy + 14); q.lineTo(526, cy); q.closePath(); });
  gold(g, dm, [524, cy - 16, 32, 32], { lw: 1.8, rimW: 2 });
  for (const x of [x0 - 10, x1 + 10]) { g.fillStyle = VERM; g.beginPath(); g.arc(x, cy, 4.5, 0, TAU); g.fill(); ink(g, P2(q => q.arc(x, cy, 4.5, 0, TAU)), 1.2); }
}
function swipeArrow(g, cx, cy) {
  for (const dx of [-14, 8]) {
    const p = P2(q => { q.moveTo(cx + dx, cy - 12); q.lineTo(cx + dx + 12, cy); q.lineTo(cx + dx, cy + 12); });
    leafCord(g, p, 4.2, { ink: 1.6 });
  }
}
function footer(g, n, arrow, phone) {
  if (phone) { setFont(g, F.label(LANG === 'en' ? 28 : 31)); txt(g, T[LANG].foot + PHONE, 92, 1274, 'left', VERM_D); }
  else { setFont(g, LANG === 'en' ? `500 24px PoppinsT` : `600 27px MuktaT`); txt(g, T[LANG].page, 92, 1268, 'left', 'rgba(43,33,24,.82)'); }
  setFont(g, `500 24px PoppinsT`); txt(g, `${n}/15`, 988, 1268, 'right', 'rgba(43,33,24,.82)');
  if (arrow) swipeArrow(g, 540, 1259);
}
// life-area icons: ink drawing on a small gold-leaf roundel
function icon(g, kind, cx, cy, r = 29) {
  const disc = P2(q => q.arc(cx, cy, r, 0, TAU));
  gold(g, disc, [cx - r, cy - r, 2 * r, 2 * r], { lw: 2, rimW: 3 });
  const s = r / 30; g.save(); g.translate(cx, cy); g.scale(s, s);
  const L = (p, w = 2.6) => ink(g, p, w);
  if (kind === 'work') { const b = P2(q => q.roundRect(-14, -6, 28, 19, 3)); shape(g, b, WOOD, INK, 2.2); L(P2(q => { q.moveTo(-6, -6); q.lineTo(-6, -11); q.lineTo(6, -11); q.lineTo(6, -6); }), 2.4); L(P2(q => { q.moveTo(-14, 2); q.lineTo(14, 2); }), 1.8); }
  if (kind === 'love') { const h = P2(q => { q.moveTo(0, 13); q.bezierCurveTo(-20, -1, -12, -17, 0, -7); q.bezierCurveTo(12, -17, 20, -1, 0, 13); q.closePath(); }); shape(g, h, VERM, INK, 2.2); hiLine(g, [[-9, -6], [-6, -9]], 1.6); }
  if (kind === 'money') { const c = P2(q => q.arc(0, 0, 13, 0, TAU)); shape(g, c, OCHRE_L, INK, 2.2); L(P2(q => q.arc(0, 0, 9, 0, TAU)), 1.4); const sq = P2(q => q.rect(-3.5, -3.5, 7, 7)); shape(g, sq, ULTRA, INK, 1.4); }
  if (kind === 'family') { const roof = P2(q => { q.moveTo(-15, -1); q.lineTo(0, -14); q.lineTo(15, -1); q.closePath(); }); shape(g, roof, VERM, INK, 2.2); const body = P2(q => q.rect(-11, -1, 22, 14)); shape(g, body, WHITE, INK, 2.2); const dr = P2(q => q.rect(-3.5, 4, 7, 9)); shape(g, dr, ULTRA, INK, 1.4); }
  if (kind === 'health') { const lf = P2(q => { q.moveTo(-12, 12); q.bezierCurveTo(-14, -6, 4, -14, 14, -13); q.bezierCurveTo(13, 0, 4, 14, -12, 12); q.closePath(); }); shape(g, lf, VERDI, INK, 2.2); L(P2(q => { q.moveTo(-12, 12); q.quadraticCurveTo(0, 0, 10, -9); }), 1.5); }
  if (kind === 'travel') { const pl = P2(q => { q.moveTo(-15, 2); q.lineTo(-3, 0); q.lineTo(-9, -11); q.lineTo(-5, -11); q.lineTo(5, -1); q.lineTo(13, -2); q.quadraticCurveTo(17, 0, 13, 2); q.lineTo(5, 1); q.lineTo(-5, 12); q.lineTo(-9, 12); q.lineTo(-3, 2); q.closePath(); });
    shape(g, pl, WHITE, INK, 2); }
  if (kind === 'personal') { const st = P2(q => star8(q, 0, 0, 15, .32, 0, 4)); shape(g, st, LILAC_L, INK, 2); const c = P2(q => q.arc(0, 0, 3, 0, TAU)); shape(g, c, VERM, null); }
  g.restore();
}
function dots(g, y, x0, x1) { g.fillStyle = 'rgba(168,128,26,.45)'; for (let x = x0; x <= x1; x += 13) { g.beginPath(); g.arc(x, y, 1.6, 0, TAU); g.fill(); } }

// ---------------------------------------------------------------- slides
function offerPlaque(g, cy, w, h) {
  const px = 540 - w / 2, py = cy - h / 2;
  const fr = P2(q => { q.roundRect(px, py, w, h, 16); q.roundRect(px + 12, py + 12, w - 24, h - 24, 9); });
  gold(g, fr, [px, py, w, h], { rule: 'evenodd', lw: 2.2, rimW: 3 });
  const inner = P2(q => q.roundRect(px + 12, py + 12, w - 24, h - 24, 9)); g.fillStyle = VELL; g.fill(inner); rimShade(g, inner, 'rgba(168,128,26,.35)', 7); ink(g, inner, 1.6);
  const l1 = T[LANG].callLine; const s1 = fitSize(g, l1, F.med, LANG === 'en' ? 34 : 38, 30, w - 70); setFont(g, F.med(s1)); txt(g, l1, 540, cy - 22, 'center');
  setFont(g, `700 64px PoppinsT`, 2); txt(g, PHONE, 540, cy + 50, 'center', VERM_D);
}
function slideCover(g) {
  const t = T[LANG];
  if (LANG === 'en') { const s = fitSize(g, t.pageCaps, F.title, 30, 26, 800, 5); setFont(g, F.title(s), 5); txt(g, t.pageCaps, 540, 140, 'center', MAROON); }
  else { setFont(g, F.title(40)); txt(g, t.pageCaps, 540, 146, 'center', MAROON); }
  medallion(g, 540, 400, 195, { ring: true });
  if (LANG === 'en') {
    for (const [i, w] of t.title.entries()) { const s = fitSize(g, w, F.title, 104, 88, 860, 4); setFont(g, F.title(s), 4); txt(g, w, 540, 728 + i * 98, 'center'); }
  } else { const s = fitSize(g, t.title[0], F.title, 120, 96, 880); setFont(g, F.title(s)); txt(g, t.title[0], 540, 770, 'center'); }
  const cl = D.week['cover_' + LANG] || ''; if (cl) { const cs = fitSize(g, cl, F.med, LANG === 'en' ? 36 : 40, 30, 860); setFont(g, F.med(cs)); txt(g, cl, 540, LANG === 'en' ? 893 : 862, 'center'); }
  const wk = D.week[LANG]; const s = fitSize(g, wk, F.med, LANG === 'en' ? 42 : 48, 34, 700, LANG === 'en' ? 2 : 0); setFont(g, F.med(s), LANG === 'en' ? 2 : 0);
  const wy = LANG === 'en' ? 955 : 935; txt(g, wk, 540, wy, 'center', MAROON);
  const ww = tw(g, wk); for (const x of [540 - ww / 2 - 36, 540 + ww / 2 + 36]) { const c = wy - 14; const dm = P2(q => { q.moveTo(x, c - 12); q.lineTo(x + 12, c); q.lineTo(x, c + 12); q.lineTo(x - 12, c); q.closePath(); }); gold(g, dm, [x - 13, c - 13, 26, 26], { lw: 1.6, rimW: 2 }); }
  offerPlaque(g, LANG === 'en' ? 1085 : 1070, 860, 190);
  const sw = fitSize(g, t.swipe, F.body, Math.round(32 * hiScale(1.08)), 30, 860); setFont(g, F.body(sw)); txt(g, t.swipe, 540, 1222, 'center');
  footer(g, 1, true);
}
function slideSky(g) {
  const t = T[LANG];
  { const s = fitSize(g, t.sky, F.title, LANG === 'en' ? 62 : 70, 50, 880, LANG === 'en' ? 3 : 0); setFont(g, F.title(s), LANG === 'en' ? 3 : 0); txt(g, t.sky, 540, 172, 'center'); }
  setFont(g, F.med(LANG === 'en' ? 30 : 34), LANG === 'en' ? 2 : 0); txt(g, D.week[LANG], 540, 226, 'center', MAROON);
  let y = 300; const bs = Math.round(35 * hiScale(1.06)), lh = Math.round(bs * 1.3);
  for (const line of D.sky_lines[LANG]) {
    setFont(g, F.body(bs)); const ls = wrapBal(g, line, 800);
    const st = P2(q => star8(q, 128, y - bs * .34, 12, .4, 0, 8)); gold(g, st, [114, y - bs * .34 - 14, 28, 28], { lw: 1.4, rimW: 2 });
    for (const l of ls) { txt(g, l, 160, y); y += lh; } y += 10;
  }
  if (y > 640) REPORT.push({ slide: CUR, issue: 'sky lines too long', y });
  divider(g, y + 4, 600);
  setFont(g, F.label(LANG === 'en' ? 30 : 34), LANG === 'en' ? 4 : 0); txt(g, t.find, 540, y + 60, 'center', MAROON);
  setFont(g, F.body(LANG === 'en' ? 26 : 28)); txt(g, t.vedicNote, 540, y + 96, 'center', 'rgba(43,33,24,.85)');
  const gy = y + 114, step = Math.min(102, (1218 - gy) / 6);
  for (let k = 0; k < 12; k++) {
    const col = k % 2, row = Math.floor(k / 2), x0 = col ? 552 : 112, w = 416, h = step - 10, yy = gy + row * step;
    const pl = P2(q => q.roundRect(x0, yy, w, h, 12)); g.fillStyle = 'rgba(239,226,196,.55)'; g.fill(pl); rimShade(g, pl, 'rgba(168,128,26,.25)', 5); ink(g, pl, 1.6, 'rgba(42,26,16,.7)');
    const r = h * .36; medallionMini(g, x0 + 18 + r, yy + h / 2, r, k);
    const nm = D.rashis[k][LANG].name; const ns = fitSize(g, nm, F.sub, LANG === 'en' ? 30 : 34, 24, w - 2 * r - 120, LANG === 'en' ? 1 : 0);
    setFont(g, F.sub(ns), LANG === 'en' ? 1 : 0); txt(g, nm, x0 + 34 + 2 * r, yy + h * (LANG === 'en' ? .46 : .42));
    { const bf = s => LANG === 'en' ? `500 ${s}px PoppinsT` : `600 ${s}px MuktaT`; const bs2 = fitSize(g, BORN[LANG][k], bf, LANG === 'en' ? 28 : 29, 22, w - 2 * r - 130); setFont(g, bf(bs2)); } txt(g, BORN[LANG][k], x0 + 34 + 2 * r, yy + h * (LANG === 'en' ? .84 : .84), 'left', '#3a2e25');
    setFont(g, F.label(30)); txt(g, '→ ' + (k + 3), x0 + w - 20, yy + h / 2 + 11, 'right', MAROON);
  }
  footer(g, 2, true);
}
function medallionMini(g, cx, cy, r, k) {
  const ring = P2(q => { q.arc(cx, cy, r, 0, TAU); q.moveTo(cx + r * .72, cy); q.arc(cx, cy, r * .72, 0, TAU); });
  gold(g, ring, [cx - r, cy - r, 2 * r, 2 * r], { rule: 'evenodd', lw: 1.8, rimW: 2 });
  const disc = P2(q => q.arc(cx, cy, r * .72, 0, TAU)); shape(g, disc, ULTRA, INK, 1.6);
  setFont(g, `600 ${Math.round(r * .95)}px ZodiacT`); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(255,252,238,.97)'; g.fillText(ZOD[k] + '︎', cx, cy + r * .04);
}
function diya(g, cx, cy) {
  const bowl = P2(q => { q.moveTo(cx - 24, cy); q.quadraticCurveTo(cx, cy + 22, cx + 24, cy); q.quadraticCurveTo(cx + 10, cy - 4, cx, cy - 4); q.quadraticCurveTo(cx - 12, cy - 4, cx - 24, cy); q.closePath(); });
  shape(g, bowl, OCHRE, INK, 2);
  const fl = P2(q => { q.moveTo(cx, cy - 34); q.quadraticCurveTo(cx + 11, cy - 16, cx, cy - 5); q.quadraticCurveTo(cx - 11, cy - 16, cx, cy - 34); q.closePath(); });
  shape(g, fl, VERM_L, INK, 1.8); hiLine(g, [[cx - 2, cy - 22], [cx - 1, cy - 12]], 1.6);
}
function slideRashi(g, k) {
  const R = D.rashis[k][LANG], t = T[LANG];
  // week strip, always readable
  const wk = t.weekly + '  ·  ' + D.week[LANG];
  const ws = fitSize(g, wk, F.label, LANG === 'en' ? 30 : 34, 26, 880, LANG === 'en' ? 1.5 : 0); setFont(g, F.label(ws), LANG === 'en' ? 1.5 : 0); txt(g, wk, 540, 120, 'center', MAROON);
  // name block: medallion, name, birth-date tag right under the name
  medallion(g, 176, 238, 82, { glyph: k });
  const ns = fitSize(g, R.name, F.title, LANG === 'en' ? 90 : 100, 80, 690, LANG === 'en' ? 2 : 0); setFont(g, F.title(ns), LANG === 'en' ? 2 : 0);
  txt(g, R.name, 290, LANG === 'en' ? 228 : 222);
  const bt = BORN_PRE[LANG] + BORN[LANG][k]; setFont(g, F.label(LANG === 'en' ? 31 : 35));
  const bw = tw(g, bt) + 44, by = 252, bh = 54;
  const tag = P2(q => q.roundRect(290, by, bw, bh, 27)); g.fillStyle = 'rgba(239,226,196,.95)'; g.fill(tag);
  leafCord(g, tag, 3.2, { ink: 1.4 });
  setFont(g, F.label(LANG === 'en' ? 31 : 35)); txt(g, bt, 290 + 22, by + bh / 2 + (LANG === 'en' ? 11 : 12), 'left', TXT);
  divider(g, 346, 840);
  // headline: one line
  const hs = fitSize(g, R.headline, F.med, LANG === 'en' ? 56 : 62, 56, 880); setFont(g, F.med(hs)); txt(g, R.headline, 540, 414, 'center');
  // remedy box at the bottom
  const rs = Math.round(34 * hiScale(1.06)), rL = Math.round(42 * hiScale(1.06)); setFont(g, F.body(rs));
  const rl = wrapBal(g, R.remedy, 720); if (rl.length > 2) REPORT.push({ slide: CUR, issue: 'remedy over 2 lines' });
  const boxH = 56 + rl.length * rL + 16, boxTop = 1232 - boxH, bx = 96, bwid = 888;
  const fr = P2(q => { q.roundRect(bx, boxTop, bwid, boxH, 16); q.roundRect(bx + 10, boxTop + 10, bwid - 20, boxH - 20, 9); });
  gold(g, fr, [bx, boxTop, bwid, boxH], { rule: 'evenodd', lw: 2, rimW: 3 });
  const inner = P2(q => q.roundRect(bx + 10, boxTop + 10, bwid - 20, boxH - 20, 9)); g.fillStyle = VELL; g.fill(inner); rimShade(g, inner, 'rgba(168,128,26,.3)', 6); ink(g, inner, 1.4);
  diya(g, bx + 66, boxTop + boxH / 2 + 10);
  setFont(g, F.label(LANG === 'en' ? 28 : 31), LANG === 'en' ? 2 : 0); txt(g, t.remedy, bx + 124, boxTop + 44, 'left', MAROON);
  setFont(g, F.body(rs)); rl.forEach((l, j) => txt(g, l, bx + 124, boxTop + 44 + 4 + rL * (j + 1) - 4));
  // the seven areas: equal pitch rows
  const top = 446, bottom = boxTop - 12, x0 = LANG === 'en' ? 344 : 300, mw = 950 - x0, pitch = (bottom - top) / 7;
  const LH = LANG === 'en' ? 1.15 : 1.22, FMIN = LANG === 'en' ? 34 : 36;
  let fs = LANG === 'en' ? 37 : 40, rows;
  for (; fs >= FMIN; fs--) { setFont(g, F.body(fs)); rows = AREAS.map(a => wrapBal(g, R[a], mw)); const ml = Math.max(...rows.map(r => r.length));
    if ((LANG === 'hi' ? ml === 1 : ml <= 2) && ml * fs * LH + 12 <= pitch) break; }
  if (fs < FMIN) { fs = FMIN; setFont(g, F.body(fs)); rows = AREAS.map(a => wrapBal(g, R[a], mw));
    AREAS.forEach((a, i) => { if (rows[i].length > (LANG === 'hi' ? 1 : 2)) REPORT.push({ slide: CUR, issue: 'row too long: shorten copy', area: a, text: R[a] }); }); }
  const L = fs * LH;
  AREAS.forEach((a, i) => {
    const cy = top + pitch * (i + .5), rl2 = rows[i];
    icon(g, a, 128, cy, 27);
    setFont(g, F.label(LANG === 'en' ? 28 : 32), LANG === 'en' ? 1 : 0); txt(g, t.labels[a], 166, cy + (LANG === 'en' ? 10 : 11), 'left', MAROON);
    setFont(g, F.body(fs)); const ty = cy - (rl2.length * L) / 2 + L * .74;
    rl2.forEach((l, j) => txt(g, l, x0, ty + j * L));
    if (i < 6) dots(g, top + pitch * (i + 1), 112, 952);
  });
  footer(g, k + 3, false, true);
}
function slideClose(g) {
  const t = T[LANG];
  medallion(g, 540, 360, 175, { ring: true });
  const s = LANG === 'en' ? 62 : 72; setFont(g, F.title(s), LANG === 'en' ? 2 : 0); const ls = wrap(g, LANG === 'en' ? t.want.toUpperCase() : t.want, 860);
  let y = 640; for (const l of ls) { txt(g, l, 540, y, 'center'); y += Math.round(s * 1.18); }
  { const o = t.book; const so = fitSize(g, o, F.label, LANG === 'en' ? 44 : 50, 34, 860); setFont(g, F.label(so)); txt(g, o, 540, y + 20, 'center', VERM_D); y += 50; }
  // the plaque: vellum in a gold-leaf frame
  const py = y + 20, pw = 640, ph = 150, px = 540 - pw / 2;
  const fr = P2(q => { q.roundRect(px, py, pw, ph, 18); q.roundRect(px + 14, py + 14, pw - 28, ph - 28, 10); });
  gold(g, fr, [px, py, pw, ph], { rule: 'evenodd', lw: 2.2, rimW: 3 });
  const inner = P2(q => q.roundRect(px + 14, py + 14, pw - 28, ph - 28, 10)); g.fillStyle = VELL; g.fill(inner); rimShade(g, inner, 'rgba(168,128,26,.35)', 8); ink(g, inner, 1.6);
  const s2 = fitSize(g, PHONE, F.label, 76, 50, pw - 80, 2); setFont(g, `700 ${s2}px PoppinsT`, 2); txt(g, PHONE, 540, py + ph / 2 + s2 * .36, 'center', VERM_D);
  let y2 = py + ph + 100; const s3 = Math.round(38 * hiScale(1.08)); setFont(g, F.med(s3));
  for (const l of wrapBal(g, t.save, 840)) { txt(g, l, 540, y2, 'center'); y2 += Math.round(s3 * 1.3); }
  divider(g, y2 + 6, 420);
  if (y2 + 10 > 1215) REPORT.push({ slide: CUR, issue: 'close slide overflow' });
  footer(g, 15, false);
}

// ---------------------------------------------------------------- entry
let READY = null;
window.setup = async function (data) {
  D = data;
  await Promise.all(['700 40px Cinzel', '600 40px Cinzel', '400 40px PoppinsT', '500 40px PoppinsT', '700 40px PoppinsT', '40px Tiro', '500 40px MuktaT', '600 40px MuktaT', '700 40px MuktaT', '600 40px ZodiacT']
    .map(f => document.fonts.load(f, f.includes('Tiro') || f.includes('Mukta') ? 'कखग 123' : f.includes('Zodiac') ? ZOD.join('') : 'Abc 123')));
  GOLDC = makeGold(); GOLDF = makeGoldFine(512, 7, 1); GOLDFF = makeGoldFine(512, 11, 1.6); SPKC = makeSpk(); GRAINC = makeGrain();
  PAPER = makePaper();
  return true;
};
window.draw = function (lang, n) {
  LANG = lang; CUR = `${lang}/${n}`; const g = ctx;
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  delete g.__gp;   // reset cached patterns per frame (render state hygiene)
  background(g); border(g);
  if (n === 1) slideCover(g); else if (n === 2) slideSky(g); else if (n === 15) slideClose(g); else slideRashi(g, n - 3);
  return cv.toDataURL('image/png');
};
