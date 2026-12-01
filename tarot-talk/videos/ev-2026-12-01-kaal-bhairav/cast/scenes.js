// Backgrounds for the Kaal Bhairav reel, pure code, 1080x1920, same ink style as the characters.
// Each scene returns layers { back, mid, front } so the camera can move them at different speeds (parallax).
const { INK, ribbon, ink, f1 } = require('./helpers');
let S = 7; const rnd = () => (S = (S * 16807) % 2147483647) / 2147483647;

function sceneDefs() {
  return `<defs>
  <linearGradient id="spaceG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05040f"/><stop offset=".5" stop-color="#14103a"/><stop offset="1" stop-color="#2a1848"/></linearGradient>
  <radialGradient id="nebA" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff9a4a" stop-opacity=".55"/><stop offset=".5" stop-color="#b0408a" stop-opacity=".25"/><stop offset="1" stop-color="#1a0f3a" stop-opacity="0"/></radialGradient>
  <radialGradient id="nebB" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#5a7cff" stop-opacity=".45"/><stop offset="1" stop-color="#1a0f3a" stop-opacity="0"/></radialGradient>
  <linearGradient id="pillarG" x1="0" x2="1"><stop offset="0" stop-color="#fff2c4" stop-opacity="0"/><stop offset=".35" stop-color="#ffd27a" stop-opacity=".8"/><stop offset=".5" stop-color="#fffdf2"/><stop offset=".65" stop-color="#ffd27a" stop-opacity=".8"/><stop offset="1" stop-color="#fff2c4" stop-opacity="0"/></linearGradient>
  <linearGradient id="meruG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe08a"/><stop offset=".5" stop-color="#e0a23e"/><stop offset="1" stop-color="#7a4a1e"/></linearGradient>
  <linearGradient id="cloudG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4d6ff"/><stop offset="1" stop-color="#8a6ab8"/></linearGradient>
  <linearGradient id="kSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1230"/><stop offset=".55" stop-color="#1c2a52"/><stop offset="1" stop-color="#3a3a5e"/></linearGradient>
  <linearGradient id="river" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3a64"/><stop offset="1" stop-color="#0f1630"/></linearGradient>
  <linearGradient id="stone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a6a52"/><stop offset="1" stop-color="#4a3428"/></linearGradient>
  <radialGradient id="diyaG"><stop offset="0" stop-color="#fff3b0"/><stop offset=".4" stop-color="#ffb347" stop-opacity=".8"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
  <radialGradient id="moonG"><stop offset="0" stop-color="#fff8e0"/><stop offset=".6" stop-color="#f4e7c0" stop-opacity=".5"/><stop offset="1" stop-color="#f4e7c0" stop-opacity="0"/></radialGradient>
  <linearGradient id="rayG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe6a8" stop-opacity="0"/><stop offset=".4" stop-color="#ffe6a8" stop-opacity=".22"/><stop offset="1" stop-color="#ffe6a8" stop-opacity="0"/></linearGradient>
  <radialGradient id="bloomG"><stop offset="0" stop-color="#fffbe8"/><stop offset=".3" stop-color="#ffd27a" stop-opacity=".7"/><stop offset="1" stop-color="#ff9a4a" stop-opacity="0"/></radialGradient>
  <linearGradient id="cloudTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe4c4"/><stop offset=".25" stop-color="#c9a6e0"/><stop offset="1" stop-color="#3a2860" stop-opacity="0"/></linearGradient>
  <linearGradient id="hazeG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1848" stop-opacity="0"/><stop offset="1" stop-color="#2a1848" stop-opacity=".95"/></linearGradient>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8c4e8" stop-opacity="0"/><stop offset=".5" stop-color="#b8c4e8" stop-opacity=".42"/><stop offset="1" stop-color="#b8c4e8" stop-opacity="0"/></linearGradient>
  <radialGradient id="pyreG"><stop offset="0" stop-color="#fff0a0"/><stop offset=".3" stop-color="#ff8a2a" stop-opacity=".85"/><stop offset="1" stop-color="#ff4a1a" stop-opacity="0"/></radialGradient>
  <filter id="rimTop" x="-10%" y="-10%" width="120%" height="120%"><feOffset in="SourceAlpha" dy="7" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="e"/><feGaussianBlur in="e" stdDeviation="2.5" result="eb"/><feFlood flood-color="#ffd890"/><feComposite in2="eb" operator="in"/></filter>
  <filter id="rimLeft" x="-10%" y="-10%" width="120%" height="120%"><feOffset in="SourceAlpha" dx="7" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="e"/><feGaussianBlur in="e" stdDeviation="2.5" result="eb"/><feFlood flood-color="#ffb35a"/><feComposite in2="eb" operator="in"/></filter>
  <filter id="rimRight" x="-10%" y="-10%" width="120%" height="120%"><feOffset in="SourceAlpha" dx="-7" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="e"/><feGaussianBlur in="e" stdDeviation="2.5" result="eb"/><feFlood flood-color="#bcd0ff"/><feComposite in2="eb" operator="in"/></filter>
  <filter id="b4"><feGaussianBlur stdDeviation="4"/></filter><filter id="b10"><feGaussianBlur stdDeviation="10"/></filter><filter id="b30"><feGaussianBlur stdDeviation="30"/></filter><filter id="b60"><feGaussianBlur stdDeviation="60"/></filter><filter id="soft15"><feGaussianBlur stdDeviation="1.5"/></filter>
  </defs>`;
}

