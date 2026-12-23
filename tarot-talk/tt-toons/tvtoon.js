// TT Toons: Indian TV-comedy cartoon style, drawn in code (no image model).
// node tvtoon.js still <t> out.png   |   node tvtoon.js frames <dir>
const fs = require('fs');
const path = require('path');
const { Resvg } = require(path.join(__dirname, '../cartoon-puppet/node_modules/@resvg/resvg-js'));

const W = 1080, H = 1920, FPS = 24, DUR = 4.2;
const INK = '#17100d';
const OL = 4.5; // outline width (smooth 2D: thin, even)

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
const easeOut = t => 1 - Math.pow(1 - t, 3);
const backOut = t => { const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const seg = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
const rad = d => d * Math.PI / 180;

// smooth closed/open path through points (catmull-rom -> bezier)
function smooth(pts, closed = true) {
  const n = pts.length; let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  const g = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += `C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return closed ? d + 'Z' : d;
}
const shape = (pts, fill, w = OL) => `<path d="${smooth(pts)}" fill="${fill}" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round"/>`;
const flat = (pts, fill, op = 1) => `<path d="${smooth(pts)}" fill="${fill}" opacity="${op}"/>`;
const line = (pts, w = 5, col = INK) => `<path d="${smooth(pts, false)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
let CID = 0;
function shaded(pts, fill, shade, shadePts, w = OL) { // flat fill + one hard cel shade, clipped
  const id = 'c' + (CID++);
  return `<clipPath id="${id}"><path d="${smooth(pts)}"/></clipPath>` +
    `<path d="${smooth(pts)}" fill="${fill}"/>` +
    (shadePts ? `<g clip-path="url(#${id})"><path d="${smooth(shadePts)}" fill="${shade}"/></g>` : '') +
    `<path d="${smooth(pts)}" fill="none" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round"/>`;
}
// limb as an inked tube: ink stroke under a colour stroke
function tube(pts, w, col, cap = 'round') {
  const d = smooth(pts, false);
  return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + OL * 2}" stroke-linecap="${cap}" stroke-linejoin="round"/>` +
         `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="${cap}" stroke-linejoin="round"/>`;
}
const ell = (cx, cy, rx, ry, fill, w = OL, rot = 0) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${w ? INK : 'none'}" stroke-width="${w}" transform="rotate(${rot} ${cx} ${cy})"/>`;
const circ = (cx, cy, r) => Array.from({ length: 24 }, (_, i) => [cx + Math.cos(i / 24 * 6.283) * r, cy + Math.sin(i / 24 * 6.283) * r]);
const ovalPts = (cx, cy, rx, ry, n = 20, rot = 0) => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283; const x = Math.cos(a) * rx, y = Math.sin(a) * ry; return [cx + x * Math.cos(rot) - y * Math.sin(rot), cy + x * Math.sin(rot) + y * Math.cos(rot)]; });

