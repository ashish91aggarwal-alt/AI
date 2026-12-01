// Margashirsha (Bhaumvati) Amavasya reel: the whole film, deterministic in t (any frame renders on its own).
// Flat silkscreen-poster world lifted with cinematic light (fx.js from the Kaal Bhairav reference build).
// Krishna is the owner-generated AI still (art/krishna_*.png); he never moves as a picture, only the camera moves.
const path = require('path');
const X = require('./fx');
const T = require('./timing');
const { f, ease, seg, lerp, hash, noise, shoot, embers, dust, flare, bloom } = X;
const ART = 'file://' + path.resolve(__dirname, '../art') + '/';
const W = 1080, H = 1920;
const sm = (t, a, b) => seg(t, a, b);

// ---------------- defs ----------------
const defs = () => `<defs>
<linearGradient id="nightSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070821"/><stop offset=".55" stop-color="#151750"/><stop offset="1" stop-color="#2b2266"/></linearGradient>
<radialGradient id="corona" cx=".5" cy=".5" r=".5"><stop offset=".55" stop-color="#ffc864" stop-opacity=".55"/><stop offset=".72" stop-color="#ffb04a" stop-opacity=".22"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0"/></radialGradient>
<radialGradient id="moonLit" cx=".4" cy=".4" r=".7"><stop offset="0" stop-color="#fffaf0"/><stop offset=".7" stop-color="#f3e7c8"/><stop offset="1" stop-color="#d9c9a0"/></radialGradient>
<radialGradient id="diyaGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd27a" stop-opacity=".9"/><stop offset=".35" stop-color="#ff9a3a" stop-opacity=".35"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
<radialGradient id="flameOut" cx=".5" cy=".7" r=".6"><stop offset="0" stop-color="#fff6c8"/><stop offset=".45" stop-color="#ffc24a"/><stop offset="1" stop-color="#ff6a14"/></radialGradient>
<linearGradient id="clay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8693a"/><stop offset="1" stop-color="#6e2c12"/></linearGradient>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9d6b0"/><stop offset="1" stop-color="#c9a77a"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a86f45"/><stop offset="1" stop-color="#5e3520"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6b3a1e"/><stop offset=".5" stop-color="#8a4f2a"/><stop offset="1" stop-color="#5a2e16"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfe8ff" stop-opacity=".0"/><stop offset=".2" stop-color="#dfe8ff" stop-opacity=".55"/><stop offset="1" stop-color="#ffe6b0" stop-opacity=".35"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0a8"/><stop offset=".5" stop-color="#ffcf4a"/><stop offset="1" stop-color="#e89a18"/></linearGradient>
<linearGradient id="doorLight" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe4a0"/><stop offset="1" stop-color="#ffb24a"/></linearGradient>
<filter id="ds" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="8" stdDeviation="6" flood-color="#000" flood-opacity=".75"/></filter>
<filter id="soft30" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
<filter id="soft60" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="60"/></filter>
</defs>`;

// ---------------- text (bold Instagram style: Anton, gold, thick outline, red punch box) ----------------
function A(txt, x, y, size, fill = 'url(#gold)', o = 1, maxW = 780, anchor = 'middle') {
  const est = txt.length * size * .47, sz = est > maxW ? size * maxW / est : size;
  return `<text x="${f(x)}" y="${f(y)}" text-anchor="${anchor}" font-family="Anton" font-size="${f(sz)}" fill="${fill}" stroke="#0b0306" stroke-width="${f(sz * .13)}" stroke-linejoin="round" paint-order="stroke" letter-spacing="2" opacity="${f(o)}">${txt}</text>`;
}
function redBox(txt, cx, y, size, o = 1, maxW = 740) {
  const est = Math.min(txt.length * size * .47, maxW), sz = txt.length * size * .47 > maxW ? size * maxW / (txt.length * size * .47) : size;
  const hw = est / 2 + 34, top = y - sz * .95, bot = y + sz * .28;
  return `<g opacity="${f(o)}"><path d="M${f(cx - hw + 10)},${f(top)} L${f(cx + hw + 10)},${f(top - 6)} L${f(cx + hw - 4)},${f(bot)} L${f(cx - hw - 8)},${f(bot + 6)} Z" fill="#d4141c"/>${A(txt, cx, y, sz, '#fff3d0', 1, maxW)}</g>`;
}
// pop-in scale for a text block
const pop = (svg, t, t0, cx, cy, dur = .28) => { const u = seg(t, t0, t0 + dur); if (u <= 0) return ''; const k = u < 1 ? .6 + .4 * u + .12 * Math.sin(u * Math.PI) : 1; return `<g transform="translate(${f(cx)} ${f(cy)}) scale(${f(k)}) translate(${f(-cx)} ${f(-cy)})" opacity="${f(Math.min(1, u * 1.6))}">${svg}</g>`; };

