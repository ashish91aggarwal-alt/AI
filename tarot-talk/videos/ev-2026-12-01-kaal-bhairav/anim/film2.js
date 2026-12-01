// Film part 2 (22.0 - 54.5 s), timed to Pavan take B:
// L5 21.98-28.78 the skull sticks; wandering | L6 29.73-35.70 Kashi, the skull falls, Kapal Mochan
// L7 36.69-43.28 Kotwal of Kashi | L8 44.37-53.60 feed a dog, drop one ego; link in bio
const { sceneDefs, kashi } = require('../scenes');
const B = require('../bhairav6'), { dog } = require('../dog');
const { hand2d } = require('../hands2d');
const X = require('./fx');
const { f, seg, lerp, ease, hash, noise, shoot, shake, embers, dust, shockwave, flare, godRays, bloom, title } = X;
const { ribbon, ink, INK, cel } = require('../helpers');
const { liveBhairav, blinkAt } = require('./live');
const Wk = require('./walkers');
const inner = svg => svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '');
const K = kashi();

function bhairav(t, o = {}) {
  const p = B.pose(); p.t = t;
  const br = Math.sin(t * Math.PI / 1.6) * 6;
  ['uL', 'uR', 'lL'].forEach(k => { p[k] = p[k].map((q, i) => i === 0 ? q : [q[0], q[1] - br * (i === 1 ? .6 : 1)]); });
  p.lRAng = 4 + (o.wrist || 0);
  p.blink = o.blink ?? blinkAt(t); p.look = o.look || 0; p.expr = o.expr || 'stern'; if (o.tilt != null) p.tilt = o.tilt;
  if (o.pose) o.pose(p);
  liveBhairav(p, t, o.energy || 0);
  return { svg: inner(B.build(p, { noBg: true, noKapala: !!o.noKapala })), p };
}
// particles converging into a point (the skull forming on the palm)
function converge(t, t0, dur, cx, cy, n = 70, seed = 3) {
  const u = (t - t0) / dur; if (u < 0 || u > 1.2) return ''; let s = '';
  for (let i = 0; i < n; i++) { const a = hash(i + seed) * 6.283, r0 = 300 + hash(i * 3) * 500, k = ease(Math.min(1, u * (0.8 + hash(i * 5) * .4))), r = r0 * (1 - k), sw = (1 - k) * 2; const x = cx + Math.cos(a + sw) * r, y = cy + Math.sin(a + sw) * r * .8; s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(10 * (1 - k * .5))}" fill="url(#emberG)" opacity="${f(Math.min(1, 1.3 - u))}"/>`; }
  return s;
}
// a walking silhouette of Bhairav, procedural: hips, knees and ankles cycle; four arms swing in counter-phase; trishul on the shoulder
function walker(ph, x, y, s) {
  const L = (a) => { const hip = [0, -120], sw = Math.sin(ph + a), lift = Math.max(0, Math.cos(ph + a)); const knee = [sw * 22, -62 - lift * 8], ank = [sw * 40, -6 - lift * 14]; return [hip, knee, ank]; };
  const arm = (a, sh, len) => { const sw = Math.sin(ph + a) * .5; return [sh, [sh[0] + Math.sin(sw) * 26, sh[1] + 34], [sh[0] + Math.sin(sw) * 40, sh[1] + len]]; };
  const P = pts => pts.map(q => [x + q[0] * s, y + q[1] * s]);
  let d = '';
  d += `<path d="${ribbon(P(L(0)), [24 * s, 18 * s, 12 * s])}"/><path d="${ribbon(P(L(Math.PI)), [24 * s, 18 * s, 12 * s])}"/>`;
  d += `<path d="M${x - 22 * s},${y - 118 * s} C${x - 26 * s},${y - 170 * s} ${x - 20 * s},${y - 200 * s} ${x - 14 * s},${y - 212 * s} L${x + 14 * s},${y - 212 * s} C${x + 20 * s},${y - 200 * s} ${x + 26 * s},${y - 170 * s} ${x + 22 * s},${y - 118 * s} Z"/>`;
  d += `<circle cx="${x}" cy="${y - 228 * s}" r="${15 * s}"/>`;
  for (let i = 0; i < 7; i++) { const a = -Math.PI * (0.15 + 0.7 * i / 6), L2 = (14 + 10 * Math.sin(Math.PI * i / 6)) * s; d += `<path d="${ribbon([[x + Math.cos(a) * 10 * s, y - 232 * s + Math.sin(a) * 10 * s], [x + Math.cos(a) * (10 * s + L2), y - 232 * s + Math.sin(a) * (10 * s + L2)]], [7 * s, 1])}"/>`; }
  [[0, [-14, -204], 70], [Math.PI, [14, -204], 70], [Math.PI * .5, [-16, -192], 62], [Math.PI * 1.5, [16, -192], 62]].forEach(([a, sh, len]) => d += `<path d="${ribbon(P(arm(a, sh, len)), [10 * s, 8 * s, 6 * s])}"/>`);
  d += `<path d="M${x + 18 * s},${y - 214 * s} L${x + 60 * s},${y - 330 * s}" stroke="#000" stroke-width="${4 * s}"/><path d="M${x + 52 * s},${y - 330 * s} l8,-${18 * s} l8,${18 * s} M${x + 60 * s},${y - 330 * s} l0,-${24 * s}" stroke="#000" stroke-width="${3 * s}" fill="none"/>`;
  return `<g fill="#000">${d}</g>`;
}
function dogWalker(ph, x, y, s) {
  const leg = (a, hx) => { const sw = Math.sin(ph * 1.6 + a); return `<path d="${ribbon([[x + hx * s, y - 40 * s], [x + (hx + sw * 10) * s, y - 20 * s], [x + (hx + sw * 16) * s, y]], [8 * s, 6 * s, 5 * s])}"/>`; };
  let d = `<path d="M${x - 44 * s},${y - 40 * s} C${x - 40 * s},${y - 60 * s} ${x + 30 * s},${y - 64 * s} ${x + 40 * s},${y - 48 * s} C${x + 44 * s},${y - 36 * s} ${x - 30 * s},${y - 30 * s} ${x - 44 * s},${y - 40 * s} Z"/>`;
  d += `<path d="M${x + 34 * s},${y - 50 * s} L${x + 50 * s},${y - 74 * s} L${x + 72 * s},${y - 68 * s} L${x + 56 * s},${y - 56 * s} Z"/><path d="M${x + 48 * s},${y - 72 * s} l2,-${14 * s} l8,${10 * s} Z"/>`;
  d += `<path d="${ribbon([[x - 42 * s, y - 46 * s], [x - 56 * s, y - 66 * s], [x - 44 * s, y - 78 * s]], [7 * s, 6 * s, 3 * s])}"/>`;
  d += leg(0, -34) + leg(Math.PI, -26) + leg(Math.PI, 26) + leg(0, 34);
  return `<g fill="#000">${d}</g>`;
}
// dunes at dusk under a huge low sun, for the wandering montage
function dunes(t) {
  let s = `<rect width="1080" height="1920" fill="url(#duneSky)"/><circle cx="540" cy="1080" r="300" fill="#ffd2a0" opacity=".95"/><circle cx="540" cy="1080" r="520" fill="#ff9a5a" opacity=".25" filter="url(#dof24)"/>`;
  const ridge = (y0, amp, col, seed) => { let d = `M-40,1920 L-40,${y0}`; for (let i = 0; i <= 12; i++) { const x = -40 + i * 100; d += ` Q${x + 50},${f(y0 - amp * (0.5 + hash(i + seed)))} ${x + 100},${f(y0 - amp * .2 * hash(i * 3 + seed))}`; } return `<path d="${d} L1120,1920 Z" fill="${col}"/>`; };
  return { back: s + ridge(1160, 90, '#8a4a58', 1), mid: ridge(1280, 70, '#5a2e48', 2), front: ridge(1420, 60, '#2a1428', 3) + `<rect x="-400" y="1420" width="1880" height="1100" fill="#1a0c1a"/>` };
}
function splashCrown(t, t0, cx, cy, sc = 1) {
  // a crown of water: droplets thrown up and out on ballistic arcs, plus a central column that rises and collapses
  const dt = t - t0; if (dt < 0 || dt > 1.4) return ''; let s = '';
  for (let i = 0; i < 46; i++) { const a = -Math.PI * (0.08 + 0.84 * hash(i + 3)), v = (260 + 380 * hash(i * 7)) * sc, x = cx + Math.cos(a) * v * dt, y = cy + Math.sin(a) * v * dt + 0.5 * 1500 * sc * dt * dt;
    if (y > cy + 10) continue; s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f((3 + 5 * hash(i * 11)) * sc)}" fill="#e8f0ff" opacity="${f(.9 * (1 - dt / 1.4))}"/>`; }
  const h = Math.max(0, 260 * sc * Math.sin(Math.PI * Math.min(1, dt / .8)));
  s += `<path d="M${f(cx - 26 * sc)},${f(cy)} C${f(cx - 14 * sc)},${f(cy - h * .6)} ${f(cx - 8 * sc)},${f(cy - h)} ${f(cx)},${f(cy - h)} C${f(cx + 8 * sc)},${f(cy - h)} ${f(cx + 14 * sc)},${f(cy - h * .6)} ${f(cx + 26 * sc)},${f(cy)} Z" fill="#dfe8ff" opacity="${f(.85 * (1 - dt / 1.4))}"/>`;
  s += `<ellipse cx="${cx}" cy="${cy}" rx="${f((60 + 220 * dt) * sc)}" ry="${f((12 + 40 * dt) * sc)}" fill="none" stroke="#fff" stroke-width="${f(6 * sc)}" opacity="${f(1 - dt / 1.4)}"/>`;
  return s;
}
function lokas() {
  // flat silkscreen poster worlds: sky bands, sun or moon rings, simple ground (the look the owner liked)
  const bands = (cols) => cols.map((c, k) => `<rect x="-500" y="${-400 + k * 260}" width="2080" height="${2800 - k * 260}" fill="${c}"/>`).join('');
  const rings = (x, y, r, c) => [1.9, 1.5, 1.2, 1].map((k, j) => `<circle cx="${x}" cy="${y}" r="${r * k}" fill="${c}" opacity="${[.15, .25, .45, 1][j]}"/>`).join('');
  const ground = (y, c) => `<path d="M-500,${y} C200,${y - 40} 900,${y - 40} 1580,${y} L1580,2600 L-500,2600 Z" fill="${c}"/>`;
  return [
    { name: 'Kailash', grade: 'gradeCold', gy: 1500, back: bands(['#0e1a3a', '#1c3060', '#3a5a90', '#6a8cc0']) + rings(540, 700, 150, '#e8f2ff'),
      mid: `<path d="M-200,1450 L240,820 L420,1050 L620,600 L900,1100 L1300,1450 Z" fill="#dfe9f7"/><path d="M620,600 L560,760 L680,740 Z" fill="#fff"/>`, front: ground(1500, '#c8d6ea'),
      fx: t => dust(t, { n: 60, col: '#ffffff', op: .7, drift: -60, seed: 51 }) },
    { name: 'Swarga', grade: 'gradeGold', gy: 1460, back: bands(['#ffb36b', '#ffcf8a', '#ffe2b0', '#fff0d0']) + rings(540, 760, 200, '#fff6dc'),
      mid: [[200, 900], [540, 820], [880, 900]].map(([x, y]) => `<path d="M${x - 90},${y + 160} L${x - 90},${y} C${x - 90},${y - 120} ${x + 90},${y - 120} ${x + 90},${y} L${x + 90},${y + 160} Z" fill="#e8a050" opacity=".75"/><path d="M${x},${y - 120} l0,-70" stroke="#e8a050" stroke-width="8"/>`).join(''),
      front: `<g filter="url(#dof8)">${[0, 1, 2, 3, 4, 5].map(k => `<ellipse cx="${k * 220}" cy="${1490 + (k % 2) * 30}" rx="260" ry="90" fill="#fff4e0"/>`).join('')}<rect x="-500" y="1500" width="2080" height="1200" fill="#fff4e0"/></g>`,
      fx: t => embers(t, { n: 30, x0: 0, x1: 1080, y0: 1700, rise: 90, seed: 52 }) },
    { name: 'Patala', grade: 'gradeRed', gy: 1520, back: bands(['#12030a', '#2a0610', '#4a0c12', '#7a1a10']),
      mid: [140, 540, 940].map(x => `<path d="M${x - 240},1600 C${x - 240},900 ${x + 240},900 ${x + 240},1600" fill="none" stroke="#1a0508" stroke-width="70"/>`).join('') + `<path d="M-200,1250 C100,1150 300,1350 600,1230 C900,1110 1100,1300 1300,1200" stroke="#2a0a0a" stroke-width="46" fill="none"/>`,
      front: ground(1520, '#1a0508') + `<path d="M-500,1600 C100,1580 700,1640 1580,1600" stroke="#ff6a1a" stroke-width="18" fill="none" filter="url(#dof4)"/>`,
      fx: t => embers(t, { n: 60, x0: 0, x1: 1080, y0: 1900, rise: 220, seed: 53 }) },
    { name: 'Shmashan', grade: 'gradeCold', gy: 1500, back: bands(['#050a0c', '#0c1a1c', '#163034', '#24464a']) + rings(780, 560, 110, '#e6f0e0'),
      mid: [120, 380, 760, 980].map((x, k) => `<path d="M${x},1500 L${x + 6},${1050 - k * 30} M${x + 4},${1200 - k * 20} L${x - 60},${1110 - k * 20} M${x + 4},${1150 - k * 25} L${x + 70},${1060 - k * 25}" stroke="#03080a" stroke-width="${16 - k}" fill="none"/>`).join('') + `<path d="M520,1470 L560,1380 L600,1470 Z" fill="#ff8a2a" filter="url(#dof4)"/>`,
      front: ground(1500, '#03080a'), fx: t => dust(t, { n: 50, col: '#cfd6e8', op: .5, drift: 90, seed: 54 }) },
    { name: 'Maru', grade: 'gradeAmber', gy: 1440, back: bands(['#1a1a40', '#4a2a50', '#7a3a5a', '#c0605a']) + rings(540, 1080, 260, '#ffd2a0'),
      mid: `<path d="M-500,1400 C0,1300 400,1380 700,1320 C1000,1260 1300,1360 1580,1330 L1580,2600 L-500,2600 Z" fill="#5a2e48"/>`, front: ground(1440, '#2a1428'),
      fx: t => dust(t, { n: 40, col: '#ffd2a0', op: .4, drift: 120, seed: 55 }) },
  ];
}
function rings(t, t0, cx, cy) { let s = ''; for (let k = 0; k < 5; k++) { const u = (t - t0 - k * .28) / 2.2; if (u < 0 || u > 1) continue; const r = 40 + 520 * ease(u); s += `<ellipse cx="${cx}" cy="${cy}" rx="${f(r)}" ry="${f(r * .16)}" fill="none" stroke="#ffd27a" stroke-width="${f(8 * (1 - u) + 1)}" opacity="${f(1 - u)}"/>`; } return s; }
function diyaWave(t, t0) { let s = ''; for (let i = 0; i < 22; i++) { const x = 220 + i * 40, u = seg(t, t0 + i * .05, t0 + i * .05 + .4) * (1 - seg(t, t0 + 2.5, t0 + 3.5) * .5); if (u <= 0) continue; s += `<circle cx="${x}" cy="1088" r="${f(30 + 30 * u)}" fill="url(#diyaG)" opacity="${f(u)}"/>`; } return s; }

const defsExtra = `<defs><linearGradient id="duneSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1a40"/><stop offset=".55" stop-color="#7a3a5a"/><stop offset="1" stop-color="#ff9a5a"/></linearGradient>
<linearGradient id="dawnSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3a6a"/><stop offset=".5" stop-color="#d97a6a"/><stop offset="1" stop-color="#ffc98a"/></linearGradient>
<filter id="rgbSplit" x="-5%" y="-5%" width="110%" height="110%"><feColorMatrix in="SourceGraphic" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r"/><feOffset in="r" dx="9" result="r2"/><feColorMatrix in="SourceGraphic" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g"/><feColorMatrix in="SourceGraphic" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b"/><feOffset in="b" dx="-9" result="b2"/><feBlend in="r2" in2="g" mode="screen" result="rg"/><feBlend in="rg" in2="b2" mode="screen"/></filter><linearGradient id="gld3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7c8"/><stop offset=".55" stop-color="#ffc83a"/><stop offset="1" stop-color="#ff8a1a"/></linearGradient><filter id="ds2e" x="-10%" y="-30%" width="120%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="7" flood-color="#000" flood-opacity=".8"/></filter><linearGradient id="topShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
<linearGradient id="botShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".8"/></linearGradient></defs>`;
const place = (svg, x, y, s) => `<g transform="translate(${x},${y}) scale(${s})">${svg}</g>`;

function frame(t) {
  X.setT(t);
  let s = '', grade = 'gradeCold';
  if (t < 24.6) {
    // S11 close on the left palm: the embers of the fifth head stream in and become the skull; he turns the wrist to shake it off; it stays
    const bh = bhairav(t, { noKapala: t < 23.3, wrist: t > 23.5 ? 14 * Math.sin((t - 23.5) * 9) * (1 - seg(t, 24.2, 24.6)) : 0, look: 8, tilt: 6 });
    const cup = B.cupAt(bh.p), cx = 108 + cup[0] * .8, cy = 280 + cup[1] * .8, [sx, sy] = shake(t, 23.3, 10, .4);
    s += shoot([{ svg: K.back, k: .1, blur: 10 }, { svg: K.mid, k: .2, blur: 8 }, { svg: place(bh.svg, 108, 280, .8), k: 1 }, { svg: converge(t, 22.0, 1.3, cx, cy) + embers(t, { n: 20, x0: cx - 150, x1: cx + 150, y0: cy + 100, rise: 60, seed: 4 }), k: 1 }],
      { x: lerp(cx - 220, cx - 40, ease(seg(t, 22, 24.6))), y: lerp(cy - 40, cy - 140, seg(t, 22, 24.6)), zoom: lerp(3.1, 2.3, ease(seg(t, 22, 24.6))), roll: lerp(-6, 3, seg(t, 22, 24.6)), sx, sy, focus: 1, aperture: 4 });
    s += `<rect width="1080" height="1920" fill="#fff" opacity="${f(.7 * Math.max(0, 1 - Math.abs(t - 23.3) / .1))}"/>`;
  } else if (t < 29.0) {
    // S12 "bhikshu ban kar lokon mein bhatakte rahe": a restless montage through the lokas, whip-cut on each landing.
    // In each world the shadow of Bhairav leaps through crouch, spring, tuck and land; the skull stays fixed to his palm.
    const L = lokas(), n = L.length, d = (29.0 - 24.6) / n, i = Math.min(n - 1, Math.floor((t - 24.6) / d)), u = (t - 24.6 - i * d) / d, dir = i % 2 ? -1 : 1;
    grade = L[i].grade;
    s += shoot([{ svg: L[i].back, k: .2 }, { svg: L[i].mid, k: .5 }], { x: 540 + dir * 120 * (u - .5), zoom: 1.15, roll: dir * 2 * (u - .5) });
    s += shoot([{ svg: Wk.bhairavLeap(t, u, dir > 0 ? 180 : 900, dir > 0 ? 900 : 180, L[i].gy, .34, 300), k: 1 }, { svg: L[i].front, k: 1.2 }], { zoom: 1.0, roll: dir * 3 * (u - .5) });
    s += L[i].fx(t);
    const w = Math.min(u, 1 - u); if (w < .08) s = `<g filter="url(#mbh${w < .04 ? 50 : 16})">${s}</g>`;
  } else if (t < 31.6) {
    // S13 Kashi: crane down from the moon over the temples to the ghat; two silhouettes reach the steps
    grade = 'gradeAmber';
    const u = ease((t - 29.0) / 2.6);
    s += shoot([{ svg: K.back, k: .25 }, { svg: K.mid, k: .6 }, { svg: K.front + Wk.bhairavWalker(t, 470, lerp(1500, 1560, u), .2) + Wk.dogFront(t, 400, lerp(1502, 1562, u), .6), k: 1 }], { x: lerp(420, 560, u), y: lerp(300, 1150, u), zoom: lerp(1.5, 1.05, u), roll: lerp(4, 0, u) });
  } else if (t < 35.8) {
    // S14 the skull slips: close on the palm, the wrist turns, the skull falls in slow motion into the Ganga; rings of light spread;
    // the diyas along the steps brighten in a wave; title
    grade = 'gradeAmber';
    if (t < 32.35) {
      // (a) the release: extreme close on the palm; light seeps out from under the stuck skull, the hand trembles, then it lets go
      const loose = seg(t, 31.7, 32.2), trem = 2.2 * loose * Math.sin(t * 40) * (1 - seg(t, 32.2, 32.35));
      const bh = bhairav(t, { noKapala: t >= 32.2, wrist: trem + 10 * seg(t, 32.15, 32.35), look: 6, tilt: 6 });
      const cup = B.cupAt(bh.p), cx = 108 + cup[0] * .8, cy = 280 + cup[1] * .8, lift = seg(t, 32.2, 32.35);
      const seep = `<ellipse cx="${f(cx)}" cy="${f(cy + 14)}" rx="${f(40 + 30 * loose)}" ry="${f(10 + 6 * loose)}" fill="#ffe7a0" opacity="${f(.9 * loose)}" filter="url(#dof6)"/>`;
      const freed = t >= 32.2 ? `<g transform="translate(${f(cx + 10 * lift)},${f(cy - 20 * lift)}) scale(.8)">${B.kapalaBowl([0, 0], B.C, 0.7, 4 + 20 * lift)}</g>` : '';
      s += shoot([{ svg: K.back + K.mid, k: .2, blur: 10 }, { svg: place(bh.svg, 108, 280, .8) + seep + freed, k: 1 }, { svg: embers(t, { n: 20, x0: cx - 120, x1: cx + 120, y0: cy + 40, rise: 70, seed: 17 }), k: 1.2 }],
        { x: cx - 40, y: cy - 30, zoom: lerp(2.6, 3.1, seg(t, 31.6, 32.35)), roll: lerp(-2, 2, seg(t, 31.6, 32.35)), focus: 1, aperture: 4 });
      s += flare(540, 960, 1.1 * Math.max(0, 1 - Math.abs(t - 32.22) / .1));
    } else if (t < 32.9) {
      // (b) slow motion: the camera dives with the falling skull; the ghat steps and diyas streak upward past it
      const u = seg(t, 32.35, 32.9), rot = 20 + 140 * u;
      s += shoot([{ svg: K.back, k: .3 }, { svg: K.mid, k: .7, blur: 6 }, { svg: K.front, k: 1.2, blur: 10 }], { y: lerp(700, 1500, u), zoom: 1.6, roll: lerp(3, -4, u) });
      s = `<g filter="url(#mbv16)">${s}</g>`;
      s += `<g transform="translate(540,${f(lerp(860, 1000, u))}) scale(3.0)">${B.kapalaBowl([0, 0], B.C, 0.7, rot)}</g>` + embers(t, { n: 40, x0: 440, x1: 640, y0: 900, rise: -120, seed: 23 });
    } else if (t < 33.12) {
      // (c) water level, low angle: the skull drops toward the lens and into the river; the splash crown and a flash
      const u = seg(t, 32.9, 33.05), imp = t >= 33.05;
      const water = `<rect x="-400" y="1060" width="1880" height="1400" fill="#1c2340"/><path d="M-400,1060 L1480,1060" stroke="#8fa0d0" stroke-width="3" opacity=".6"/>` + Array.from({ length: 14 }, (_, i) => `<path d="M${640 + (i % 2 ? -1 : 1) * (10 + i * 6)},${1080 + i * 40} l${60 + i * 8},0" stroke="#fff4c8" stroke-width="${3 + i * .4}" opacity=".5"/>`).join('');
      s += shoot([{ svg: K.back, k: .15 }, { svg: water, k: 1 }], { y: 1000, zoom: 1.3 });
      if (!imp) s += `<g transform="translate(${f(lerp(600, 560, u))},${f(lerp(300, 1080, u * u))}) scale(${f(lerp(2.4, 4.2, u))})">${B.kapalaBowl([0, 0], B.C, 0.7, 160 + 40 * u)}</g>`;
      else s += splashCrown(t, 33.05, 560, 1080, 4) + `<rect width="1080" height="1920" fill="#fff6d0" opacity="${f(.8 * (1 - seg(t, 33.05, 33.12)))}"/>`;
    } else {
      // (d) aerial crane up: rings of light spread over the Ganga, the diyas brighten in a wave, a column of light rises from the water
      const u = seg(t, 33.12, 35.8), col = seg(t, 33.15, 33.9) * (1 - seg(t, 35.0, 35.8)), [sx, sy] = shake(t, 33.12, 46, 1.5, 22);
      // the earth shakes: light cracks race out across the ghat stones from the impact, dust pours from the temples, lightning splits the sky
      const cg = seg(t, 33.12, 33.45), cf = 1 - seg(t, 34.2, 35.2);
      const cracks = Array.from({ length: 9 }, (_, i) => { const a0 = -Math.PI * (0.05 + 0.9 * i / 8), pts = [[560, 1320]]; let x = 560, y = 1320;
        for (let k = 1; k <= 7; k++) { const a2 = a0 + (hash(i * 13 + k) - .5) * .9, L = 70 * cg; x += Math.cos(a2) * L; y += Math.sin(a2) * L * .55; pts.push([x, y]); }
        return `<path d="M${pts.map(q => f(q[0]) + ',' + f(q[1])).join(' L')}" fill="none" stroke="#ffd27a" stroke-width="7" opacity="${f(cf)}" filter="url(#dof2)"/><path d="M${pts.map(q => f(q[0]) + ',' + f(q[1])).join(' L')}" fill="none" stroke="#fff" stroke-width="2.5" opacity="${f(cf)}"/>`; }).join('');
      const dome = (() => { const v = seg(t, 33.12, 34.6); return v > 0 && v < 1 ? `<ellipse cx="560" cy="1320" rx="${f(80 + 1400 * ease(v))}" ry="${f(30 + 600 * ease(v))}" fill="none" stroke="#fff0c0" stroke-width="${f(30 * (1 - v) + 2)}" opacity="${f(.8 * (1 - v))}" filter="url(#dof4)"/>` : ''; })();
      const lightning = Math.max(Math.exp(-Math.pow((t - 33.2) / .05, 2)), .7 * Math.exp(-Math.pow((t - 33.55) / .05, 2)));
      const pillar = `<rect x="${f(560 - 40 - 30 * col)}" y="${f(1320 - 1400 * col)}" width="${f(80 + 60 * col)}" height="${f(1400 * col)}" fill="url(#pillarG)" opacity="${f(.85 * col)}" filter="url(#dof8)"/>`;
      s += shoot([{ svg: K.back, k: .25 }, { svg: K.mid + diyaWave(t, 33.3) + rings(t, 33.12, 560, 1320) + cracks + dome + pillar + splashCrown(t, 33.05, 560, 1320, 1.8), k: .6 }, { svg: K.front + dust(t, { n: 80, col: '#e8d0a8', op: .6 * (1 - seg(t, 34.0, 35.0)), drift: -260, seed: 61 }), k: 1 }],
        { y: lerp(1250, 1000, ease(u)), zoom: lerp(1.5, 1.1, ease(u)), roll: lerp(-3, 1, u) + 2.5 * Math.sin(t * 31) * (1 - seg(t, 33.12, 34.4)), sx, sy });
      if (t < 33.7) s = `<g filter="url(#rgbSplit)">${s}</g>`;
      s += `<rect width="1080" height="1920" fill="#d8d0ff" opacity="${f(.6 * lightning)}"/>`;
      s += `<rect width="1080" height="560" fill="url(#topShade)" opacity="${f(seg(t, 33.6, 34.0) * (1 - seg(t, 35.4, 35.8)))}"/>` + title('KAPAL MOCHAN', t, 33.8, 35.8, 330, 70);
    }
  } else if (t < 43.5) {
    // S15-16 Kotwal of Kashi: low-angle hero on the ghat, slow orbit; the dog beside him; pyres glow; then a push into his eyes as his rule is named
    grade = 'gradeAmber';
    const u = (t - 35.8) / 7.7, push = seg(t, 40.4, 43.4), bh = bhairav(t, {
      // acting: power stance with the damaru on arrival, surveys his city left then right, raises and plants the trishul, glances down at his dog, then fixes the lens
      look: -10 * seg(t, 37.2, 37.8) * (1 - seg(t, 38.4, 38.9)) + 8 * seg(t, 38.4, 38.9) * (1 - seg(t, 39.1, 39.4)) - 6 * seg(t, 40.0, 40.3) * (1 - seg(t, 40.6, 41.0)),
      tilt: -2 - 5 * seg(t, 37.2, 37.8) * (1 - seg(t, 38.4, 38.9)) + 4 * seg(t, 38.4, 38.9) * (1 - seg(t, 39.1, 39.4)) + 9 * seg(t, 40.0, 40.3) * (1 - seg(t, 40.6, 41.0)),
      energy: .6 * seg(t, 36.0, 36.4) * (1 - seg(t, 36.9, 37.3)),
      pose: p => { const r = ease(seg(t, 39.15, 39.6)) * (1 - ease(seg(t, 39.6, 39.75))); p.uR = [p.uR[0], [p.uR[1][0] + 10 * r, p.uR[1][1] - 90 * r], [p.uR[2][0], p.uR[2][1] - 170 * r]]; },
    });
    const thump = Math.max(0, 1 - Math.abs(t - 39.76) / .06), [tsx, tsy] = shake(t, 39.75, 14, .4), eyeG = seg(t, 41.7, 42.2);
    const fl = 0.85 + 0.15 * noise(t * 6, 2);
    s += shoot([
      { svg: K.back, k: .15 }, { svg: K.mid, k: .4 },
      { svg: K.front + `<ellipse cx="540" cy="1660" rx="190" ry="24" fill="#000" opacity=".55" filter="url(#dof8)"/>` + place(bh.svg, 150, 470, .72) + `<g filter="url(#rimRight)" opacity=".45">${place(bh.svg, 150, 470, .72)}</g>` + shockwave(t, 39.75, 800, 1650, 260, .2) + `<ellipse cx="800" cy="1650" rx="${f(240 * Math.max(thump, .6 * seg(t, 39.75, 40.4) * (1 - seg(t, 40.4, 41))))}" ry="${f(46 * Math.max(thump, .6 * seg(t, 39.75, 40.4) * (1 - seg(t, 40.4, 41))))}" fill="#e8c89a" opacity="${f(Math.max(thump, .6 * (1 - seg(t, 39.8, 41))) * (t > 39.74 ? 1 : 0))}" filter="url(#dof4)"/>` + dog(250, 1800, .62, { mood: 'alert', wag: 10 * Math.sin(t * 6) * seg(t, 40.0, 40.4) }), k: 1 },
      { svg: embers(t, { n: 30, x0: 0, x1: 400, y0: 1100, rise: 90, seed: 5 }), k: 1.3 },
    ], { x: lerp(760, 430, ease(Math.min(1, u * 1.6))) + (1 - ease(seg(t, 35.8, 36.15))) * 380, y: lerp(1300, 900, push), zoom: lerp(1.14, 1.24, ease(Math.min(1, u * 1.6))) + 1.6 * push, roll: lerp(-3, 1.5, Math.min(1, u * 1.6)), sx: tsx, sy: tsy, focus: 1, aperture: 2 });
    { const w = seg(t, 35.8, 36.15); if (w < 1) s = `<g filter="url(#mbh${w < .6 ? 50 : 16})">${s}</g>`; }
    s += `<rect width="1080" height="1920" fill="#ff8a2a" opacity="${f(.06 * fl)}" style="mix-blend-mode:screen"/>`;
    s += `<rect y="1080" width="1080" height="520" fill="url(#botShade)" opacity="${f(seg(t, 36.8, 37.2) * (1 - seg(t, 39.4, 39.8)))}"/>` + title('KOTWAL OF KASHI', t, 36.9, 39.8, 1440, 62);
  } else {
    // S17 dawn over the ghat: the sky warms, a devotee's hand sets a roti on a leaf, the dog lowers its head to eat; end card
    grade = 'gradeGold';
    const dawn = seg(t, 43.5, 46.5), hand = seg(t, 44.6, 45.8), eat = t < 46.6 ? 0 : t < 47.0 ? .55 * ease(seg(t, 46.6, 47.0)) : (() => { const c = ((t - 47.0) % .9) / .9; return c < .35 ? .55 + .45 * Math.sin(Math.PI * c / .35) : .55 - .15 * Math.sin(Math.PI * (c - .35) / .65 * 3) * (1 - (c - .35) / .65); })();
    // a devotee's arm reaches in from the right through shoulder (off frame), elbow and wrist, sets the roti on the leaf, and withdraws
    const HC2 = { skin: '#b9824f', skinShade: '#83522f', nail: '#ecd0b6', thumb: '#b9824f' }, LEAF = [690, 1690];
    const reach = hand < 1 ? ease(hand) : 1 - ease(seg(t, 46.0, 46.9));
    const probe = hand2d('open', { wrist: [0, 0], angle: 168, scale: 1.0, variant: 'top', mirror: false }, HC2), tip = probe.t(150, 96);
    const wEnd = [LEAF[0] - tip[0], LEAF[1] - 20 - tip[1]], wStart = [1320, 1650], wr = [lerp(wStart[0], wEnd[0], reach), lerp(wStart[1], wEnd[1], reach)];
    const sh = [1460, 1520], mid = [(sh[0] + wr[0]) / 2, (sh[1] + wr[1]) / 2], el = [mid[0] + 30, mid[1] + 70 - 40 * reach];
    const H = hand2d('open', { wrist: wr, angle: 168, scale: 1.0, variant: 'top', mirror: false }, HC2);
    const armD = ribbon([sh, el, wr], [96, 72, 46], false);
    const handSvg = `<g stroke="${INK}" stroke-width="10" stroke-linejoin="round"><path d="${armD}" fill="${HC2.skin}"/><path d="${H.palm}" fill="${HC2.skin}"/></g><path d="${armD}" fill="${HC2.skin}"/>` + cel(armD, HC2.skin, HC2.skinShade, 14, 5)
      + `<path d="${ribbon([sh, [lerp(sh[0], el[0], .7), lerp(sh[1], el[1], .7)]], [104, 92], false)}" fill="#e2a33a" stroke="${INK}" stroke-width="8"/>`
      + `<path d="M${f(wr[0] + 34)},${f(wr[1] - 34)} q-10,32 4,62" stroke="#d4282a" stroke-width="7" fill="none"/>` + H.palmDetail + (H.lip || '');
    const handFront = H.fingers + (H.thumb || '');
    const leaf = `<path d="M560,1700 C620,1660 760,1660 820,1700 C760,1740 620,1740 560,1700 Z" fill="#3e8a3a" stroke="${INK}" stroke-width="4"/><path d="M570,1700 L810,1700" stroke="#2a6a2a" stroke-width="3"/>`;
    const held = t < 46.0, hp = H.t(150, 80), rx = held ? hp[0] : LEAF[0], ry = held ? hp[1] + 16 : LEAF[1] - 4;
    const bites = [47.0, 47.9, 48.8, 49.7, 50.6, 51.5].filter(bt => t > bt + .15).length;   // a bite lands when the head comes back up
    const bm = Array.from({ length: bites }, (_, i) => `<circle cx="${f(rx - 70 + i * 16)}" cy="${f(ry - 14 + (i % 2) * 18)}" r="${f(18 + 4 * (i % 3))}" fill="#000"/>`).join('');
    const roti = `<mask id="rotiM"><rect x="0" y="0" width="1080" height="1920" fill="#fff"/>${bm}</mask><g mask="url(#rotiM)"><ellipse cx="${f(rx)}" cy="${f(ry)}" rx="70" ry="22" fill="#d9a35a" stroke="${INK}" stroke-width="4"/><path d="M${f(rx - 40)},${f(ry - 4)} q10,-6 20,0 M${f(rx + 10)},${f(ry + 6)} q10,-6 20,0" stroke="#8a5a2a" stroke-width="3" fill="none"/></g>`;
    s += shoot([
      { svg: K.back + `<rect x="-700" y="-400" width="2480" height="1500" fill="url(#dawnSky)" opacity="${f(dawn * .85)}"/><circle cx="300" cy="${f(lerp(1000, 820, dawn))}" r="90" fill="#fff0c0" opacity="${f(dawn)}" filter="url(#dof4)"/>`, k: .2 },
      { svg: (t > 49.2 ? `<g opacity="${f(.95 * seg(t, 49.4, 50.8))}"><circle cx="540" cy="330" r="420" fill="#ffb066" opacity=".35" filter="url(#dof24)"/>${place(bhairav(t, { energy: 2.0 * seg(t, 51.0, 51.6), tilt: -3 }).svg, 160, 10, .68)}</g>` : ''), k: .3 },
      { svg: K.mid, k: .5 },
      { svg: K.front + leaf + (t < 46.9 ? handSvg : '') + roti + (t < 46.9 ? handFront : '') + dog(470, 1760, .75, { mood: 'alert', headDown: 62 * eat, wag: (t > 46.4 ? 12 : 4) * Math.sin(t * (t > 46.4 ? 8 : 3)) }), k: 1 },
    ], { x: lerp(780, 600, ease(seg(t, 43.5, 49))) - 60 * ease(seg(t, 49.2, 56)), y: lerp(1560, 1400, seg(t, 43.5, 48)) - 140 * ease(seg(t, 49.2, 52.4)), zoom: lerp(1.5, 1.75, ease(seg(t, 43.5, 49))) - .68 * ease(seg(t, 49.2, 52.4)) + .06 * seg(t, 52.4, 59.5), roll: lerp(-3, 1, seg(t, 43.5, 49)), focus: 1, aperture: 0 });
    s += godRays(t, 300, 820, 12, 2000, .14 * dawn);
    // end card
    const ec = seg(t, 48.1, 48.6);
    if (ec > 0) {
      s += `<rect width="1080" height="1920" fill="url(#topShade)" opacity="${f(.2 * ec)}"/>` + `<rect y="740" width="1080" height="470" fill="#05030a" opacity="${f(.55 * ec)}" filter="url(#dof8)"/>`;
      // end card in the bold Instagram style, sized for a phone, inside the safe zone (780 px wide, clear of the caption and buttons)
      { const A = (txt, y, size, fill, o, w = 780) => { const est = txt.length * size * .47; const sz = est > w ? size * w / est : size; return `<text x="540" y="${y}" text-anchor="middle" font-family="Anton" font-size="${f(sz)}" fill="${fill}" stroke="#0b0306" stroke-width="12" stroke-linejoin="round" paint-order="stroke" letter-spacing="2" opacity="${f(o)}">${txt}</text>`; };
        const o1 = seg(t, 48.2, 48.5), o2 = seg(t, 48.35, 48.65), o3 = seg(t, 48.45, 48.8);
        s += `<g filter="url(#ds2e)">` + A('KAAL BHAIRAV JAYANTI', 850, 92, 'url(#gld3)', o1) + A('1 DECEMBER 2026', 930, 62, '#ffffff', o2) + A('AHANKAAR SE MUKTI KE LIYE', 1025, 60, '#ffffff', o3)
          + `<g transform="rotate(-2 540 1100)" opacity="${f(o3)}"><path d="M150,1052 L930,1040 L938,1150 L142,1160 Z" fill="#d4141c"/>${A('COMMENT: JAI KAAL BHAIRAV', 1128, 78, '#fff3b0', 1, 740)}</g></g>`; }
      s += embers(t, { n: 40, x0: 100, x1: 980, y0: 1500, rise: 80, seed: 14, t0: 49.2 });
      const fh = Math.max(0, 1 - Math.abs(t - 57.32) / .12); s += `<rect width="1080" height="1920" fill="#ffd9a0" opacity="${f(.55 * fh)}"/>` + shockwave(t, 57.3, 540, 960, 1400, .2);
    }
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${sceneDefs()}${X.fxDefs(t)}${defsExtra}${Wk.silDefs}<g filter="url(#${grade})">${s}</g>${X.post(t)}</svg>`;
}
module.exports = { frame };