// ---------------- background: Shani dev's palace corridor ----------------
function background() {
  const vx = 540, vy = 760; // vanishing point
  let s = `<defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9fd6cf"/><stop offset="0.35" stop-color="#4f8f9a"/>
      <stop offset="0.55" stop-color="#8a4a3c"/><stop offset="1" stop-color="#6e1d1f"/></linearGradient>
    <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#b9715a"/><stop offset="1" stop-color="#7a1f22"/></linearGradient>
    <linearGradient id="ray" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff6d8" stop-opacity="0.55"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.38" r="0.5"><stop offset="0" stop-color="#fff2c0" stop-opacity="0.7"/><stop offset="1" stop-color="#fff2c0" stop-opacity="0"/></radialGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="2.2"/></filter>
    <filter id="blur8"><feGaussianBlur stdDeviation="10"/></filter>
  </defs>`;
  s += `<g filter="url(#soft)">`;
  s += `<rect width="${W}" height="${H}" fill="url(#sky)"/>`;
  // floor
  s += `<path d="M-200,${H} L${vx - 140},${vy} L${vx + 140},${vy} L${W + 200},${H} Z" fill="url(#floor)"/>`;
  // gold border lines on floor (runner edges)
  s += `<path d="M120,${H} L${vx - 60},${vy}" stroke="#d9a441" stroke-width="10" opacity="0.6"/><path d="M${W - 120},${H} L${vx + 60},${vy}" stroke="#d9a441" stroke-width="10" opacity="0.6"/>`;
  // floor rangoli: wheel + crow-feather petals (Shani motif), in perspective
  s += `<g transform="translate(540 1330) scale(1 0.42)" opacity="0.28" fill="none" stroke="#f3d6a8" stroke-width="16">`;
  for (const r of [120, 260, 380]) s += `<circle r="${r}"/>`;
  for (let i = 0; i < 16; i++) { const a = i / 16 * 360; s += `<path transform="rotate(${a})" d="M0,-130 C60,-190 60,-240 0,-255 C-60,-240 -60,-190 0,-130Z"/>`; }
  for (let i = 0; i < 8; i++) { const a = i / 8 * 360 + 11; s += `<path transform="rotate(${a})" d="M0,-270 C90,-300 120,-360 60,-380 C30,-330 -10,-320 -30,-380 C-70,-340 -60,-300 0,-270Z"/>`; }
  s += `</g>`;
  // pillars, back to front on both sides
  const pil = (side, k) => { // k: 0 near .. 1 far
    const t = Math.pow(k, 1.6);
    const sc = lerp(1, 0.12, t);
    const xEdge = side < 0 ? lerp(-150, vx - 170, t) : lerp(W + 150, vx + 170, t);
    const w = 190 * sc, top = lerp(-50, vy - 330, t), bot = lerp(H - 360, vy + 40, t);
    const x0 = side < 0 ? xEdge : xEdge - w;
    const fog = lerp(0, 0.55, t);
    let p = `<g>`;
    p += `<rect x="${x0}" y="${top}" width="${w}" height="${bot - top}" fill="#2d4d68"/>`;
    p += `<rect x="${side < 0 ? x0 + w * 0.68 : x0}" y="${top}" width="${w * 0.32}" height="${bot - top}" fill="#1d3550"/>`;
    // base block
    p += `<rect x="${x0 - w * 0.12}" y="${bot - 150 * sc}" width="${w * 1.24}" height="${150 * sc}" fill="#3b5f7e" stroke="#d9a441" stroke-width="${5 * sc}"/>`;
    // gold bands, capital and a medallion (carved look)
    for (const yy of [top + 40 * sc, bot - 190 * sc]) p += `<rect x="${x0 - w * 0.06}" y="${yy}" width="${w * 1.12}" height="${26 * sc}" fill="#e0b04d"/><rect x="${x0 - w * 0.06}" y="${yy + 18 * sc}" width="${w * 1.12}" height="${8 * sc}" fill="#a87a2a"/>`;
    { const cx = x0 + w / 2, cy = lerp(top, bot, 0.42);
      p += `<ellipse cx="${cx}" cy="${cy}" rx="${w * 0.32}" ry="${w * 0.42}" fill="none" stroke="#e0b04d" stroke-width="${8 * sc}"/>`;
      p += `<path d="M${cx},${cy - w * 0.26} C${cx + w * 0.2},${cy - w * 0.05} ${cx + w * 0.2},${cy + w * 0.05} ${cx},${cy + w * 0.26} C${cx - w * 0.2},${cy + w * 0.05} ${cx - w * 0.2},${cy - w * 0.05} ${cx},${cy - w * 0.26}Z" fill="#3fc0b6" stroke="#e0b04d" stroke-width="${5 * sc}"/>`;
      for (const k2 of [-1, 1]) p += `<path d="M${cx},${cy + w * 0.55} C${cx + k2 * w * 0.3},${cy + w * 0.6} ${cx + k2 * w * 0.34},${cy + w * 0.9} ${cx + k2 * w * 0.12},${cy + w * 0.95}" fill="none" stroke="#e0b04d" stroke-width="${6 * sc}" stroke-linecap="round"/>`; }
    p += `<rect x="${x0}" y="${top}" width="${w}" height="${bot - top}" fill="#9fd6cf" opacity="${fog}"/>`;
    return p + `</g>`;
  };
  for (const k of [0.85, 0.55, 0.12]) { s += pil(-1, k); s += pil(1, k); }
  // back arch glow
  s += `<rect width="${W}" height="${H}" fill="url(#glow)"/>`;
  // light rays from high windows
  for (const [x1, x2, o] of [[300, 120, 0.9], [520, 420, 0.7], [760, 900, 0.8]]) s += `<path d="M${x1 - 40},0 L${x1 + 50},0 L${x2 + 160},${H * 0.8} L${x2 - 60},${H * 0.8} Z" fill="url(#ray)" opacity="${o}" filter="url(#blur8)"/>`;
  s += `</g>`;
  // bottom vignette to maroon (like the reference)
  s += `<rect y="${H * 0.72}" width="${W}" height="${H * 0.28}" fill="#6e1d1f" opacity="0.35"/>`;
  return s;
}