// ---------------- world pieces ----------------
function stars(t, n = 170, seed = 3, box = [-300, -1400, 1680, 2600]) {
  let s = '';
  for (let i = 0; i < n; i++) {
    const x = box[0] + hash(i * 3 + seed) * box[2], y = box[1] + hash(i * 7 + seed) * box[3], r = .9 + hash(i * 11 + seed) * 2.4;
    const tw = .45 + .55 * (0.5 + 0.5 * Math.sin(t * (1.2 + hash(i) * 2.4) + i));
    s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="#fff" opacity="${f(tw * (.5 + hash(i * 5) * .5))}"/>`;
  }
  return s;
}
function skyBands() { // silkscreen poster bands
  return `<rect x="-600" y="-2400" width="2280" height="4600" fill="url(#nightSky)"/>` + [0, 1, 2, 3, 4].map(i => `<rect x="-600" y="${-200 + i * 260}" width="2280" height="260" fill="#ffffff" opacity="${f(.012 + i * .01)}"/>`).join('');
}
function newMoon(cx, cy, R, t, glow = 1) { // Amavasya: the moon is dark; only a gold ring and corona show where it is
  const br = 1 + .04 * Math.sin(t * 1.3);
  return `<circle cx="${cx}" cy="${cy}" r="${f(R * 1.9 * br)}" fill="url(#corona)" opacity="${f(.9 * glow)}"/>`
    + [1.18, 1.34, 1.52].map((k, i) => `<circle cx="${cx}" cy="${cy}" r="${f(R * k)}" fill="none" stroke="#ffd98a" stroke-width="3" opacity="${f((.28 - i * .07) * glow)}"/>`).join('')
    + `<circle cx="${cx}" cy="${cy}" r="${f(R + 4)}" fill="#ffd68c" opacity="${f(glow)}"/><circle cx="${cx}" cy="${cy}" r="${f(R + 4)}" fill="none" stroke="#fff1c4" stroke-width="8" opacity="${f(.75 * glow)}" filter="url(#dof4)"/>`
    + `<circle cx="${cx}" cy="${cy}" r="${f(R - 4)}" fill="#0f1036"/><circle cx="${f(cx - R * .2)}" cy="${f(cy - R * .15)}" r="${f(R * .7)}" fill="#1a1c4e" opacity=".5" filter="url(#dof24)"/>`;
}
function crescent(cx, cy, R, lit) { // lit 1 = wide crescent, 0 = dark. The shadow disc slides over the lit disc.
  const id = 'cr' + Math.round(lit * 1000), off = R * 0.95 * lit;
  return `<clipPath id="${id}"><circle cx="${cx}" cy="${cy}" r="${R}"/></clipPath><circle cx="${cx}" cy="${cy}" r="${f(R * 1.6)}" fill="url(#corona)" opacity="${f(.25 + .5 * lit)}"/>`
    + `<g clip-path="url(#${id})"><circle cx="${cx}" cy="${cy}" r="${R}" fill="url(#moonLit)"/><circle cx="${f(cx + off)}" cy="${f(cy - off * .12)}" r="${f(R * 1.02)}" fill="#11123a"/></g>`
    + `<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="#ffd68c" stroke-width="3" opacity="${f(.35 + .3 * (1 - lit))}"/>`;
}
function hills(base = 1500, col = ['#120f33', '#0b0a22', '#07061a']) {
  return `<path d="M-700 ${base - 60} C -300 ${base - 160}, 100 ${base - 120}, 380 ${base - 90} S 900 ${base - 40}, 1800 ${base - 120} L 1800 3200 L -700 3200 Z" fill="${col[0]}"/>`
    + `<path d="M-700 ${base + 20} C -200 ${base - 70}, 300 ${base - 60}, 560 ${base - 50} S 1200 ${base + 10}, 1800 ${base - 30} L 1800 3200 L -700 3200 Z" fill="${col[1]}"/>`
    + `<path d="M-700 ${base + 140} C 0 ${base + 90}, 700 ${base + 120}, 1800 ${base + 80} L 1800 3200 L -700 3200 Z" fill="${col[2]}"/>`;
}
function flame(x, y, s, t, seed = 0) { // living diya flame: designed flicker (layered sines), never random jitter
  const fl = .5 * Math.sin(t * 9 + seed) + .3 * Math.sin(t * 13.7 + seed * 2) + .2 * Math.sin(t * 21 + seed * 3);
  const h = 70 * s * (1 + .08 * fl), w = 22 * s * (1 - .05 * fl), lean = 6 * s * Math.sin(t * 2.3 + seed);
  const outer = `M${f(x)},${f(y)} C ${f(x - w)},${f(y - h * .25)} ${f(x - w * .7)},${f(y - h * .7)} ${f(x + lean)},${f(y - h)} C ${f(x + w * .7)},${f(y - h * .7)} ${f(x + w)},${f(y - h * .25)} ${f(x)},${f(y)} Z`;
  const ih = h * .55, iw = w * .45;
  const inner = `M${f(x)},${f(y - 4 * s)} C ${f(x - iw)},${f(y - ih * .3)} ${f(x - iw * .6)},${f(y - ih * .8)} ${f(x + lean * .6)},${f(y - ih)} C ${f(x + iw * .6)},${f(y - ih * .8)} ${f(x + iw)},${f(y - ih * .3)} ${f(x)},${f(y - 4 * s)} Z`;
  return `<circle cx="${f(x)}" cy="${f(y - h * .45)}" r="${f(260 * s * (1 + .04 * fl))}" fill="url(#diyaGlow)"/>`
    + `<path d="${outer}" fill="url(#flameOut)"/><path d="${inner}" fill="#fffbe6"/><ellipse cx="${f(x)}" cy="${f(y - 2 * s)}" rx="${f(5 * s)}" ry="${f(8 * s)}" fill="#3a7bd5" opacity=".55"/>`;
}
function diya(x, y, s, t, lit = 1, seed = 0) { // clay diya: bowl, pinched spout, oil, wick
  const bowl = `M${f(x - 70 * s)},${f(y - 10 * s)} C ${f(x - 66 * s)},${f(y + 40 * s)} ${f(x + 60 * s)},${f(y + 44 * s)} ${f(x + 72 * s)},${f(y - 6 * s)} L ${f(x + 110 * s)},${f(y - 22 * s)} C ${f(x + 80 * s)},${f(y - 4 * s)} ${f(x + 40 * s)},${f(y - 30 * s)} ${f(x)},${f(y - 30 * s)} C ${f(x - 40 * s)},${f(y - 30 * s)} ${f(x - 70 * s)},${f(y - 24 * s)} ${f(x - 70 * s)},${f(y - 10 * s)} Z`;
  return `<ellipse cx="${f(x + 10 * s)}" cy="${f(y + 40 * s)}" rx="${f(110 * s)}" ry="${f(14 * s)}" fill="#000" opacity=".45" filter="url(#dof6)"/>`
    + `<path d="${bowl}" fill="url(#clay)"/><ellipse cx="${f(x)}" cy="${f(y - 18 * s)}" rx="${f(60 * s)}" ry="${f(12 * s)}" fill="#5a2a0e"/><ellipse cx="${f(x - 4 * s)}" cy="${f(y - 17 * s)}" rx="${f(48 * s)}" ry="${f(8 * s)}" fill="#c99a2e" opacity=".8"/>`
    + `<path d="M${f(x - 64 * s)},${f(y - 8 * s)} C ${f(x - 40 * s)},${f(y + 20 * s)} ${f(x + 40 * s)},${f(y + 22 * s)} ${f(x + 66 * s)},${f(y - 4 * s)}" fill="none" stroke="#e48a52" stroke-width="${f(3 * s)}" opacity=".6"/>`
    + `<path d="M${f(x + 84 * s)},${f(y - 18 * s)} L ${f(x + 96 * s)},${f(y - 30 * s)}" stroke="#2a1608" stroke-width="${f(5 * s)}" stroke-linecap="round"/>`
    + (lit > 0 ? `<g opacity="${f(lit)}">${flame(x + 98 * s, y - 30 * s, s * (.4 + .6 * lit), t, seed)}</g>` : '');
}
function krishna(which, x, y, w, o = 1) { const h = w * 1.5; return `<image href="${ART}krishna_${which}.png" x="${f(x - w / 2)}" y="${f(y - h)}" width="${f(w)}" height="${f(h)}" opacity="${f(o)}"/>`; }

// a framed photo of an elder (generic silhouette, no real face), with a marigold garland; warm 0..1
function photo(x, y, w, h, kind, warm, t) {
  const fr = 14, cold = '#2a3a66', amb = '#e6a64a';
  const bg = warm > 0 ? `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${cold}"/><rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${amb}" opacity="${f(warm)}"/>` : `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${cold}"/>`;
  const cx = x + w / 2, by = y + h;
  const sil = kind === 'dadi' // pallu over the head
    ? `<path d="M${f(cx - w * .36)},${f(by)} C ${f(cx - w * .36)},${f(by - h * .32)} ${f(cx - w * .3)},${f(by - h * .5)} ${f(cx - w * .22)},${f(by - h * .62)} C ${f(cx - w * .24)},${f(by - h * .84)} ${f(cx + w * .24)},${f(by - h * .84)} ${f(cx + w * .22)},${f(by - h * .62)} C ${f(cx + w * .3)},${f(by - h * .5)} ${f(cx + w * .36)},${f(by - h * .32)} ${f(cx + w * .36)},${f(by)} Z"/>`
    : kind === 'pagdi' // turban
      ? `<path d="M${f(cx - w * .38)},${f(by)} C ${f(cx - w * .38)},${f(by - h * .3)} ${f(cx - w * .2)},${f(by - h * .38)} ${f(cx - w * .14)},${f(by - h * .42)} L${f(cx + w * .14)},${f(by - h * .42)} C ${f(cx + w * .2)},${f(by - h * .38)} ${f(cx + w * .38)},${f(by - h * .3)} ${f(cx + w * .38)},${f(by)} Z"/><ellipse cx="${f(cx)}" cy="${f(by - h * .55)}" rx="${f(w * .15)}" ry="${f(h * .14)}"/><path d="M${f(cx - w * .2)},${f(by - h * .66)} C ${f(cx - w * .22)},${f(by - h * .86)} ${f(cx + w * .22)},${f(by - h * .86)} ${f(cx + w * .2)},${f(by - h * .66)} Z"/>`
      : `<path d="M${f(cx - w * .38)},${f(by)} C ${f(cx - w * .38)},${f(by - h * .3)} ${f(cx - w * .2)},${f(by - h * .38)} ${f(cx - w * .14)},${f(by - h * .42)} L${f(cx + w * .14)},${f(by - h * .42)} C ${f(cx + w * .2)},${f(by - h * .38)} ${f(cx + w * .38)},${f(by - h * .3)} ${f(cx + w * .38)},${f(by)} Z"/><ellipse cx="${f(cx)}" cy="${f(by - h * .58)}" rx="${f(w * .16)}" ry="${f(h * .17)}"/><path d="M${f(cx - w * .1)},${f(by - h * .6)} h${f(w * .2)}" stroke="#d9c9a0" stroke-width="3" opacity=".6"/>`;
  let garland = ''; const n = 13;
  for (let i = 0; i < n; i++) { const u = i / (n - 1), gx = x - 6 + u * (w + 12), gy = y + 6 + Math.sin(u * Math.PI) * h * .22; garland += `<circle cx="${f(gx)}" cy="${f(gy)}" r="${f(w * .055)}" fill="${i % 2 ? '#ff9f1c' : '#ffc23a'}"/>`; }
  return `<g><rect x="${f(x - fr)}" y="${f(y - fr)}" width="${f(w + 2 * fr)}" height="${f(h + 2 * fr)}" rx="4" fill="#6b3a1e" stroke="#2a1608" stroke-width="3"/><rect x="${f(x - fr + 5)}" y="${f(y - fr + 5)}" width="${f(w + 2 * fr - 10)}" height="${f(h + 2 * fr - 10)}" fill="none" stroke="#e0b060" stroke-width="2" opacity=".7"/>`
    + bg + `<g fill="#141a30" opacity="${f(.9 - .25 * warm)}">${sil}</g>` + `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="#ffd27a" opacity="${f(.18 * warm * (1 + .1 * Math.sin(t * 3)))}"/>` + garland + `</g>`;
}

// the family courtyard (aangan). World space: wall from y 520 to 1420, floor below, step at 1420-1500.
// o = { warm: 0..1 courtyard light, photos: [w1,w2,w3], door: 0..1 open, red: 0..1 Mangal wash, diyaLit, diyaOn }
function courtyard(t, o) {
  const warm = o.warm || 0;
  let s = '';
  s += `<rect x="-600" y="500" width="2280" height="940" fill="url(#wall)"/><rect x="-600" y="500" width="2280" height="940" fill="#1b2050" opacity="${f(.62 * (1 - warm))}"/>`;
  s += `<rect x="-600" y="486" width="2280" height="28" fill="#8a5a36"/><rect x="-600" y="486" width="2280" height="28" fill="#141838" opacity="${f(.55 * (1 - warm))}"/>`;
  // wall paint bands, plaster streaks (poster look)
  s += `<rect x="-600" y="1250" width="2280" height="170" fill="#a8673e" opacity=".5"/><rect x="-600" y="1244" width="2280" height="8" fill="#7a3f22" opacity=".6"/>`;
  for (let i = 0; i < 26; i++) { const x = -560 + i * 88 + hash(i) * 40; s += `<rect x="${f(x)}" y="${f(540 + hash(i * 3) * 200)}" width="${f(3 + hash(i * 5) * 6)}" height="${f(200 + hash(i * 7) * 400)}" fill="#8a6a48" opacity="${f(.06 + hash(i * 9) * .08)}"/>`; }
  s += `<path d="M960,560 l14,40 l-10,26 l18,44" stroke="#7a5a3a" stroke-width="3" fill="none" opacity=".35"/><path d="M60,1100 l20,30 l-6,30" stroke="#7a5a3a" stroke-width="3" fill="none" opacity=".3"/>`;
  // wall niche (aala) with a small diya that lights with the courtyard
  s += `<path d="M900,1100 L900,960 Q 960,900 1020,960 L1020,1100 Z" fill="#5a3a22" stroke="#3a2012" stroke-width="4"/><path d="M910,1100 L910,966 Q 960,914 1010,966 L1010,1100 Z" fill="#2a1a10"/>` + diya(948, 1094, .42, t, seg(warm, .45, .6), 11);
  // warm light pool on the wall from the diyas
  if (warm > 0) s += `<ellipse cx="560" cy="1300" rx="900" ry="520" fill="#ffb24a" opacity="${f(.22 * warm)}" filter="url(#soft60)"/>`;
  // arched wooden door (left), leaves swing open on their hinges
  const dx = -360, dy = 760, dw = 300, dh = 600, op = o.door || 0;
  s += `<path d="M${dx - 20},${dy + dh} L${dx - 20},${dy + 70} Q ${dx + dw / 2},${dy - 70} ${dx + dw + 20},${dy + 70} L${dx + dw + 20},${dy + dh} Z" fill="#4a2a14"/>`;
  s += `<path d="M${dx},${dy + dh} L${dx},${dy + 80} Q ${dx + dw / 2},${dy - 40} ${dx + dw},${dy + 80} L${dx + dw},${dy + dh} Z" fill="url(#doorLight)" opacity="${f(.15 + .85 * op)}"/>`;
  const leaf = (hx, dir) => { const k = Math.cos(op * 1.35); const lw = dw / 2 * k; const x0 = hx, x1 = hx + dir * lw; return `<path d="M${f(x0)},${dy + dh} L${f(x0)},${dy + 90} Q ${f((x0 + x1) / 2)},${dy + 10} ${f(x1)},${dy + 70 + 20 * (1 - k)} L${f(x1)},${dy + dh} Z" fill="url(#wood)" stroke="#2a1608" stroke-width="3"/>` + [0.3, 0.65].map(v => `<rect x="${f(Math.min(x0, x1) + 6)}" y="${f(dy + 120 + v * 380)}" width="${f(Math.max(2, Math.abs(lw) - 12))}" height="10" fill="#c9922e" opacity=".8"/>`).join(''); };
  s += leaf(dx, 1) + leaf(dx + dw, -1);
  // toran: mango leaves and marigolds on a string across the door top
  for (let i = 0; i < 11; i++) { const u = i / 10, tx = dx - 30 + u * (dw + 60), ty = dy - 30 + Math.sin(u * Math.PI) * 26;
    s += i % 2 ? `<circle cx="${f(tx)}" cy="${f(ty + 6)}" r="13" fill="#ff9f1c"/>` : `<path d="M${f(tx)},${f(ty)} C ${f(tx - 14)},${f(ty + 30)} ${f(tx - 6)},${f(ty + 56)} ${f(tx)},${f(ty + 66)} C ${f(tx + 6)},${f(ty + 56)} ${f(tx + 14)},${f(ty + 30)} ${f(tx)},${f(ty)} Z" fill="#3f8a34" stroke="#24561f" stroke-width="2"/>`; }
  s += `<path d="M${dx - 34},${dy - 32} Q ${dx + dw / 2},${dy + 2} ${dx + dw + 34},${dy - 32}" stroke="#7a4a2a" stroke-width="3" fill="none"/>`;
  if (op > 0) s += `<path d="M${dx},${dy + dh} L${dx + dw},${dy + dh} L${dx + dw + 260},${dy + dh + 300} L${dx - 120},${dy + dh + 300} Z" fill="#ffd27a" opacity="${f(.35 * op)}" filter="url(#dof12)"/>`;
  // three framed photos of the elders on the wall
  const ph = o.photos || [0, 0, 0];
  s += photo(120, 700, 170, 210, 'dadi', ph[0], t) + photo(380, 660, 190, 240, 'pagdi', ph[1], t) + photo(660, 700, 170, 210, 'dada', ph[2], t);
  // tulsi chaura (right)
  s += `<rect x="1180" y="1150" width="220" height="270" fill="#b5562e" stroke="#4a1f0e" stroke-width="4"/><rect x="1160" y="1130" width="260" height="34" fill="#cf6d3e"/><rect x="1200" y="1200" width="180" height="20" fill="#ffd27a" opacity=".6"/>`;
  for (let i = 0; i < 9; i++) { const a = -1.2 + i * .3, lx = 1290 + Math.cos(a - 1.57) * 0, ly = 1130; s += `<path d="M${lx},${ly} Q ${f(lx + Math.sin(a) * 60)},${f(ly - 70)} ${f(lx + Math.sin(a) * 110)},${f(ly - 150 - 20 * Math.cos(a))}" stroke="#2f6b2a" stroke-width="6" fill="none"/><ellipse cx="${f(lx + Math.sin(a) * 110)}" cy="${f(ly - 150 - 20 * Math.cos(a))}" rx="16" ry="9" fill="#3f8a34" transform="rotate(${f(a * 40)} ${f(lx + Math.sin(a) * 110)} ${f(ly - 150 - 20 * Math.cos(a))})"/>`; }
  // floor and the step
  s += `<rect x="-600" y="1420" width="2280" height="1200" fill="url(#floor)"/><rect x="-600" y="1420" width="2280" height="1200" fill="#141838" opacity="${f(.6 * (1 - warm))}"/>`;
  s += `<rect x="-600" y="1420" width="2280" height="22" fill="#d9a070" opacity=".55"/>`;
  // rangoli on the floor in front of the step (flat ellipse, poster colours)
  if (o.rangoli !== false) { const cx = 540, cy = 1660, sc = .62; const ring = (r, c, n, rr) => { let o = ''; for (let i = 0; i < n; i++) { const a = i / n * 6.283; o += `<ellipse cx="${f(cx + Math.cos(a) * r)}" cy="${f(cy + Math.sin(a) * r * .32)}" rx="${rr}" ry="${f(rr * .4)}" fill="${c}"/>`; } return o; };
    s += `<g transform="translate(${cx} ${cy}) scale(${sc}) translate(${-cx} ${-cy})"><ellipse cx="${cx}" cy="${cy}" rx="260" ry="84" fill="#f4efe4" opacity=".85"/><ellipse cx="${cx}" cy="${cy}" rx="214" ry="68" fill="#d4141c"/><ellipse cx="${cx}" cy="${cy}" rx="160" ry="51" fill="#ffb21c"/><ellipse cx="${cx}" cy="${cy}" rx="100" ry="32" fill="#2f6bd0"/><ellipse cx="${cx}" cy="${cy}" rx="44" ry="14" fill="#f4efe4"/>` + ring(237, '#ffffff', 22, 10) + ring(186, '#d4141c', 16, 14) + `</g>`; }
  // Mangal (Tuesday) red wash
  if (o.red) s += `<rect x="-600" y="480" width="2280" height="2200" fill="#e0302a" opacity="${f(.32 * o.red)}" style="mix-blend-mode:color"/>`;
  return s;
}

// south compass: the needle swings and settles on S (designed damped swing)
function compass(cx, cy, r, t, t0, o = 1) {
  const u = Math.max(0, t - t0), ang = 180 + 120 * Math.exp(-u * 2.2) * Math.cos(u * 7);
  return `<g opacity="${f(o)}"><circle cx="${cx}" cy="${cy}" r="${r}" fill="#0b0d2a" stroke="#ffcf6a" stroke-width="6"/><circle cx="${cx}" cy="${cy}" r="${r - 14}" fill="none" stroke="#ffcf6a" stroke-width="2" opacity=".5"/>`
    + ['N', 'E', 'S', 'W'].map((k, i) => { const a = i * Math.PI / 2 - Math.PI / 2, x = cx + Math.cos(a) * (r - 34), y = cy + Math.sin(a) * (r - 34) + 14; return `<text x="${f(x)}" y="${f(y)}" text-anchor="middle" font-family="Anton" font-size="${k === 'S' ? 44 : 30}" fill="${k === 'S' ? '#ff5a4a' : '#ffe6b0'}">${k}</text>`; }).join('')
    + `<g transform="rotate(${f(ang)} ${cx} ${cy})"><path d="M${cx},${cy - r + 54} L${cx + 14},${cy} L${cx},${cy + 14} L${cx - 14},${cy} Z" fill="#ff3a2a"/><path d="M${cx},${cy + r - 54} L${cx + 14},${cy} L${cx - 14},${cy} Z" fill="#e0e4f0"/></g><circle cx="${cx}" cy="${cy}" r="8" fill="#ffcf6a"/></g>`;
}

// a hand (flat cartoon, with a kurta sleeve) carrying a lit diya down onto the step, then letting go and leaving
function handWithDiya(t, t0, x, y, s) {
  const u1 = seg(t, t0, t0 + 1.3), u2 = seg(t, t0 + 1.6, t0 + 2.4);
  // the diya travels down with the hand and rests on the floor; then the hand slides back out to the right
  const dX = x + lerp(150, 0, u1) * s, dY = y - lerp(200, 0, u1) * s;
  const eu = u2 * u2 * (3 - 2 * u2); const hx = dX + 560 * eu * s + 30 * Math.sin(u2 * Math.PI) * s, hy = dY - 60 * Math.sin(u2 * Math.PI) * s - 20 * eu * s;
  const skin = '#c98a5e', line = '#6a3a22', k = s;
  const P = (px, py) => `${f(hx + px * k)},${f(hy + py * k)}`;
  let back = '', front = '';
  if (u2 < 1) {
    // kurta sleeve and wrist from the right
    back += `<path d="M${P(122, -10)} C ${P(260, -40)} ${P(420, -110)} ${P(640, -150)} L${P(680, 60)} C ${P(460, 70)} ${P(280, 60)} ${P(128, 50)} Z" fill="#7a1c22"/>` + [0.35, 0.6, 0.82].map(v => `<path d="M${P(130 + v * 500, -14 - v * 120)} C ${P(140 + v * 500, 10)} ${P(130 + v * 500, 40)} ${P(120 + v * 500, 56)}" stroke="#4a0e12" stroke-width="${f(4 * k)}" fill="none" opacity=".7"/>`).join('') + `<path d="M${P(122, -10)} L${P(128, 50)}" stroke="#e0b040" stroke-width="${f(12 * k)}" stroke-linecap="round"/>`;
    // flat palm under the bowl (seen from the side), little-finger edge toward us
    back += `<path d="M${P(118, 4)} C ${P(80, 0)} ${P(10, 30)} ${P(-40, 34)} C ${P(-70, 36)} ${P(-84, 28)} ${P(-78, 16)} C ${P(-60, 18)} ${P(-20, 14)} ${P(10, 8)} L ${P(118, -10)} Z" fill="${skin}" stroke="${line}" stroke-width="${f(3 * k)}" stroke-linejoin="round"/>`;
    back += `<path d="M${P(118, 10)} C ${P(80, 40)} ${P(20, 52)} ${P(-30, 46)} C ${P(-60, 44)} ${P(-80, 36)} ${P(-78, 22)}" fill="${skin}" stroke="${line}" stroke-width="${f(3 * k)}" stroke-linejoin="round"/>`;
    // four fingertips curling up the far side of the bowl, stacked (side view), each with a knuckle line
    [[-74, 20, 13], [-82, 8, 12], [-86, -4, 11], [-84, -15, 9]].forEach(([fx, fy, r]) => {
      front += `<path d="M${P(fx + 18, fy + r)} C ${P(fx - r, fy + r)} ${P(fx - r - 4, fy - r)} ${P(fx + 4, fy - r)} C ${P(fx + 12, fy - r)} ${P(fx + 16, fy - 2)} ${P(fx + 18, fy + r)} Z" fill="${skin}" stroke="${line}" stroke-width="${f(2.5 * k)}" stroke-linejoin="round"/>`; });
    // thumb resting over the near rim, with a nail
    front += `<path d="M${P(104, -10)} C ${P(92, -36)} ${P(70, -46)} ${P(50, -42)} C ${P(38, -40)} ${P(36, -28)} ${P(46, -24)} C ${P(62, -22)} ${P(80, -14)} ${P(92, 2)} Z" fill="${skin}" stroke="${line}" stroke-width="${f(2.8 * k)}" stroke-linejoin="round"/><path d="M${P(48, -38)} C ${P(56, -40)} ${P(60, -34)} ${P(56, -29)} C ${P(50, -28)} ${P(44, -31)} ${P(48, -38)} Z" fill="#e8b48e"/>`;
  }
  return `<g opacity="${f(1 - u2 * 0)}">${back}</g>` + diya(dX, dY, s, t, 1, 2) + (u2 < 1 ? `<g transform="translate(${f(520 * u2 * s * 0)} 0)">${front}</g>` : '');
}

// ---------------- the film ----------------
function frame(t) {
  X.setT(t);
  let s = '';
  const hookO = (1 - seg(t, T.hookOff - .25, T.hookOff)) + seg(t, T.END - .3, T.END - .02);
  if (t < T.toClose) {
    // S1a: diya close-up, warm gold flare blooms from the flame at 0.2 s
    const k = (.3 + .7 * seg(t, T.hookFlare, T.hookFlare + .5)) * (1 - .55 * seg(t, .8, T.toClose));
    const whip = seg(t, T.toClose - .28, T.toClose);
    s += shoot([{ svg: skyBands() + stars(t, 120, 5), k: .3 }, { svg: `<rect x="-600" y="1180" width="2280" height="1400" fill="#140f24"/><rect x="-600" y="1180" width="2280" height="10" fill="#3a2a40"/>`, k: .8 },
      { svg: `<ellipse cx="640" cy="1080" rx="620" ry="520" fill="#ffb24a" opacity=".28" filter="url(#soft60)"/>` + diya(270, 1320, 3.8, t, 1, 0) + embers(t, { n: 30, x0: 520, x1: 780, y0: 1000, rise: 120, seed: 3, size: .8 }), k: 1 }],
      { zoom: lerp(1.04, 1.1, t / T.toClose), y: 960 + 900 * whip * whip });
    s += `<g style="mix-blend-mode:screen">${flare(642, 1060, 1.5 * k)}</g>` + `<rect width="1080" height="1920" fill="#ffd27a" opacity="${f(.35 * k)}"/>`;
    if (whip > 0) s += `<rect width="1080" height="1920" fill="#0b0d2a" opacity="${f(.6 * whip)}"/>`;
  } else if (t < T.toWide) {
    // S1b: close Krishna on the dark new moon (the approved hook frame), slow push-in
    const u = (t - T.toClose) / (T.toWide - T.toClose), arr = 1 - seg(t, T.toClose, T.toClose + .3);
    s += shoot([{ svg: skyBands() + stars(t, 170, 9), k: .2 }, { svg: newMoon(520, 1110, 360, t), k: .45 },
      { svg: embers(t, { n: 26, x0: 0, x1: 1080, y0: 1900, rise: 90, seed: 7, size: .7, op: .6 }), k: .8 },
      { svg: krishna('2_close', 490, 1900 + 70, 1024 * .86 * 1080 / 1024 * 1.0), k: 1 }],
      { zoom: lerp(1.0, 1.08, ease(u)), y: lerp(960, 930, u) - 300 * arr * arr, roll: lerp(-.6, .4, u) });
    s += `<g style="mix-blend-mode:screen">${flare(560, 750, .25 * (0.5 + .5 * Math.sin(t * 2)))}</g>`;
    if (arr > 0) s += `<rect width="1080" height="1920" fill="#0b0d2a" opacity="${f(.6 * arr)}"/>`;
  } else if (t < T.b2) {
    // S1c: crane pull-out to full Krishna standing on the hill, dark moon behind
    const u = ease((t - T.toWide) / (T.b2 - T.toWide));
    s += shoot([{ svg: skyBands() + stars(t, 170, 9), k: .15 }, { svg: newMoon(560, 980, 300, t), k: .4 },
      { svg: hills(1590), k: .9 }, { svg: `<ellipse cx="552" cy="1592" rx="120" ry="12" fill="#000" opacity=".6" filter="url(#dof6)"/>` + krishna('1_full', 540, 1622, 740), k: 1 },
      { svg: dust(t, { n: 30, col: '#ffe6b0', op: .35 }), k: 1.2 }],
      { zoom: lerp(1.12, 1.0, u), y: lerp(760, 960, u), roll: lerp(.5, -.3, u) });
    s += pop(`<g filter="url(#ds)">${A('MAHINON MEIN MAIN', 540, 320, 84, '#ffffff')}${A('MARGASHIRSHA', 540, 430, 110)}${A('— KRISHNA, GITA 10.35', 540, 500, 46, '#ffffff')}</g>`, t, T.toWide + .15, 540, 400);
  } else if (t < T.b3) {
    if (t < T.path) {
      // S2a: the moon wanes to Amavasya in match cuts (same frame position), one chime per cut
      const phases = [1, .62, .3, 0], i = Math.min(3, Math.floor((t - T.b2) / ((T.path - T.b2) / 4))), lt = phases[i];
      const lu = (t - T.b2) / (T.path - T.b2);
      s += shoot([{ svg: skyBands() + stars(t, 200, 13), k: .2 }, { svg: lt > 0 ? crescent(540, 900, 330, lt) : newMoon(540, 900, 330, t), k: .5 }, { svg: hills(1700), k: .9 }],
        { zoom: lerp(1.0, 1.14, lu) });
      s += pop(`<g filter="url(#ds)">${A('AMAVASYA', 540, 380, 110)}${redBox('PITRON KA DIN', 540, 500, 76)}</g>`, t, T.b2 + .1, 540, 420);
    } else {
      // S2b: a soft silver path falls from the dark moon to the family courtyard; the camera tilts down along it
      const u = ease((t - T.path) / (T.b3 - T.path));
      const world = skyBands() + stars(t, 220, 13) + newMoon(540, -500, 300, t)
        + `<path d="M480,-420 L600,-420 L980,1480 L120,1480 Z" fill="url(#beam)" opacity=".7" filter="url(#dof16)"/>`
        + dust(t, { n: 60, col: '#eef2ff', op: .5, box: [200, -400, 700, 1800], drift: 6 });
      s += shoot([{ svg: world, k: .7 }, { svg: courtyard(t, { warm: .1 }), k: 1 }],
        { y: lerp(-300, 1000, u), zoom: lerp(1.0, 1.05, u) });
      s += pop(`<g filter="url(#ds)">${A('PITRU LOK KI RAAH', 540, 380, 96)}${A('IN TRADITION', 540, 460, 50, '#ffffff')}</g>`, t, T.path + .3, 540, 400);
    }
  } else if (t < T.b4) {
    // S3: the elders' photos warm up one by one on SEHAT, DHAN, LAMBI UMAR (lateral glide)
    const u = (t - T.b3) / (T.b4 - T.b3);
    const ph = [seg(t, T.w1 - .1, T.w1 + .5), seg(t, T.w2 - .1, T.w2 + .5), seg(t, T.w3 - .1, T.w3 + .5)];
    s += shoot([{ svg: skyBands(), k: .3 }, { svg: courtyard(t, { warm: .15 + .5 * Math.max(...ph), photos: ph }), k: 1 },
      { svg: dust(t, { n: 40, col: '#ffe6b0', op: .4 }), k: 1.3 }],
      { x: lerp(240, 720, 1 - (1 - u) * (1 - u)), y: lerp(940, 880, u), zoom: lerp(1.45, 1.6, u) });
    s += pop(`<g filter="url(#ds)">${A('MARKANDEYA PURANA', 540, 340, 66, '#ffffff')}</g>`, t, T.b3 + .2, 540, 310);
    const words = [['SEHAT', T.w1], ['DHAN', T.w2], ['LAMBI UMAR', T.w3]];
    s += words.map(([w, tw], i) => pop(`<g filter="url(#ds)">${A(w, 540, 1180 + i * 105, 96)}</g>`, t, tw, 540, 1150 + i * 105)).join('');
  } else if (t < T.b5) {
    // S4: Mangal red card flips in (Bhaumvati), then KARZ · GHAR KI KALAH and the door swings open with warm light
    const red = seg(t, T.b4 + .2, T.b4 + .6) * (1 - seg(t, T.kalah + .8, T.kalah + 1.8));
    const door = seg(t, T.kalah + .05, T.kalah + 1.4);
    s += shoot([{ svg: skyBands(), k: .3 }, { svg: courtyard(t, { warm: .35 + .4 * door, photos: [1, 1, 1], door, red }), k: 1 }],
      { x: lerp(lerp(420, 300, (t - T.b4) / (T.kalah - T.b4)), -110, ease(seg(t, T.kalah - .3, T.kalah + 1.0))), y: lerp(980, 1040, (t - T.b4) / (T.b5 - T.b4)), zoom: lerp(1.2, 1.55, (t - T.b4) / (T.b5 - T.b4)) });
    const flip = seg(t, T.b4, T.b4 + .38), fx = Math.max(.02, Math.abs(Math.cos((1 - flip) * Math.PI / 2)));
    if (flip > 0) s += `<g transform="translate(540 520) scale(${f(fx)} 1) translate(-540 -520)" filter="url(#ds)"><rect x="170" y="330" width="740" height="330" rx="22" fill="#b3121a" stroke="#ffcf6a" stroke-width="6"/>${A('MANGALWAR', 540, 450, 96, '#fff3d0')}${A('= BHAUMVATI AMAVASYA', 540, 590, 76, 'url(#gold)', 1, 680)}</g>`;
    s += pop(`<g filter="url(#ds)">${A('KARZ · GHAR KI KALAH', 540, 1320, 84, '#ffffff')}${A('KHAAS DIN', 540, 1420, 70)}</g>`, t, T.kalah, 540, 1360);
  } else if (t < T.b6) {
    // S5: the one upaay. A hand sets a lit diya on the step facing south; compass settles on S; steps build left to right
    const u = (t - T.b5) / (T.b6 - T.b5);
    const ph = 1;
    const wideU = seg(t, T.b6 - 2.2, T.b6);
    const scene = courtyard(t, { warm: .55 + .35 * seg(t, T.b5 + 1.4, T.b5 + 3), photos: [ph, ph, ph], rangoli: false }) + handWithDiya(t, T.b5 + .1, 520, 1480, 1.2);
    s += shoot([{ svg: skyBands() + stars(t, 100, 21), k: .3 }, { svg: scene, k: 1 }, { svg: embers(t, { n: 18, x0: 520, x1: 700, y0: 1380, rise: 90, seed: 9, size: .6, t0: T.b5 + 1.4 }), k: 1 }],
      { x: lerp(620, 540, wideU), y: lerp(1360, 1080, wideU), zoom: lerp(lerp(2.0, 1.75, u), 1.15, ease(wideU)) });
    s += compass(190, 760, 100, t, T.b5 + 1.0, seg(t, T.b5 + .8, T.b5 + 1.2) * (1 - seg(t, T.b6 - 1.6, T.b6 - 1.2)));
    // a 2-row strip: SHAAM · DAKSHIN · 1 DIYA / NAAM · SHUKRIYA
    const rows = [[['SHAAM', 260], ['DAKSHIN', 540], ['1 DIYA', 820]], [['NAAM', 380], ['SHUKRIYA', 680]]];
    s += `<rect x="60" y="360" width="960" height="240" rx="26" fill="#0b0614" opacity="${f(.62 * seg(t, T.b5 + .5, T.b5 + .8))}"/>`;
    let k = 0; rows.forEach((r, ri) => r.forEach(([w, x]) => { const t0 = T.b5 + .6 + (k++) * 1.0; s += pop(`<g filter="url(#ds)">${A(w, x, 450 + ri * 112, ri ? 92 : 78, ri && w === 'SHUKRIYA' ? '#fff3d0' : 'url(#gold)', 1, 320)}</g>`, t, t0, x, 420 + ri * 112); }));
  } else {
    // S6: wide aangan, Krishna small on a far hill above the wall (left); the step diyas catch one by one; slow push; then a dip into frame 0
    const u = (t - T.b6) / (T.loop - T.b6);
    if (t < T.END - .32) {
      const far = skyBands() + stars(t, 160, 31) + `<g opacity="${f(.6 + .4 * seg(t, T.b6, T.b6 + 3))}">${stars(t + 7, 60, 44)}</g>` + newMoon(640, 330, 80, t, .8)
        + hills(500, ['#1c1748', '#141036', '#0e0c28']) + `<ellipse cx="262" cy="482" rx="44" ry="6" fill="#000" opacity=".5"/>` + krishna('1_full', 260, 490, 160);
      let row = ''; [[220, 0], [380, .5], [700, 1.0], [860, 1.5]].forEach(([x, d], i) => { const lit = seg(t, T.b6 + .4 + d, T.b6 + .7 + d); row += diya(x, 1470, .55, t, lit, 20 + i); });
      const scene = courtyard(t, { warm: .8 + .2 * seg(t, T.b6, T.b6 + 2), photos: [1, 1, 1], door: 1 }) + diya(520, 1480, 1.2, t, 1, 2) + row;
      s += shoot([{ svg: far, k: .35 }, { svg: scene, k: 1 }, { svg: embers(t, { n: 30, x0: 0, x1: 1080, y0: 1700, rise: 80, seed: 12, size: .7 }), k: 1.2 }],
        { x: lerp(540, 590, u), y: lerp(860, 930, u), zoom: lerp(1.0, 1.14, u) });
      const ec = seg(t, T.endCard, T.endCard + .4) * (1 - seg(t, T.loop - .2, T.loop + .1));
      if (ec > 0) s += `<rect y="1050" width="1080" height="460" fill="#05030a" opacity="${f(.55 * ec)}" filter="url(#dof12)"/><g filter="url(#ds)" opacity="${f(ec)}">${A('HAR TYOHAAR KA RAHASYA', 540, 1200, 84)}<g transform="rotate(-2 540 1320)">${redBox('FOLLOW TAROT TALK BY SAKSHI', 540, 1340, 70)}</g>${A('JINHE DADA-DADI YAAD AATE HAIN, UNHE BHEJIYE', 540, 1440, 44, '#ffffff', 1, 780)}</g>`;
      const dip = seg(t, T.END - .7, T.END - .32); if (dip > 0) s += `<rect width="1080" height="1920" fill="#07060f" opacity="${f(dip)}"/>`;
    } else {
      // the last frames ARE the opening shot (same diya, same place); the hook text fades in so the loop is seamless
      const t0 = 0.0;
      s += shoot([{ svg: skyBands() + stars(t0, 120, 5), k: .3 }, { svg: `<rect x="-600" y="1180" width="2280" height="1400" fill="#140f24"/><rect x="-600" y="1180" width="2280" height="10" fill="#3a2a40"/>`, k: .8 },
        { svg: `<ellipse cx="640" cy="1080" rx="620" ry="520" fill="#ffb24a" opacity=".28" filter="url(#soft60)"/>` + diya(270, 1320, 3.8, t0, 1, 0), k: 1 }], { zoom: 1.04, y: 960 });
      s += `<g style="mix-blend-mode:screen">${flare(642, 1060, 1.5 * .3)}</g>` + `<rect width="1080" height="1920" fill="#ffd27a" opacity="${f(.35 * .3)}"/>`;
      s += `<rect width="1080" height="1920" fill="#07060f" opacity="${f(1 - seg(t, T.END - .32, T.END - .12))}"/>`;
    }
  }
  // hook text: frame 0 to the end of shot 1 (top safe area, matches the first spoken words)
  if (hookO > 0) s += `<g opacity="${f(hookO)}" transform="rotate(-3 540 390)" filter="url(#ds)">${A('8 DEC KI AMAVASYA', 540, 360, 104)}${redBox('KRISHNA KA MAHINA', 540, 490, 76)}</g>`;
  // SAVE + SHARE sticker (top right, below the 220 px band, above y 900)
  const st = seg(t, T.b4 + .6, T.b4 + .9) * (1 - seg(t, T.loop - .1, T.loop + .2));
  if (st > 0) s += `<g opacity="${f(st)}" transform="rotate(4 826 275)"><rect x="676" y="236" width="300" height="78" rx="39" fill="#ffffff"/><text x="826" y="292" text-anchor="middle" font-family="Anton" font-size="46" fill="#d4141c" letter-spacing="1">SAVE + SHARE</text></g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="1920" viewBox="0 0 1080 1920">${X.fxDefs(t)}${defs()}${s}${X.post(t)}</svg>`;
}
module.exports = { frame, DUR: T.END };