// ---------- Scene 1: the cosmic void at Mount Meru ----------
function meru(o = {}) {
  S = 7; let back = '', mid = '', front = '';
  back += `<rect width="1080" height="1920" fill="url(#spaceG)"/>`;
  back += `<ellipse cx="260" cy="420" rx="520" ry="360" fill="url(#nebA)" filter="url(#b30)"/><ellipse cx="860" cy="760" rx="460" ry="420" fill="url(#nebB)" filter="url(#b30)"/><ellipse cx="620" cy="260" rx="380" ry="220" fill="url(#nebA)" opacity=".6" filter="url(#b30)"/>`;
  for (let i = 0; i < 300; i++) { const r = rnd() < .92 ? .8 + rnd() * 1.6 : 2.4 + rnd() * 2; back += `<circle cx="${f1(rnd() * 1080)}" cy="${f1(rnd() * 1300)}" r="${f1(r)}" fill="${rnd() > .7 ? '#ffd890' : '#e8e4ff'}" opacity="${f1(.35 + rnd() * .65)}"/>`; }
  for (let i = 0; i < 9; i++) { const x = rnd() * 1080, y = rnd() * 1100, L = 10 + rnd() * 14; back += `<path d="M${f1(x - L)},${f1(y)} L${f1(x + L)},${f1(y)} M${f1(x)},${f1(y - L)} L${f1(x)},${f1(y + L)}" stroke="#fff" stroke-width="1.6" opacity=".7"/>`; }
  // god-rays fanning down from the pillar, and the pillar itself with a blazing core
  for (let i = -5; i <= 5; i++) { if (!i) continue; const a = i * 7; back += `<path d="M540,0 L${540 + Math.tan(a * Math.PI / 180) * 1900 - 60},1900 L${540 + Math.tan(a * Math.PI / 180) * 1900 + 60},1900 Z" fill="url(#rayG)" opacity="${f1(.5 - Math.abs(i) * .06)}"/>`; }
  back += `<rect x="400" y="0" width="280" height="1600" fill="url(#pillarG)" filter="url(#b30)" opacity=".8"/><rect x="500" y="0" width="80" height="1590" fill="url(#pillarG)" filter="url(#b10)"/><rect x="528" y="0" width="24" height="1580" fill="#fffdf2" filter="url(#b4)"/>`;
  // Mount Meru: three ranges of golden ridges, each further one paler and hazier; the summit stands in the pillar of light
  const range = (base, peaks, fill, stroke, op) => { let d = `M-40,${base}`; peaks.forEach(([x, y]) => d += ` L${x},${y}`); d += ` L1120,${base} Z`; return `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="3" stroke-linejoin="round" opacity="${op}"/>`; };
  mid += range(1760, [[60, 1120], [160, 1040], [260, 1080], [380, 900], [460, 960], [540, 930], [620, 960], [700, 900], [820, 1060], [940, 1000], [1060, 1120]], '#6e5a76', '#4a3a58', 1);
  mid += range(1760, [[0, 1260], [120, 1180], [240, 1220], [360, 1100], [470, 1140], [540, 980], [610, 1130], [720, 1090], [860, 1200], [980, 1160], [1080, 1240]], '#8a6450', '#4a3428', 1);
  // ridge lines and the golden rim light on the summit faces
  mid += `<rect y="1000" width="1080" height="620" fill="url(#hazeG)" filter="url(#b30)"/>`;
  // the central peak of Meru: opaque, towering to about 60% of the frame, ridged, lit gold on the faces turned to the pillar
  mid += `<path d="M140,1760 L180,1560 L330,1200 L380,1230 L470,900 L500,920 L540,760 L580,920 L610,900 L700,1230 L750,1200 L900,1560 L940,1760 Z" fill="url(#meruG)" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  mid += `<path d="M540,760 L520,960 L470,1160 L420,1400 M540,760 L560,980 L620,1180 L680,1420 M470,900 L430,1080 M610,900 L650,1080 M330,1200 L300,1380 M750,1200 L790,1380" fill="none" stroke="#8a5a24" stroke-width="3" opacity=".7"/>`;
  mid += `<path d="M540,760 L500,920 L470,900 L380,1230 L330,1200 L180,1560 L420,1560 L470,1160 L520,960 Z" fill="#6a3e18" opacity=".55"/>`;
  mid += `<path d="M540,760 L580,920 L610,900 L700,1230 L750,1200 L900,1560 L700,1560 L620,1180 L560,980 Z" fill="#fff2b8" opacity=".35"/>`;
  mid += `<path d="M540,760 L566,822 L574,850 L560,844 L552,862 L540,846 L528,868 L516,846 L504,852 L512,826 Z" fill="#fffbe8" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`;
  mid += `<rect y="1300" width="1080" height="420" fill="url(#hazeG)" opacity=".8" filter="url(#b30)"/>`;
  // volumetric cloud sea: stacked soft banks, warm-lit tops, fading down into the void; a bloom where the pillar meets it
  const bank = (y, k, op) => { let s2 = ''; for (let i = 0; i < 9; i++) { const cx = -60 + i * 150 + rnd() * 60, rx = (120 + rnd() * 90) * k, ry = (60 + rnd() * 40) * k; s2 += `<ellipse cx="${f1(cx)}" cy="${f1(y + rnd() * 30)}" rx="${f1(rx)}" ry="${f1(ry)}" fill="url(#cloudTop)" opacity="${op}"/>`; } return `<g filter="url(#b10)">${s2}</g>`; };
  front += bank(1560, 1, .85) + bank(1660, 1.2, .95) + bank(1780, 1.4, 1) + bank(1880, 1.6, 1) + bank(1980, 1.8, 1) + bank(2100, 2.0, 1) + bank(2230, 2.2, 1) + bank(2360, 2.4, 1);
  front += `<ellipse cx="540" cy="1600" rx="260" ry="90" fill="url(#bloomG)" filter="url(#b30)" opacity=".9"/>`;
  return { back, mid, front };
}

// ---------- Scene 2: Kashi ghats at night ----------
function kashi(o = {}) {
  S = 21; let back = '', mid = '', front = '';
  back += `<rect x="-700" y="-400" width="2480" height="2800" fill="url(#kSky)"/>`;
  for (let i = 0; i < 120; i++) back += `<circle cx="${f1(rnd() * 1080)}" cy="${f1(rnd() * 640)}" r="${f1(.7 + rnd() * 1.4)}" fill="#e8e4ff" opacity="${f1(.3 + rnd() * .5)}"/>`;
  back += `<circle cx="820" cy="260" r="190" fill="url(#moonG)"/><circle cx="820" cy="260" r="58" fill="#fff6dc" stroke="${INK}" stroke-width="3"/><circle cx="800" cy="250" r="10" fill="#e8dcb8" opacity=".7"/><circle cx="836" cy="276" r="7" fill="#e8dcb8" opacity=".7"/>`;
  // ---- the ghat skyline: havelis with jharokha balconies, carved stepped shikharas with amalakas, rooftop chhatris
  const base = 900; let sky = '';
  const haveli = (x, w, h, tone) => {
    let o2 = `<path d="M${x},${base} L${x},${base - h} L${x + w},${base - h} L${x + w},${base} Z" fill="${tone}" stroke="${INK}" stroke-width="3.5"/>`;
    o2 += `<path d="M${x - 6},${base - h} L${x + w + 6},${base - h} L${x + w + 6},${base - h - 10} L${x - 6},${base - h - 10} Z" fill="#4a3e5e" stroke="${INK}" stroke-width="2.5"/>`;
    const rows = Math.floor((h - 40) / 70);
    for (let r = 0; r < rows; r++) { const yy = base - h + 30 + r * 70; const n = Math.max(1, Math.floor(w / 60));
      for (let c = 0; c < n; c++) { const xx = x + (w / n) * (c + .5), lit = rnd() > .45;
        // jharokha: a projecting balcony with an arched opening and a little canopy
        o2 += `<path d="M${xx - 18},${yy + 46} L${xx - 18},${yy + 16} C${xx - 18},${yy} ${xx + 18},${yy} ${xx + 18},${yy + 16} L${xx + 18},${yy + 46} Z" fill="${lit ? '#ffb347' : '#2a2440'}" stroke="${INK}" stroke-width="2"/>`;
        o2 += `<path d="M${xx - 24},${yy + 46} L${xx + 24},${yy + 46} L${xx + 20},${yy + 54} L${xx - 20},${yy + 54} Z" fill="#5a4c70" stroke="${INK}" stroke-width="1.8"/>`;
        o2 += `<path d="M${xx - 22},${yy + 2} C${xx - 10},${yy - 12} ${xx + 10},${yy - 12} ${xx + 22},${yy + 2}" fill="none" stroke="#5a4c70" stroke-width="3"/>`;
        if (lit) o2 += `<circle cx="${xx}" cy="${yy + 30}" r="26" fill="#ffb347" opacity=".18" filter="url(#b10)"/>`; } }
    return o2; };
  const chhatri = (x, y, k) => `<path d="M${x - 30 * k},${y} L${x - 30 * k},${y - 40 * k} M${x + 30 * k},${y} L${x + 30 * k},${y - 40 * k}" stroke="#4a3e5e" stroke-width="${5 * k}"/><path d="M${x - 40 * k},${y - 40 * k} C${x - 36 * k},${y - 80 * k} ${x + 36 * k},${y - 80 * k} ${x + 40 * k},${y - 40 * k} Z" fill="#3a3050" stroke="${INK}" stroke-width="2.5"/><circle cx="${x}" cy="${y - 80 * k}" r="${5 * k}" fill="#d9a12a"/>`;
  const shikhara = (x, w, h) => {
    let o2 = `<path d="M${x - w},${base} L${x - w},${base - 60} L${x + w},${base - 60} L${x + w},${base} Z" fill="#3a2e4e" stroke="${INK}" stroke-width="3.5"/>`;
    const d = `M${x - w},${base - 60} C${x - w},${base - 60 - h * .5} ${x - w * .5},${base - 60 - h * .92} ${x},${base - 60 - h} C${x + w * .5},${base - 60 - h * .92} ${x + w},${base - 60 - h * .5} ${x + w},${base - 60} Z`;
    o2 += `<path d="${d}" fill="#3a2e4e" stroke="${INK}" stroke-width="3.5"/>`;
    // stepped courses (bhumi bands) and a central rib, smaller miniature spires (urushringas) on the shoulders
    for (let k2 = 1; k2 < 7; k2++) { const yy = base - 60 - h * k2 / 7, ww = w * Math.sqrt(1 - k2 / 7.5); o2 += `<path d="M${f1(x - ww)},${f1(yy)} L${f1(x + ww)},${f1(yy)}" stroke="#5a4c70" stroke-width="3"/>`; }
    o2 += `<path d="M${x},${base - 60} L${x},${base - 60 - h}" stroke="#5a4c70" stroke-width="4"/>`;
    [-1, 1].forEach(sd => o2 += `<path d="M${x + sd * w * .95},${base - 60} C${x + sd * w * .95},${base - 60 - h * .3} ${x + sd * w * .7},${base - 60 - h * .45} ${x + sd * w * .6},${base - 60 - h * .5} C${x + sd * w * .5},${base - 60 - h * .4} ${x + sd * w * .5},${base - 60 - h * .2} ${x + sd * w * .5},${base - 60} Z" fill="#433656" stroke="${INK}" stroke-width="2.5"/>`);
    // amalaka (ribbed stone disc), kalasha, flag
    const top = base - 60 - h; o2 += `<ellipse cx="${x}" cy="${top - 6}" rx="${w * .22}" ry="9" fill="#5a4c70" stroke="${INK}" stroke-width="2.5"/><path d="M${x - 6},${top - 14} C${x - 10},${top - 30} ${x + 10},${top - 30} ${x + 6},${top - 14} Z" fill="#d9a12a" stroke="${INK}" stroke-width="2"/>`;
    o2 += `<path d="M${x},${top - 28} L${x},${top - 78} L${x + 40},${top - 66} L${x},${top - 54}" fill="#e0602a" stroke="${INK}" stroke-width="2"/>`;
    return o2; };
  sky += haveli(-470, 170, 280, '#2e2742') + haveli(-300, 150, 340, '#342c4a') + haveli(-150, 150, 250, '#2e2742') + haveli(1080, 160, 290, '#342c4a') + haveli(1240, 150, 350, '#2e2742') + haveli(1390, 180, 260, '#342c4a') + haveli(0, 150, 300, '#2e2742') + haveli(140, 130, 220, '#342c4a') + haveli(640, 140, 320, '#2e2742') + haveli(770, 130, 240, '#342c4a') + haveli(890, 190, 340, '#2e2742');
  sky += chhatri(70, base - 310, 1) + chhatri(960, base - 350, 1.1) + chhatri(700, base - 330, .9);
  sky += shikhara(400, 120, 420) + shikhara(560, 80, 300) + shikhara(270, 66, 240);
  // the cremation ghat (Manikarnika) at the far left: pyre glow, under-lit walls, thick rising smoke
  sky += `<ellipse cx="190" cy="${base - 20}" rx="320" ry="240" fill="url(#pyreG)" opacity=".75" filter="url(#b30)"/><ellipse cx="190" cy="${base + 90}" rx="300" ry="90" fill="#ff8a2a" opacity=".35" filter="url(#b30)"/>`;
  [[110, 908, 1.6], [210, 912, 1.9], [300, 908, 1.5]].forEach(([x, y, k]) => sky += `<path d="M${x - 24 * k},${y} L${x + 24 * k},${y} L${x + 18 * k},${y - 14 * k} L${x - 18 * k},${y - 14 * k} Z" fill="#3a2418" stroke="${INK}" stroke-width="2"/><path d="M${x - 14 * k},${y - 14 * k} C${x - 16 * k},${y - 40 * k} ${x},${y - 58 * k} ${x + 4 * k},${y - 74 * k} C${x + 8 * k},${y - 52 * k} ${x + 18 * k},${y - 38 * k} ${x + 14 * k},${y - 14 * k} Z" fill="#ffb347" opacity=".95"/><path d="M${x - 6 * k},${y - 14 * k} C${x - 6 * k},${y - 30 * k} ${x},${y - 40 * k} ${x + 2 * k},${y - 48 * k} C${x + 4 * k},${y - 34 * k} ${x + 8 * k},${y - 24 * k} ${x + 6 * k},${y - 14 * k} Z" fill="#fff0a0"/>`);
  for (let i = 0; i < 8; i++) sky += `<path d="${ribbon([[150 + i * 18, 870], [130 + i * 24, 700], [190 + i * 16, 520], [140 + i * 28, 300]], [50, 90, 130, 170])}" fill="#6a6a88" opacity=".16" filter="url(#b10)"/>`;
  // ---- the ghat steps: many shallow treads with lit risers, big bamboo umbrellas, a row of diyas along the edge
  let steps = '';
  for (let i = 0; i < 9; i++) { const y = base + i * 22; steps += `<path d="M-700,${y} L1780,${y} L1780,${y + 22} L-700,${y + 22} Z" fill="#7a5a44" stroke="${INK}" stroke-width="2"/><path d="M0,${y + 8} L1080,${y + 8} L1080,${y + 22} L0,${y + 22} Z" fill="#4a3428" opacity=".7"/><path d="M0,${y + 1} L1080,${y + 1}" stroke="#c09a72" stroke-width="2" opacity=".6"/>`; }
  steps += `<ellipse cx="200" cy="${base + 100}" rx="260" ry="110" fill="#ff8a2a" opacity=".28" filter="url(#b30)"/><ellipse cx="640" cy="${base + 190}" rx="520" ry="40" fill="#ffb347" opacity=".22" filter="url(#b10)"/>`;
  const umbrella = (x, y, k) => { let u = `<path d="M${x},${y} L${x},${y - 90 * k}" stroke="#5a3a24" stroke-width="${6 * k}"/><path d="M${x - 80 * k},${y - 80 * k} C${x - 70 * k},${y - 130 * k} ${x + 70 * k},${y - 130 * k} ${x + 80 * k},${y - 80 * k} Z" fill="#c8843a" stroke="${INK}" stroke-width="3"/>`; for (let r = -3; r <= 3; r++) u += `<path d="M${x},${y - 120 * k} L${x + r * 26 * k},${y - 84 * k}" stroke="#8a5a2a" stroke-width="2"/>`; return u; };
  steps += umbrella(300, base + 60, 1) + umbrella(640, base + 50, .9) + umbrella(900, base + 70, 1.05);
  for (let i = 0; i < 22; i++) { const x = 220 + i * 40 + rnd() * 10, y = base + 196; steps += `<circle cx="${f1(x)}" cy="${y - 8}" r="18" fill="url(#diyaG)"/><path d="M${f1(x - 6)},${y} l12,0 l-2,4 l-8,0 z" fill="#b8763a"/><path d="M${f1(x)},${y - 2} c-3,-6 0,-11 0,-13 c2,4 3,8 0,13z" fill="#ffd25a"/>`; }
  mid += sky + steps;
  // ---- the Ganga: dark water, a long broken moon path, diya streaks, mist, several boats at depth
  mid += `<rect x="-700" y="1098" width="2480" height="1500" fill="url(#river)"/>`;
  for (let i = 0; i < 40; i++) { const y = 1110 + i * 18, w = 20 + rnd() * 70 * (1 + i / 30); mid += `<path d="M${f1(820 - w + rnd() * 30)},${y} L${f1(820 + w - rnd() * 30)},${y}" stroke="#f4e7c0" stroke-width="${f1(2 + rnd() * 3)}" opacity="${f1(.18 + rnd() * .35)}"/>`; }
  for (let i = 0; i < 22; i++) { const x = 230 + i * 38; for (let j = 0; j < 3; j++) mid += `<path d="M${f1(x - 8 + rnd() * 4)},${1112 + j * 12} l${f1(10 + rnd() * 8)},0" stroke="#ffb347" stroke-width="3" opacity="${f1(.45 - j * .12)}"/>`; }
  for (let i = 0; i < 16; i++) { const x = 40 + rnd() * 1000, y = 1180 + rnd() * 560, k = .5 + (y - 1160) / 800; mid += `<circle cx="${f1(x)}" cy="${f1(y - 6 * k)}" r="${f1(26 * k)}" fill="url(#diyaG)"/><path d="M${f1(x - 10 * k)},${f1(y + 12 * k)} l${f1(20 * k)},0 M${f1(x - 6 * k)},${f1(y + 22 * k)} l${f1(12 * k)},0 M${f1(x - 4 * k)},${f1(y + 32 * k)} l${f1(8 * k)},0" stroke="#ffb347" stroke-width="${f1(3 * k)}" opacity=".45"/><path d="M${f1(x - 12 * k)},${f1(y)} C${f1(x - 8 * k)},${f1(y + 8 * k)} ${f1(x + 8 * k)},${f1(y + 8 * k)} ${f1(x + 12 * k)},${f1(y)} Z" fill="#b8763a" stroke="${INK}" stroke-width="2"/><path d="M${f1(x)},${f1(y - 2 * k)} C${f1(x - 4 * k)},${f1(y - 10 * k)} ${f1(x)},${f1(y - 16 * k)} ${f1(x)},${f1(y - 18 * k)} C${f1(x + 2 * k)},${f1(y - 14 * k)} ${f1(x + 4 * k)},${f1(y - 8 * k)} ${f1(x)},${f1(y - 2 * k)} Z" fill="#ffd25a"/>`; }
  const boat = (x, y, k) => `<path d="M${x - 180 * k},${y} C${x - 100 * k},${y + 40 * k} ${x + 100 * k},${y + 40 * k} ${x + 180 * k},${y} L${x + 160 * k},${y + 30 * k} C${x + 80 * k},${y + 56 * k} ${x - 80 * k},${y + 56 * k} ${x - 160 * k},${y + 30 * k} Z" fill="#4a3020" stroke="${INK}" stroke-width="${f1(3.5 * k)}"/><path d="M${x - 130 * k},${y + 8 * k} L${x + 130 * k},${y + 8 * k}" stroke="#8a5a34" stroke-width="${f1(4 * k)}"/><path d="M${x - 180 * k},${y + 50 * k} L${x + 180 * k},${y + 50 * k}" stroke="#0f1630" stroke-width="${f1(10 * k)}" opacity=".5"/>`;
  mid += boat(260, 1180, .55) + boat(560, 1160, .45) + boat(220, 1330, .9);
  mid += `<rect y="1110" width="1080" height="160" fill="url(#mistG)"/><rect y="1360" width="1080" height="200" fill="url(#mistG)" opacity=".7"/>`;
  // ---- foreground: the near ghat platform where the characters stand, warm-lit by diyas
  front += `<path d="M-700,1500 L1780,1500 L1780,2700 L-700,2700 Z" fill="url(#stone)" stroke="${INK}" stroke-width="5"/>`;
  for (let i = 0; i < 18; i++) front += `<path d="M-700,${1560 + i * 64} L1780,${1560 + i * 64}" stroke="#3a281e" stroke-width="2.5" opacity=".7"/>`;
  for (let r = 0; r < 18; r++) for (let c = -4; c < 10; c++) { const x = (r % 2 ? 90 : 0) + c * 180 + 40, y = 1500 + r * 64; front += `<path d="M${x},${y + 8} L${x - 4},${y + 56}" stroke="#3a281e" stroke-width="2" opacity=".35"/>`; }
  front += `<path d="M-700,1500 L1780,1500" stroke="#b08a66" stroke-width="4" opacity=".6"/>`;
  [[180, 1512], [930, 1516], [560, 1514]].forEach(([x, y]) => front += `<circle cx="${x}" cy="${y - 12}" r="80" fill="url(#diyaG)"/><ellipse cx="${x}" cy="${y + 40}" rx="160" ry="40" fill="#ffb347" opacity=".12" filter="url(#b10)"/><path d="M${x - 22},${y} C${x - 16},${y + 14} ${x + 16},${y + 14} ${x + 22},${y} Z" fill="#b8763a" stroke="${INK}" stroke-width="3"/><path d="M${x},${y - 4} C${x - 8},${y - 18} ${x},${y - 30} ${x},${y - 34} C${x + 4},${y - 26} ${x + 8},${y - 16} ${x},${y - 4} Z" fill="#ffd25a"/>`);
  return { back, mid, front };
}
module.exports = { sceneDefs, meru, kashi };