// ---------------- face parts ----------------
function eyes(cx, cy, sc, o) { // o: {open 0..1, look [x,y], pop}
  const rx = 30 * sc * (o.pop || 1), ry = 38 * sc * (o.pop || 1) * Math.max(0.08, o.open);
  let s = '';
  for (const dx of [-30, 30]) {
    const ex = cx + dx * sc;
    s += ell(ex, cy, rx, ry, '#ffffff', 5);
    if (o.open > 0.25) { const pr = (o.pupil || 9) * sc; s += `<circle cx="${ex + o.look[0] * 12 * sc}" cy="${cy + o.look[1] * 14 * sc}" r="${pr}" fill="${INK}"/>`; }
    if (o.lid) s += `<path d="M${ex - rx},${cy - ry * 0.2} Q${ex},${cy - ry * 1.4} ${ex + rx},${cy - ry * 0.2} L${ex + rx},${cy - ry - 8} L${ex - rx},${cy - ry - 8}Z" fill="${o.lid}" stroke="${INK}" stroke-width="5"/>`;
  }
  return s;
}
function brows(cx, cy, sc, lift, angry) {
  let s = '';
  for (const k of [-1, 1]) {
    const x = cx + k * 32 * sc, y = cy - lift * sc;
    const inner = angry ? 14 : -6;
    s += line([[x - k * 26 * sc, y + inner * sc], [x, y - 8 * sc], [x + k * 24 * sc, y + 2 * sc]], 9 * sc);
  }
  return s;
}
// mouth: shape 'grin' | 'shout' | 'o' | 'flat' | 'yawn'
function mouth(cx, cy, sc, kind, amt = 1) {
  if (kind === 'flat') return line([[cx - 22 * sc, cy], [cx, cy + 4 * sc], [cx + 22 * sc, cy - 2 * sc]], 6 * sc);
  if (kind === 'o') return ell(cx, cy, 16 * sc, 22 * sc * amt, '#4a0f17', 6) + ell(cx, cy + 10 * sc * amt, 9 * sc, 6 * sc * amt, '#c2186b', 0);
  if (kind === 'grin') return `<path d="M${cx - 44 * sc},${cy - 6 * sc} Q${cx},${cy + 60 * sc * amt} ${cx + 44 * sc},${cy - 6 * sc} Z" fill="#4a0f17" stroke="${INK}" stroke-width="6"/>` +
    `<path d="M${cx - 38 * sc},${cy - 2 * sc} Q${cx},${cy + 8 * sc} ${cx + 38 * sc},${cy - 2 * sc} L${cx + 34 * sc},${cy + 8 * sc} Q${cx},${cy + 18 * sc} ${cx - 34 * sc},${cy + 8 * sc}Z" fill="#fff"/>` +
    `<path d="M${cx - 18 * sc},${cy + 34 * sc * amt} Q${cx},${cy + 22 * sc * amt} ${cx + 18 * sc},${cy + 34 * sc * amt} Q${cx},${cy + 44 * sc * amt} ${cx - 18 * sc},${cy + 34 * sc * amt}Z" fill="#c2186b"/>`;
  // shout / yawn: tall open mouth
  const w = (kind === 'yawn' ? 30 : 44) * sc, h = (kind === 'yawn' ? 70 : 78) * sc * amt;
  return `<path d="M${cx - w},${cy} C${cx - w},${cy + h} ${cx + w},${cy + h} ${cx + w},${cy} Q${cx},${cy - 14 * sc} ${cx - w},${cy}Z" fill="#4a0f17" stroke="${INK}" stroke-width="6"/>` +
    `<path d="M${cx - w * 0.8},${cy + 2 * sc} Q${cx},${cy - 6 * sc} ${cx + w * 0.8},${cy + 2 * sc} L${cx + w * 0.7},${cy + 12 * sc} Q${cx},${cy + 6 * sc} ${cx - w * 0.7},${cy + 12 * sc}Z" fill="#fff"/>` +
    `<ellipse cx="${cx}" cy="${cy + h * 0.62}" rx="${w * 0.55}" ry="${h * 0.2}" fill="#c2186b"/>`;
}

// ---------------- Kallu: short, chubby, saffron kurta, dark-blue turban ----------------
const KAL = { skin: '#c98b5b', skinSh: '#a86c43', kurta: '#f08a24', kurtaSh: '#de7a20', sash: '#7a1f2a', dhoti: '#fbf4e6', dhotiSh: '#dccfb8', turban: '#23457a', turbanSh: '#1c3b6b', gold: '#f2c14e' };
function kallu(x, y, P) {
  // P: lean, bob, legL/legR [thigh angle], armL/armR [[elbow],[hand]] rel to shoulder, face {...}, squash, flip
  const c = KAL, sq = P.squash || 1;
  let s = `<g transform="translate(${x} ${y}) scale(${P.flip ? -1 : 1} 1) scale(${1 / Math.sqrt(sq)} ${sq})">`;
  const hipY = -230 + (P.bob || 0);
  // legs (behind body): thigh+shin as one tube to foot
  const leg = (hx, a, knee) => { const k = [hx + Math.sin(rad(a)) * 90, hipY + Math.cos(rad(a)) * 90]; const f = [k[0] + Math.sin(rad(a - knee)) * 100, k[1] + Math.cos(rad(a - knee)) * 100];
    return { k, f, svg: tube([[hx, hipY], k, f], 36, c.dhoti) + shape(ovalPts(f[0] + 22, f[1] + 8, 40, 18), c.skin, 4.5) }; };
  const L = leg(-34, P.legL[0], P.legL[1]), R = leg(34, P.legR[0], P.legR[1]);
  s += L.svg + R.svg;
  // body group with lean
  s += `<g transform="rotate(${P.lean || 0} 0 ${hipY})">`;
  const by = hipY;
  // back arm
  const shL = [-78, by - 150], shR = [78, by - 150];
  const armSvg = (sh, ar, side) => { const e = [sh[0] + ar[0][0], sh[1] + ar[0][1]], h = [e[0] + ar[1][0], e[1] + ar[1][1]];
    return armHand(sh, e, h, 17, c.kurta, c.skin, 0.32); };
  s += armSvg(shL, P.armL, -1);
  // torso: pear shape kurta
  const torso = [[-66, by - 172], [-90, by - 100], [-108, by - 10], [-126, by + 62], [-60, by + 70], [0, by + 74], [60, by + 70], [126, by + 62], [108, by - 10], [90, by - 100], [66, by - 172], [0, by - 184]];
  s += shaded(torso, c.kurta, c.kurtaSh, [[30, by - 200], [130, by - 120], [130, by + 70], [40, by + 70], [70, by - 40]]);
  // belly sash
  s += shape([[-104, by - 40], [0, by - 22], [104, by - 40], [108, by - 8], [0, by + 8], [-108, by - 8]], c.sash, 4.5);
  s += line([[0, by - 150], [0, by - 60]], 4); // placket
  for (const yy of [by - 135, by - 105, by - 75]) s += `<circle cx="0" cy="${yy}" r="5" fill="${c.gold}" stroke="${INK}" stroke-width="2"/>`;
  // head
  const hx = 0, hy = by - 290 + (P.headBob || 0), f = P.face;
  s += `<g transform="rotate(${P.headTilt || 0} ${hx} ${hy + 90})">`;
  s += shape(ovalPts(-118, hy + 40, 26, 34), c.skin, 4.5) + shape(ovalPts(118, hy + 40, 26, 34), c.skin, 4.5); // ears
  s += `<circle cx="-118" cy="${hy + 82}" r="9" fill="none" stroke="${c.gold}" stroke-width="6"/>`;
  s += shape([[-104, hy - 40], [-112, hy + 50], [-84, hy + 136], [0, hy + 168], [84, hy + 136], [112, hy + 50], [104, hy - 40], [0, hy - 70]], c.skin);
  s += shape([[-112, hy - 20], [-118, hy + 40], [-104, hy + 60], [-96, hy + 10]], '#241510') + shape([[112, hy - 20], [118, hy + 40], [104, hy + 60], [96, hy + 10]], '#241510');
  // turban: wrapped bands + top knot
  s += shaded([[-128, hy - 10], [-120, hy - 90], [-60, hy - 140], [0, hy - 150], [60, hy - 140], [120, hy - 90], [128, hy - 10], [0, hy - 36]], c.turban, c.turbanSh, [[40, hy - 170], [150, hy - 100], [150, hy], [60, hy - 30]]);
  s += line([[-122, hy - 40], [-40, hy - 96], [60, hy - 118], [118, hy - 92]], 4) + line([[-120, hy - 70], [-20, hy - 128], [80, hy - 136]], 4);
  s += shape(ovalPts(0, hy - 162, 22, 26), c.turban, 4.5);
  // eyes, brows, nose, moustache, mouth
  s += eyes(hx, hy + 22, 1.05, f);
  s += brows(hx, hy - 16, 1.0, f.browLift || 0, f.angry);
  s += line([[-6, hy + 44], [-24, hy + 82], [-8, hy + 96], [12, hy + 92]], 4.5);
  s += mouth(hx, hy + 118, 1.0, f.mouth, f.mAmt || 1);
  // curled handlebar moustache
  const m = f.mUp || 0;
  for (const k of [-1, 1]) s += `<path d="M${k * 4},${hy + 96} C${k * 26},${hy + 82} ${k * 52},${hy + 92 - m * 0.5} ${k * 68},${hy + 84 - m} C${k * 80},${hy + 76 - m} ${k * 78},${hy + 62 - m} ${k * 68},${hy + 64 - m} C${k * 72},${hy + 72 - m} ${k * 62},${hy + 80 - m} ${k * 50},${hy + 106 - m * 0.5} C${k * 34},${hy + 112} ${k * 14},${hy + 110} ${k * 4},${hy + 106}Z" fill="#1d120e" stroke="${INK}" stroke-width="3"/>`;
  s += `</g>`;
  // front arm
  s += armSvg(shR, P.armR, 1);
  s += `</g></g>`;
  return s;
}

// ---------------- Lallu: tall, thin, maroon kurta, mustard cap ----------------
const LAL = { skin: '#e0a979', skinSh: '#c08658', kurta: '#8e2433', kurtaSh: '#7d1e2d', sash: '#2a1a14', dhoti: '#fbf4e6', cap: '#e2b23a', capSh: '#cf9f2c', broom: '#c9a15a', broomSh: '#9d7a3a' };
function lallu(x, y, P) {
  const c = LAL;
  let s = `<g transform="translate(${x} ${y}) scale(${P.flip ? -1 : 1} 1)">`;
  const hipY = -300 + (P.bob || 0);
  const leg = (hx, a, knee) => { const k = [hx + Math.sin(rad(a)) * 130, hipY + Math.cos(rad(a)) * 130]; const f = [k[0] + Math.sin(rad(a - knee)) * 140, k[1] + Math.cos(rad(a - knee)) * 140];
    return tube([[hx, hipY], k, f], 26, c.dhoti) + shape(ovalPts(f[0] + 20, f[1] + 6, 38, 15), c.skin, 4.5); };
  s += leg(-22, P.legL[0], P.legL[1]) + leg(22, P.legR[0], P.legR[1]);
  s += `<g transform="rotate(${P.lean || 0} 0 ${hipY})">`;
  const by = hipY;
  const shL = [-52, by - 230], shR = [52, by - 230];
  const handAt = (sh, ar) => { const e = [sh[0] + ar[0][0], sh[1] + ar[0][1]]; return [e, [e[0] + ar[1][0], e[1] + ar[1][1]]]; };
  const armSvg = (sh, ar) => { const [e, h] = handAt(sh, ar); return armHand(sh, e, h, 13, c.kurta, c.skin, 0.3); };
  // broom (held by both hands, drawn behind front arm)
  const [, hL] = handAt(shL, P.armL);
  let broom = '';
  if (P.broom) { const b = P.broom; // {x,y,ang} in body space, or free
    const bx = b.x ?? hL[0], byy = b.y ?? hL[1], a = rad(b.ang);
    const tipX = bx + Math.sin(a) * 300, tipY = byy + Math.cos(a) * 300, topX = bx - Math.sin(a) * 90, topY = byy - Math.cos(a) * 90;
    broom = tube([[topX, topY], [tipX, tipY]], 14, c.broom);
    const px = -Math.cos(a), py = Math.sin(a);
    const bristle = [[tipX - px * 24, tipY - py * 24], [tipX + px * 24, tipY + py * 24], [tipX + Math.sin(a) * 130 + px * 70, tipY + Math.cos(a) * 130 + py * 70], [tipX + Math.sin(a) * 140, tipY + Math.cos(a) * 140], [tipX + Math.sin(a) * 130 - px * 70, tipY + Math.cos(a) * 130 - py * 70]];
    broom += shaded(bristle, c.broom, c.broomSh, [[tipX, tipY], [tipX + px * 80, tipY + py * 80 + 160], [tipX + Math.sin(a) * 150, tipY + Math.cos(a) * 150]], 6);
    for (let i = -2; i <= 2; i++) broom += line([[tipX + px * i * 8, tipY + py * i * 8], [tipX + Math.sin(a) * 120 + px * i * 26, tipY + Math.cos(a) * 120 + py * i * 26]], 3);
  }
  if (P.broom && !P.broom.free) s += broom;
  s += armSvg(shL, P.armL);
  const torso = [[-48, by - 252], [-60, by - 150], [-68, by - 20], [-84, by + 64], [0, by + 72], [84, by + 64], [68, by - 20], [60, by - 150], [48, by - 252], [0, by - 262]];
  s += shaded(torso, c.kurta, c.kurtaSh, [[18, by - 280], [90, by - 200], [90, by + 70], [20, by + 70], [40, by - 80]]);
  s += shape([[-64, by - 60], [0, by - 48], [64, by - 60], [66, by - 34], [0, by - 22], [-66, by - 34]], c.sash, 4.5);
  s += line([[0, by - 230], [0, by - 140]], 4);
  // long neck + head (long face, droopy eyes)
  const hy = by - 370 + (P.headBob || 0), f = P.face;
  s += `<g transform="rotate(${P.headTilt || 0} 0 ${hy + 120})">`;
  s += tube([[0, by - 250], [0, hy + 110]], 34, c.skin, 'butt');
  s += shape(ovalPts(-82, hy + 30, 20, 30), c.skin, 4.5) + shape(ovalPts(82, hy + 30, 20, 30), c.skin, 4.5);
  s += shape([[-76, hy - 50], [-84, hy + 40], [-64, hy + 120], [0, hy + 152], [64, hy + 120], [84, hy + 40], [76, hy - 50], [0, hy - 70]], c.skin);
  // cap (rounded pillbox with band)
  s += shaded([[-80, hy - 30], [-74, hy - 92], [0, hy - 112], [74, hy - 92], [80, hy - 30], [0, hy - 42]], c.cap, c.capSh, [[30, hy - 130], [110, hy - 100], [110, hy - 10], [40, hy - 40]]);
  s += line([[-78, hy - 52], [0, hy - 64], [78, hy - 52]], 5);
  s += eyes(0, hy + 12, 0.85, f);
  s += brows(0, hy - 22, 0.8, f.browLift || 0, f.angry);
  // long droopy nose
  s += line([[-2, hy + 30], [-18, hy + 84], [-10, hy + 100], [14, hy + 96]], 4.5);
  // pencil moustache
  s += line([[-30, hy + 108], [0, hy + 104], [30, hy + 108]], 6, '#241510');
  s += mouth(0, hy + 122, 0.8, f.mouth, f.mAmt || 1);
  s += `</g>`;
  s += armSvg(shR, P.armR);
  s += `</g>`;
  if (P.broom && P.broom.free) s += broom;
  s += `</g>`;
  return s;
}

// slim arm + cartoon hand (4 fingers), drawn as ink pass then colour pass so it reads as one smooth shape
function armHand(sh, e, h, w, sleeveCol, skin, sleeveLen = 0.45, open = 1, fwd = [0, 1]) {
  const ang = Math.atan2(h[1] - e[1], h[0] - e[0]);
  const dir = [Math.cos(ang), Math.sin(ang)], nrm = [-dir[1], dir[0]];
  const pc = [h[0] + dir[0] * 16, h[1] + dir[1] * 16];
  const fingers = [];
  for (let i = 0; i < 4; i++) { const spread = (i - 1.5) * (0.22 + 0.18 * open); const fa = ang + spread; const L = 24 - Math.abs(i - 1.5) * 3;
    const b = [pc[0] + nrm[0] * (i - 1.5) * 6, pc[1] + nrm[1] * (i - 1.5) * 6];
    fingers.push([b, [b[0] + Math.cos(fa) * L, b[1] + Math.sin(fa) * L]]); }
  const thumbA = ang - 1.1; const tb = [h[0] + nrm[0] * -8, h[1] + nrm[1] * -8];
  const thumb = [tb, [tb[0] + Math.cos(thumbA) * 18, tb[1] + Math.sin(thumbA) * 18]];
  const sl = [lerp(sh[0], e[0], 1), lerp(sh[1], e[1], 1)];
  const skinArm = smooth([sh, e, h], false);
  const sleeve = smooth([sh, [lerp(sh[0], e[0], sleeveLen * 2), lerp(sh[1], e[1], sleeveLen * 2)]], false);
  const st = (d, wd, col, cap = 'round') => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${wd}" stroke-linecap="${cap}" stroke-linejoin="round"/>`;
  const fp = fingers.map(f => smooth(f, false)); const tp = smooth(thumb, false);
  let out = '';
  out += st(skinArm, w + OL * 2, INK) + fp.map(d => st(d, 9 + OL * 2, INK)).join('') + st(tp, 9 + OL * 2, INK) + ell(pc[0], pc[1], 15 + OL, 13 + OL, INK, 0, ang * 57.3);
  out += st(skinArm, w, skin) + fp.map(d => st(d, 9, skin)).join('') + st(tp, 9, skin) + ell(pc[0], pc[1], 15, 13, skin, 0, ang * 57.3);
  if (sleeveCol) out += st(sleeve, w + 14 + OL * 2, INK, 'butt') + st(sleeve, w + 14, sleeveCol, 'butt');
  return out;
}

// motion lines and dust
function swoosh(x, y, dir, a) {
  if (a <= 0) return '';
  let s = `<g opacity="${a}">`;
  for (const [dy, len] of [[-40, 90], [0, 130], [40, 80]]) s += line([[x, y + dy], [x - dir * len * 0.5, y + dy - 6], [x - dir * len, y + dy]], 6, '#f6e7d0');
  return s + '</g>';
}
function dust(x, y, t) {
  if (t <= 0 || t >= 1) return '';
  let s = `<g opacity="${(1 - t) * 0.9}">`;
  for (const [dx, r] of [[-40, 26], [0, 34], [42, 24]]) s += `<circle cx="${x + dx * (1 + t)}" cy="${y - 10 - t * 30}" r="${r * (0.6 + t)}" fill="#f1d9c0" stroke="${INK}" stroke-width="4"/>`;
  return s + '</g>';
}
function caption(txt, t) {
  if (t <= 0) return '';
  const sc = backOut(clamp(t, 0, 1));
  return `<g transform="translate(540 330) scale(${sc}) rotate(-4)">
    <rect x="-430" y="-78" width="860" height="140" rx="34" fill="#fff4d6" stroke="${INK}" stroke-width="10"/>
    <text x="0" y="24" text-anchor="middle" font-family="Inter" font-weight="800" font-size="64" fill="#8e2433">Surya dev aa rahe hain!</text></g>`;
}
function burst(x, y, t) { // shock lines around head
  if (t <= 0 || t >= 1) return '';
  let s = `<g opacity="${1 - t}">`;
  for (let i = 0; i < 9; i++) { const a = rad(-160 + i * 17.5); const r1 = 190 + t * 40, r2 = 250 + t * 60;
    s += line([[x + Math.cos(a) * r1, y + Math.sin(a) * r1], [x + Math.cos(a) * r2, y + Math.sin(a) * r2]], 8, '#fff4d6'); }
  return s + '</g>';
}

// ---------------- the shot ----------------
const BG = background();
function frame(t) {
  CID = 0;
  // camera: slow push in, small shake on the shout
  const push = 1 + 0.06 * ease(seg(t, 0, DUR));
  const shk = t > 1.7 && t < 2.1 ? Math.sin(t * 90) * 8 * (2.1 - t) / 0.4 : 0;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
  s += `<g transform="translate(${540 + shk} 1100) scale(${push}) translate(-540 -1100)">`;
  s += BG;
  // ground shadows
  // --- Kallu runs in from the left 0..1.5, skids to stop 1.5..1.75, shouts 1.75..
  const run = seg(t, 0, 1.5), kx = lerp(-300, 345, easeOut(run)) + (t > 1.5 ? 18 * Math.sin(seg(t, 1.5, 1.75) * Math.PI) : 0);
  const ky = 1720;
  let KP;
  if (t < 1.5) {
    const ph = t * 11; const sw = Math.sin(ph);
    KP = { lean: 14, bob: -Math.abs(Math.cos(ph)) * 26, legL: [35 * sw, 50 + 30 * Math.max(0, sw)], legR: [-35 * sw, 50 + 30 * Math.max(0, -sw)],
      armL: [[-60 * sw, 60], [40, 50]], armR: [[60 * sw, 60], [40, -10]], headBob: Math.cos(ph * 2) * 5,
      face: { open: 1, look: [1, 0], mouth: 'shout', mAmt: 0.7, browLift: 18, pop: 1.0 } };
  } else if (t < 1.75) { // skid / anticipation squash
    const k = seg(t, 1.5, 1.75);
    KP = { lean: lerp(14, -10, k), bob: 10 * k, squash: 1 - 0.1 * Math.sin(k * Math.PI), legL: [40, 10], legR: [-20, 20], armL: [[-40, 50], [-30, 40]], armR: [[50, 40], [40, 30]],
      face: { open: 1, look: [0.6, 0], mouth: 'o', mAmt: 0.8, browLift: 20 } };
  } else { // shout: arms up, big mouth, shaking
    const k = backOut(seg(t, 1.75, 2.0)); const jit = Math.sin(t * 40) * 3;
    KP = { lean: -6 + jit * 0.3, bob: 0, squash: 1 + 0.04 * Math.sin(seg(t, 1.75, 2.0) * Math.PI), legL: [18, 6], legR: [-18, 6],
      armL: [[lerp(-40, -70, k), lerp(50, -60, k)], [lerp(-30, -40, k), lerp(40, -80, k)]], armR: [[lerp(50, 70, k), lerp(40, -60, k)], [lerp(40, 30, k), lerp(30, -90, k)]],
      headTilt: jit * 0.6, face: { open: 1, look: [0.8, -0.2], mouth: 'shout', mAmt: lerp(0.8, 1.15, k), browLift: 26, pop: 1.08, mUp: 14 } };
  }
  // --- Lallu sweeping lazily at right, then startled at 1.85, broom falls
  const lx = 830, ly = 1560;
  let LP;
  const sweep = Math.sin(t * 3.2);
  if (t < 1.85) {
    const yawn = seg(t, 0.2, 1.2);
    LP = { lean: 4, legL: [8, 0], legR: [-6, 0], armL: [[-30 + sweep * 10, 100], [20 + sweep * 30, 90]], armR: [[-40, 110], [-10 + sweep * 30, 70]],
      broom: { ang: 20 + sweep * 18 }, headTilt: 6 + Math.sin(t * 2) * 2,
      face: { open: 0.35, look: [0, 0.6], lid: LAL.skin, mouth: yawn > 0 && yawn < 1 ? 'yawn' : 'flat', mAmt: Math.sin(yawn * Math.PI), browLift: 0 } };
  } else {
    const k = backOut(seg(t, 1.85, 2.05)); const fall = seg(t, 1.95, 2.6);
    LP = { lean: lerp(4, -8, k), bob: -40 * Math.sin(seg(t, 1.85, 2.2) * Math.PI), legL: [lerp(8, 20, k), 10], legR: [lerp(-6, -20, k), 10],
      armL: [[-60, lerp(100, -50, k)], [-30, lerp(90, -70, k)]], armR: [[60, lerp(110, -40, k)], [30, lerp(70, -80, k)]], headTilt: -4,
      broom: { free: true, x: lerp(40, 150, fall), y: lerp(-360, -45, fall * fall), ang: lerp(-20, -86, fall * fall) },
      face: { open: 1, look: [-1, 0], mouth: 'o', mAmt: lerp(0.5, 1.2, k), browLift: 30, pop: 1.15 } };
  }
  const shadow = (x, y, w) => `<ellipse cx="${x}" cy="${y}" rx="${w}" ry="22" fill="#3a0d10" opacity="0.35"/>`;
  s += shadow(kx, ky + 8, 180) + shadow(lx, ly + 8, 140);
  s += `<g transform="translate(${lx} ${ly}) scale(1.3) translate(${-lx} ${-ly})">` + lallu(lx, ly, LP) + '</g>';
  s += `<g transform="translate(${kx} ${ky}) scale(1.4) translate(${-kx} ${-ky})">` + kallu(kx, ky, KP) + '</g>';
  if (t < 1.5) s += swoosh(kx - 140, ky - 200, 1, 0.9);
  s += dust(kx - 60, ky, seg(t, 1.5, 2.1));
  s += burst(kx, ky - 720, seg(t, 1.75, 2.3)) + burst(lx, ly - 880, seg(t, 1.9, 2.4));
  s += `</g>`;
  s += caption('', seg(t, 1.85, 2.15));
  // TT tag
  s += `<text x="1040" y="1880" text-anchor="end" font-family="Inter" font-weight="700" font-size="34" fill="#fff4d6" opacity="0.85">@tarottalkbysakshi</text>`;
  return s + `</svg>`;
}

function png(svg, out) {
  const r = new Resvg(svg, { fitTo: { mode: 'width', value: W }, font: { loadSystemFonts: true, defaultFontFamily: 'Inter' } });
  fs.writeFileSync(out, r.render().asPng());
}

const [, , mode, a, b] = process.argv;
if (mode === 'still') png(frame(parseFloat(a)), b);
else if (mode === 'svg') fs.writeFileSync(b, frame(parseFloat(a)));
else if (mode === 'frames') {
  fs.mkdirSync(a, { recursive: true });
  const n = Math.round(DUR * FPS);
  for (let i = 0; i < n; i++) { const t = Math.floor(i / 2) * 2 / FPS; // on twos
    png(frame(t), path.join(a, `f${String(i).padStart(4, '0')}.png`)); }
}
