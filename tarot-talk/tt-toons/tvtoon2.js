// TT Toons v3: Indian TV-comedy 2D cartoon drawn in code.
// Built from measured reference frames: 3/4 bean heads (head ~45% of height), tapered black ink
// (thin 2px .. 7px, heavier on the shadow side), one soft-value cel shade, noodle arms with big
// sausage-finger hands, bell kurtas, baggy pajamas, painted soft-focus palace background.
// node tvtoon2.js still <t> out.png | frames <dir>
const fs = require('fs');
const path = require('path');
const NM = path.join(__dirname, '../cartoon-puppet/node_modules');
const { Resvg } = require(path.join(NM, '@resvg/resvg-js'));
const { getStroke } = require(path.join(NM, 'perfect-freehand'));

const W = 1080, H = 1920, FPS = 24, DUR = 4.2;
const INK = '#0f0b0a';
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => { t = clamp(t); return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; };
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const backOut = t => { t = clamp(t); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const seg = (t, a, b) => clamp((t - a) / (b - a));
const rad = d => d * Math.PI / 180;
const f1 = n => n.toFixed(1);

// ---------- geometry ----------
function catmull(pts, n = 8, closed = true) {
  const out = [], N = pts.length, segs = closed ? N : N - 1;
  const P = i => closed ? pts[(i + N) % N] : pts[clamp(i, 0, N - 1)];
  for (let s = 0; s < segs; s++) {
    const p0 = P(s - 1), p1 = P(s), p2 = P(s + 1), p3 = P(s + 2);
    for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3))); }
  }
  if (!closed) out.push(pts[N - 1].slice());
  return out;
}
const poly = pts => 'M' + pts.map(p => f1(p[0]) + ' ' + f1(p[1])).join(' L') + 'Z';
const open = pts => 'M' + pts.map(p => f1(p[0]) + ' ' + f1(p[1])).join(' L');
function strokePath(o) {
  if (o.length < 2) return '';
  let d = `M${f1(o[0][0])} ${f1(o[0][1])} Q`;
  for (let i = 0; i < o.length; i++) { const [x0, y0] = o[i], [x1, y1] = o[(i + 1) % o.length]; d += `${f1(x0)} ${f1(y0)} ${f1((x0 + x1) / 2)} ${f1((y0 + y1) / 2)} `; }
  return d + 'Z';
}
const LIGHT = [0.55, 0.83]; // shadow side = lower right
// closed outline, variable width: heavier where the outward normal faces away from the light
function inkClosed(pts, size = 6.5) {
  let A = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; A += a[0] * b[1] - b[0] * a[1]; }
  const sgn = A > 0 ? 1 : -1;
  const pr = pts.map((p, i) => { const a = pts[(i - 1 + pts.length) % pts.length], b = pts[(i + 1) % pts.length];
    let tx = b[0] - a[0], ty = b[1] - a[1]; const L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L;
    const nx = ty * sgn, ny = -tx * sgn; const d = nx * LIGHT[0] + ny * LIGHT[1];
    return [p[0], p[1], clamp(0.28 + 0.72 * clamp(d * 0.9 + 0.35))]; });
  const ring = pr.concat(pr.slice(0, 3));
  const o = getStroke(ring, { size, thinning: 0.75, smoothing: 0.5, streamline: 0, simulatePressure: false, last: true });
  return `<path d="${strokePath(o)}" fill="${INK}"/>`;
}
// open line, tapered ends
function inkLine(ctrl, size = 4, { taper = 0.3, n = 8, col = INK } = {}) {
  const pts = catmull(ctrl, n, false);
  let L = 0; for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  const o = getStroke(pts.map(p => [p[0], p[1], 0.8]), { size, thinning: 0.4, smoothing: 0.5, streamline: 0, simulatePressure: false, last: true,
    start: { taper: L * taper, cap: true }, end: { taper: L * taper, cap: true } });
  return `<path d="${strokePath(o)}" fill="${col}"/>`;
}
let CID = 0;
// a filled part: fill, optional hard shade (clipped), variable ink outline
function part(ctrl, fill, { shade, shadeCtrl, ink = 6.5, n = 8 } = {}) {
  const pts = catmull(ctrl, n, true);
  let s = `<path d="${poly(pts)}" fill="${fill}"/>`;
  if (shade && shadeCtrl) { const id = 'k' + (CID++);
    s += `<clipPath id="${id}"><path d="${poly(pts)}"/></clipPath><path clip-path="url(#${id})" d="${poly(catmull(shadeCtrl, 8, true))}" fill="${shade}"/>`; }
  if (ink) s += inkClosed(pts, ink);
  return s;
}
const ov = (cx, cy, rx, ry, rot = 0, n = 14) => Array.from({ length: n }, (_, i) => { const a = i / n * 6.2832, x = Math.cos(a) * rx, y = Math.sin(a) * ry, r = rad(rot); return [cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]; });
// two-bone IK
function ik(S, T, l1, l2, bend = 1) {
  const dx = T[0] - S[0], dy = T[1] - S[1]; let d = Math.hypot(dx, dy); d = clamp(d, 1, l1 + l2 - 0.5);
  const a = Math.atan2(dy, dx); const c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1); const b = Math.acos(c) * bend;
  const E = [S[0] + Math.cos(a - b) * l1, S[1] + Math.sin(a - b) * l1];
  const Tt = [S[0] + Math.cos(a) * d, S[1] + Math.sin(a) * d];
  return [E, Tt];
}
// tapered limb outline polygon along a polyline (w0 at start -> w1 at end)
function limbPoly(chain, w0, w1) {
  const c = catmull(chain, 10, false); const L = [], R = [];
  for (let i = 0; i < c.length; i++) { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)];
    let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
    const w = lerp(w0, w1, i / (c.length - 1)) / 2; L.push([c[i][0] - ty * w, c[i][1] + tx * w]); R.push([c[i][0] + ty * w, c[i][1] - tx * w]); }
  return L.concat(R.reverse());
}
// cartoon hand: palm + 4 sausage fingers + thumb, as one silhouette (ink pass then colour pass)
function handParts(W0, ang, s, open = 1, curl = 0) {
  const d = [Math.cos(ang), Math.sin(ang)], nr = [-d[1], d[0]];
  const P = (u, v) => [W0[0] + d[0] * u * s + nr[0] * v * s, W0[1] + d[1] * u * s + nr[1] * v * s];
  const palm = ov(...P(20, 0), 22 * s, 19 * s, ang * 57.3, 12);
  const fingers = [];
  for (let i = 0; i < 4; i++) { const v = (i - 1.5) * 9; const spread = (i - 1.5) * 0.16 * open; const L = (34 - Math.abs(i - 1.5) * 5) * (1 - curl * 0.5);
    const b = P(30, v); const fa = ang + spread + curl * 0.9; const m = [b[0] + Math.cos(fa) * L * 0.55 * s, b[1] + Math.sin(fa) * L * 0.55 * s];
    const fa2 = fa + curl * 1.0 + 0.1 * open; const tip = [m[0] + Math.cos(fa2) * L * 0.5 * s, m[1] + Math.sin(fa2) * L * 0.5 * s];
    fingers.push([b, m, tip]); }
  const tb = P(16, -16); const ta = ang - 0.9 * open - 0.3; const thumb = [tb, [tb[0] + Math.cos(ta) * 16 * s, tb[1] + Math.sin(ta) * 16 * s], [tb[0] + Math.cos(ta + 0.4) * 30 * s, tb[1] + Math.sin(ta + 0.4) * 30 * s]];
  return { palm, fingers, thumb, fw: 15 * s };
}
function armSvg(S, T, l1, l2, bend, skin, skinSh, w0, w1, hs, handAng, open = 1, curl = 0) {
  const [E, Hh] = ik(S, T, l1, l2, bend);
  const a = handAng ?? Math.atan2(Hh[1] - E[1], Hh[0] - E[0]);
  const hp = handParts(Hh, a, hs, open, curl);
  const arm = limbPoly([S, E, Hh], w0, w1);
  const st = (pts, w, col) => `<path d="${open_(pts)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const fp = hp.fingers.map(f => catmull(f, 6, false));
  const tp = catmull(hp.thumb, 6, false);
  const O = 5.5;
  let s = '';
  // ink pass
  s += `<path d="${poly(arm)}" fill="${INK}" stroke="${INK}" stroke-width="${O * 2}" stroke-linejoin="round"/>`;
  s += fp.map(f => st(f, hp.fw + O * 2, INK)).join('') + st(tp, hp.fw * 0.95 + O * 2, INK);
  s += `<path d="${poly(hp.palm)}" fill="${INK}" stroke="${INK}" stroke-width="${O * 2}"/>`;
  // colour pass
  s += `<path d="${poly(arm)}" fill="${skin}"/>`;
  s += fp.map(f => st(f, hp.fw, skin)).join('') + st(tp, hp.fw * 0.95, skin);
  s += `<path d="${poly(hp.palm)}" fill="${skin}"/>`;
  // soft shade strip along the underside of the arm
  const sh = limbPoly([S, E, Hh].map((p, i) => [p[0] + 0, p[1] + (i ? w1 * 0.22 : w0 * 0.22)]), w0 * 0.45, w1 * 0.4);
  s += `<path d="${poly(sh)}" fill="${skinSh}" opacity="0.55"/>`;
  // finger separation lines
  for (let i = 1; i < 4; i++) { const b = hp.fingers[i][0], pb = hp.fingers[i - 1][0]; const mid = [(b[0] + pb[0]) / 2, (b[1] + pb[1]) / 2];
    s += inkLine([[mid[0] - Math.cos(a) * 4, mid[1] - Math.sin(a) * 4], [mid[0] + Math.cos(a) * 12 * hs, mid[1] + Math.sin(a) * 12 * hs]], 2.4, { taper: 0.4 }); }
  return s;
}
function open_(pts) { return open(pts); }

// ---------- faces (local head space, facing right; head centre 0,0, ~ 230 px tall at scale 1) ----------
function eyePair(face, ex, ey, sc) {
  // near eye bigger, far eye overlaps toward the profile edge
  const E = [[ex, ey, 27 * sc, 33 * sc], [ex + 44 * sc, ey - 2 * sc, 22 * sc, 30 * sc]];
  let s = '';
  const kind = face.eyes || 'wide';
  for (const [x, y, rx, ry] of E) {
    if (kind === 'squint') { s += inkLine([[x - rx, y + 4], [x, y - ry * 0.25], [x + rx * 0.9, y - 4]], 6); s += inkLine([[x - rx * 0.6, y + ry * 0.35], [x + rx * 0.6, y + ry * 0.25]], 3); continue; }
    if (kind === 'shut') { s += inkLine([[x - rx, y], [x, y + ry * 0.35], [x + rx, y]], 6); continue; }
    const k = kind === 'droopy' ? 0.62 : 1;
    const pts = catmull(ov(x, y, rx * (face.pop || 1), ry * (face.pop || 1)), 6, true);
    s += `<path d="${poly(pts)}" fill="#fffdf6"/>`;
    const px = x + (face.look ? face.look[0] : 0.5) * rx * 0.45, py = y + (face.look ? face.look[1] : 0) * ry * 0.4 + (kind === 'droopy' ? ry * 0.2 : 0);
    s += `<ellipse cx="${f1(px)}" cy="${f1(py)}" rx="${f1(8.5 * sc)}" ry="${f1(10.5 * sc)}" fill="${INK}"/>`;
    s += `<circle cx="${f1(px + 3 * sc)}" cy="${f1(py - 4 * sc)}" r="${f1(2.6 * sc)}" fill="#fff"/>`;
    if (kind === 'droopy') { // heavy lid
      const lid = [[x - rx - 3, y - ry - 6], [x + rx + 3, y - ry - 6], [x + rx + 3, y - ry * (2 * k - 1)], [x, y - ry * (2 * k - 1) + 6], [x - rx - 3, y - ry * (2 * k - 1)]];
      const id = 'k' + (CID++);
      s += `<clipPath id="${id}"><path d="${poly(pts)}"/></clipPath><path clip-path="url(#${id})" d="${poly(lid)}" fill="${face.lidCol}"/>`;
      s += inkLine([[x - rx, y - ry * (2 * k - 1) + 2], [x, y - ry * (2 * k - 1) + 8], [x + rx, y - ry * (2 * k - 1) + 2]], 4.5);
    }
    s += inkClosed(pts, 5.5);
  }
  return s;
}
function browPair(face, ex, ey, sc) {
  const t = face.brow || 'up'; let s = '';
  for (const [x, w] of [[ex, 30], [ex + 46, 24]]) {
    const y = ey - 46 * sc - (face.browLift || 0);
    let c;
    if (t === 'angry') c = [[x - w, y - 8], [x, y + 2], [x + w * 0.8, y + 14]];
    else if (t === 'worry') c = [[x - w, y + 10], [x - w * 0.1, y - 4], [x + w * 0.8, y - 10]];
    else c = [[x - w, y + 4], [x, y - 8], [x + w * 0.8, y - 2]];
    s += inkLine(c.map(p => [p[0] * 1, p[1]]), 6.5 * sc, { taper: 0.35 });
  }
  return s;
}
function mouthSvg(face, mx, my, sc) {
  const m = face.mouth || 'flat', a = face.amt ?? 1;
  const red = '#4d0c16', tongue = '#c8176e';
  if (m === 'flat') return inkLine([[mx - 22 * sc, my], [mx, my + 4 * sc], [mx + 18 * sc, my - 3 * sc]], 4.5);
  if (m === 'smirk') return inkLine([[mx - 24 * sc, my + 2], [mx, my + 8 * sc], [mx + 22 * sc, my - 8 * sc]], 4.5);
  if (m === 'grit') { const pts = catmull([[mx - 40 * sc, my - 6 * sc], [mx, my - 12 * sc], [mx + 34 * sc, my - 4 * sc], [mx + 30 * sc, my + 14 * sc], [mx - 2, my + 20 * sc], [mx - 36 * sc, my + 12 * sc]], 6, true);
    return `<path d="${poly(pts)}" fill="#fffdf6"/>` + inkLine([[mx - 38 * sc, my + 3 * sc], [mx, my + 4 * sc], [mx + 32 * sc, my + 5 * sc]], 3) + inkClosed(pts, 5.5); }
  // open mouths: 'shout' big D, 'o', 'grin', 'yawn'
  let ctrl;
  if (m === 'o') ctrl = ov(mx, my + 10 * sc * a, 16 * sc, 22 * sc * a, 0, 10);
  else if (m === 'grin') ctrl = [[mx - 42 * sc, my - 8 * sc], [mx, my - 2 * sc], [mx + 36 * sc, my - 14 * sc], [mx + 22 * sc, my + 34 * sc * a], [mx - 10 * sc, my + 42 * sc * a], [mx - 34 * sc, my + 18 * sc * a]];
  else if (m === 'yawn') ctrl = ov(mx, my + 22 * sc * a, 20 * sc, 34 * sc * a, 0, 10);
  else ctrl = [[mx - 46 * sc, my - 10 * sc], [mx - 4 * sc, my - 4 * sc], [mx + 36 * sc, my - 14 * sc], [mx + 28 * sc, my + 40 * sc * a], [mx - 6 * sc, my + 64 * sc * a], [mx - 38 * sc, my + 36 * sc * a]];
  const pts = catmull(ctrl, 6, true); const id = 'k' + (CID++);
  let s = `<path d="${poly(pts)}" fill="${red}"/><clipPath id="${id}"><path d="${poly(pts)}"/></clipPath><g clip-path="url(#${id})">`;
  if (m !== 'o' && m !== 'yawn') s += `<path d="M${f1(mx - 60 * sc)} ${f1(my - 30 * sc)} L${f1(mx + 50 * sc)} ${f1(my - 30 * sc)} L${f1(mx + 50 * sc)} ${f1(my + 2 * sc)} Q${f1(mx)} ${f1(my + 10 * sc)} ${f1(mx - 60 * sc)} ${f1(my + 4 * sc)}Z" fill="#fffdf6"/>`;
  s += `<ellipse cx="${f1(mx - 4 * sc)}" cy="${f1(my + (m === 'o' ? 26 : m === 'yawn' ? 48 : 58) * sc * a)}" rx="${f1(30 * sc)}" ry="${f1(20 * sc * a)}" fill="${tongue}"/></g>`;
  return s + inkClosed(pts, 5.5);
}

// ---------- characters ----------
const KAL = { skin: '#d8955f', skinSh: '#b8733f', kurta: '#f0892a', kurtaSh: '#cf6c19', sash: '#7c1d2c', sashSh: '#5d1220', pj: '#f7f2ea', pjSh: '#d9d2c6', turban: '#25508d', turbanSh: '#1a3a6a', hair: '#1c110c', gold: '#f2c335' };
const LAL = { skin: '#e5b07f', skinSh: '#c98f5d', kurta: '#9b2638', kurtaSh: '#771a2a', sash: '#2a1d17', sashSh: '#170f0b', pj: '#f7f2ea', pjSh: '#d9d2c6', cap: '#e8b73c', capSh: '#c4922a', hair: '#1c110c', gold: '#f2c335' };

// Kallu: short, round, bean head pushed forward, dark-blue pagdi, saffron sleeveless kurta
function kallu(P) {
  const c = KAL; let s = '';
  const hip = [0, -150 + (P.bob || 0)];
  // legs (baggy pajama) + feet
  const leg = (dx, k) => { const top = [hip[0] + dx, hip[1] + 10]; const foot = [dx * 0.9 + (k.fx || 0), -(k.lift || 0)];
    const knee = [(top[0] + foot[0]) / 2 + (k.kx || 0), (top[1] + foot[1]) / 2];
    let r = part(limbPoly([top, knee, [foot[0], foot[1] - 22]], 66, 48).filter((_, i, a) => i % 2 === 0), c.pj, { shade: c.pjSh, shadeCtrl: [[top[0] + 10, top[1] - 20], [top[0] + 60, top[1]], [foot[0] + 40, foot[1]], [foot[0] + 8, foot[1] - 20]] });
    r += part([[foot[0] - 22, foot[1] - 22], [foot[0] + 20, foot[1] - 26], [foot[0] + 52, foot[1] - 12], [foot[0] + 48, foot[1] + 2], [foot[0] - 20, foot[1] + 2]], c.skin, { shade: c.skinSh, shadeCtrl: [[foot[0] - 30, foot[1] - 6], [foot[0] + 60, foot[1] - 6], [foot[0] + 60, foot[1] + 10], [foot[0] - 30, foot[1] + 10]], ink: 5 });
    return r; };
  s += leg(-34, P.legB || {}) + leg(30, P.legF || {});
  // body (rotates about hip)
  s += `<g transform="rotate(${P.lean || 0} ${hip[0]} ${hip[1]})">`;
  const sh = [hip[0] + 18, hip[1] - 168];
  // back arm
  const shB = [sh[0] - 44, sh[1] + 30];
  s += armSvg(shB, P.handB, 70, 72, P.bendB ?? -1, c.skin, c.skinSh, 30, 20, 1.0, P.handAngB, P.openB ?? 1, P.curlB || 0);
  // kurta bell
  const ky = hip[1];
  const kurta = [[sh[0] - 30, sh[1] - 8], [sh[0] - 70, sh[1] + 40], [hip[0] - 92, ky - 30], [hip[0] - 120, ky + 44], [hip[0] - 60, ky + 56], [hip[0] + 10, ky + 52], [hip[0] + 70, ky + 58], [hip[0] + 116, ky + 40], [hip[0] + 98, ky - 40], [sh[0] + 70, sh[1] + 40], [sh[0] + 40, sh[1] - 6], [sh[0], sh[1] - 16]];
  s += part(kurta, c.kurta, { shade: c.kurtaSh, shadeCtrl: [[hip[0] - 140, sh[1]], [hip[0] - 40, sh[1] + 40], [hip[0] - 66, ky - 20], [hip[0] - 40, ky + 80], [hip[0] - 160, ky + 80]] });
  // gently jagged hem line (cloth)
  s += inkLine([[hip[0] - 50, ky + 54], [hip[0] - 40, ky + 34], [hip[0] - 30, ky + 54]], 3);
  // sash band
  s += part([[hip[0] - 104, ky - 34], [hip[0], ky - 22], [hip[0] + 104, ky - 40], [hip[0] + 108, ky - 12], [hip[0], ky + 2], [hip[0] - 110, ky - 6]], c.sash, { shade: c.sashSh, shadeCtrl: [[hip[0] - 120, ky - 50], [hip[0] - 60, ky - 50], [hip[0] - 70, ky + 10], [hip[0] - 120, ky + 10]], ink: 5.5 });
  // head
  const hc = [sh[0] + 26 + (P.headDx || 0), sh[1] - 118 + (P.headDy || 0)];
  s += `<g transform="translate(${f1(hc[0])} ${f1(hc[1])}) rotate(${P.headRot || 0}) scale(${P.headSq ? 1 / P.headSq : 1} ${P.headSq || 1})">`;
  s += kalluHead(P.face || {});
  s += `</g>`;
  // front arm
  const shF = [sh[0] + 40, sh[1] + 36];
  s += armSvg(shF, P.handF, 72, 74, P.bendF ?? 1, c.skin, c.skinSh, 32, 21, 1.05, P.handAngF, P.openF ?? 1, P.curlF || 0);
  s += `</g>`;
  return s;
}
function kalluHead(face) {
  const c = KAL; let s = '';
  // hair at the nape
  s += part([[-70, -10], [-112, 30], [-124, 78], [-100, 70], [-84, 96], [-60, 60]], c.hair, { ink: 5 });
  // ear
  // bean head: big cranium, face pushed forward, soft jowl
  const head = [[-80, -60], [-30, -112], [50, -112], [104, -70], [124, -10], [130, 50], [112, 104], [60, 130], [0, 128], [-56, 104], [-86, 50]];
  s += part(head, c.skin, { shade: c.skinSh, shadeCtrl: [[-120, 0], [-60, -20], [-40, 60], [10, 104], [80, 112], [120, 96], [120, 160], [-120, 160]] });
  s += part(ov(-52, 24, 22, 30, -10), c.skin, { shade: c.skinSh, shadeCtrl: ov(-44, 30, 14, 22, -10), ink: 5 });
  s += inkLine([[-50, 12], [-58, 26], [-48, 38]], 3);
  s += `<circle cx="-56" cy="${66}" r="10" fill="none" stroke="${c.gold}" stroke-width="7"/>` + inkLine([[-66, 60], [-62, 76], [-50, 78]], 2.2);
  // pagdi: wrapped dome sitting on the back of the head + tail knot
  const tur = [[-96, -24], [-104, -80], [-60, -140], [10, -158], [80, -136], [114, -86], [110, -48], [40, -64], [-30, -52]];
  s += part(tur, c.turban, { shade: c.turbanSh, shadeCtrl: [[-130, -60], [-60, -40], [20, -50], [120, -40], [120, 20], [-130, 20]] });
  s += inkLine([[-90, -66], [-20, -104], [70, -110], [108, -80]], 3.2) + inkLine([[-70, -112], [0, -138], [70, -126]], 3.2);
  s += part([[-92, -110], [-122, -128], [-128, -96], [-102, -88]], c.turban, { shade: c.turbanSh, shadeCtrl: [[-140, -110], [-110, -100], [-110, -80], [-140, -80]], ink: 5 });
  // face features
  s += eyePair(face, 52, -12, 1);
  s += browPair(face, 52, -12, 1);
  // nose: bulb jutting past the profile
  s += part([[96, -6], [126, 2], [146, 22], [140, 44], [116, 48], [102, 30]], c.skin, { shade: c.skinSh, shadeCtrl: [[110, 34], [150, 30], [150, 60], [110, 60]], ink: 5.5 });
  // mouth then moustache on top
  s += mouthSvg(face, 92, 84, 1);
  const mu = face.mUp || 0;
  for (const [k, ox] of [[-1, 112], [1, 116]]) {
    const pts = k < 0 ? [[ox, 54], [82, 58 - mu * 0.4], [48, 66 - mu * 0.6], [30, 52 - mu], [38, 38 - mu], [44, 50 - mu], [70, 46], [106, 44]]
                      : [[ox, 52], [140, 52 - mu * 0.3], [160, 44 - mu * 0.8], [166, 28 - mu], [156, 26 - mu], [154, 36 - mu], [134, 44], [116, 42]];
    s += part(pts, c.hair, { ink: 3.5, n: 6 });
  }
  // cheek line (smile crease)
  s += inkLine([[64, 40], [56, 64], [62, 84]], 2.6, { taper: 0.45 });
  return s;
}

// Lallu: tall, thin, long horse face, droopy lids, mustard cap
function lallu(P) {
  const c = LAL; let s = '';
  const hip = [0, -250 + (P.bob || 0)];
  const leg = (dx, k) => { const top = [hip[0] + dx, hip[1] + 10]; const foot = [dx * 0.9 + (k.fx || 0), -(k.lift || 0)];
    const knee = [(top[0] + foot[0]) / 2 + (k.kx || 0), (top[1] + foot[1]) / 2];
    let r = part(limbPoly([top, knee, [foot[0], foot[1] - 22]], 46, 34).filter((_, i) => i % 2 === 0), c.pj, { shade: c.pjSh, shadeCtrl: [[top[0] + 6, top[1] - 20], [top[0] + 40, top[1]], [foot[0] + 30, foot[1]], [foot[0] + 6, foot[1] - 20]] });
    r += part([[foot[0] - 18, foot[1] - 20], [foot[0] + 20, foot[1] - 24], [foot[0] + 54, foot[1] - 10], [foot[0] + 50, foot[1] + 2], [foot[0] - 18, foot[1] + 2]], c.skin, { shade: c.skinSh, shadeCtrl: [[foot[0] - 30, foot[1] - 6], [foot[0] + 60, foot[1] - 6], [foot[0] + 60, foot[1] + 10], [foot[0] - 30, foot[1] + 10]], ink: 5 });
    return r; };
  s += leg(-20, P.legB || {}) + leg(22, P.legF || {});
  s += `<g transform="rotate(${P.lean || 0} ${hip[0]} ${hip[1]})">`;
  const sh = [hip[0] + 8, hip[1] - 236];
  const shB = [sh[0] - 30, sh[1] + 24];
  if (P.broom && !P.broom.free) s += broomSvg(P.broom);
  s += armSvg(shB, P.handB, 92, 92, P.bendB ?? -1, c.skin, c.skinSh, 24, 16, 0.95, P.handAngB, P.openB ?? 1, P.curlB || 0);
  const ky = hip[1];
  const kurta = [[sh[0] - 24, sh[1] - 6], [sh[0] - 50, sh[1] + 30], [hip[0] - 60, ky - 40], [hip[0] - 84, ky + 64], [hip[0] - 20, ky + 72], [hip[0] + 40, ky + 70], [hip[0] + 86, ky + 62], [hip[0] + 66, ky - 40], [sh[0] + 52, sh[1] + 30], [sh[0] + 30, sh[1] - 6], [sh[0], sh[1] - 12]];
  s += part(kurta, c.kurta, { shade: c.kurtaSh, shadeCtrl: [[hip[0] - 100, sh[1]], [hip[0] - 20, sh[1] + 40], [hip[0] - 34, ky - 20], [hip[0] - 24, ky + 90], [hip[0] - 120, ky + 90]] });
  s += part([[hip[0] - 66, ky - 52], [hip[0], ky - 42], [hip[0] + 68, ky - 56], [hip[0] + 70, ky - 30], [hip[0], ky - 18], [hip[0] - 70, ky - 26]], c.sash, { ink: 5 });
  // long neck
  const hc = [sh[0] + 22 + (P.headDx || 0), sh[1] - 150 + (P.headDy || 0)];
  s += part(limbPoly([[sh[0] + 2, sh[1] + 4], [hc[0] - 6, hc[1] + 90]], 34, 30), c.skin, { shade: c.skinSh, shadeCtrl: [[sh[0] - 40, sh[1] - 60], [sh[0], sh[1] - 60], [sh[0] + 10, sh[1] + 10], [sh[0] - 40, sh[1] + 10]], ink: 5 });
  s += `<g transform="translate(${f1(hc[0])} ${f1(hc[1])}) rotate(${P.headRot || 0})">` + lalluHead(P.face || {}) + `</g>`;
  const shF = [sh[0] + 30, sh[1] + 26];
  s += armSvg(shF, P.handF, 94, 94, P.bendF ?? 1, c.skin, c.skinSh, 25, 17, 1.0, P.handAngF, P.openF ?? 1, P.curlF || 0);
  s += `</g>`;
  if (P.broom && P.broom.free) s += broomSvg(P.broom);
  return s;
}
function lalluHead(face) {
  const c = LAL; let s = '';
  s += part([[-50, -30], [-82, 10], [-90, 60], [-66, 50], [-46, 20]], c.hair, { ink: 5 });
  const head = [[-58, -80], [-10, -118], [54, -110], [88, -60], [98, 10], [96, 80], [74, 140], [30, 162], [-14, 150], [-46, 100], [-62, 20]];
  s += part(head, c.skin, { shade: c.skinSh, shadeCtrl: [[-90, -20], [-40, -10], [-24, 70], [20, 140], [90, 130], [90, 200], [-90, 200]] });
  s += part(ov(-36, 10, 18, 28, -8), c.skin, { shade: c.skinSh, shadeCtrl: ov(-30, 16, 11, 20, -8), ink: 5 });
  s += inkLine([[-34, 0], [-40, 12], [-32, 24]], 3);
  // pillbox cap with band, tipped back
  const cap = [[-68, -60], [-70, -120], [-20, -150], [50, -146], [96, -104], [94, -66], [20, -82]];
  s += part(cap, c.cap, { shade: c.capSh, shadeCtrl: [[-90, -100], [-30, -90], [10, -60], [-90, -40]] });
  s += inkLine([[-66, -84], [0, -102], [92, -90]], 3.5);
  for (const x of [-30, 10, 50]) s += `<circle cx="${x}" cy="${-118 + Math.abs(x - 10) * 0.12}" r="5" fill="#a2283a"/>`;
  s += eyePair(Object.assign({ lidCol: c.skin }, face), 34, -16, 0.86);
  s += browPair(face, 34, -10, 0.86);
  // long droopy nose
  s += part([[66, -14], [92, 34], [112, 72], [100, 90], [78, 86], [70, 52]], c.skin, { shade: c.skinSh, shadeCtrl: [[84, 70], [120, 70], [120, 100], [84, 100]], ink: 5.5 });
  s += mouthSvg(face, 66, 116, 0.82);
  // pencil moustache
  s += inkLine([[40, 102], [70, 96], [100, 100]], 6, { taper: 0.35, col: c.hair });
  s += inkLine([[30, 150], [44, 158]], 2.6);
  return s;
}
function broomSvg(b) { // jhadu: bundled grass broom, b: {base:[x,y] (grip), ang}
  const a = rad(b.ang), d = [Math.sin(a), Math.cos(a)], nr = [-d[1], d[0]];
  const g = b.base; const top = [g[0] - d[0] * 40, g[1] - d[1] * 40]; const tie = [g[0] + d[0] * 150, g[1] + d[1] * 150];
  let s = part(limbPoly([top, tie], 26, 34), '#c79a52', { shade: '#a0773a', shadeCtrl: [[tie[0] - 60, tie[1] - 200], [tie[0], tie[1] - 200], [tie[0], tie[1] + 20], [tie[0] - 60, tie[1] + 20]], ink: 4.5 });
  const fan = [[tie[0] + nr[0] * 18, tie[1] + nr[1] * 18], [tie[0] + d[0] * 170 + nr[0] * 70, tie[1] + d[1] * 170 + nr[1] * 70], [tie[0] + d[0] * 190, tie[1] + d[1] * 190], [tie[0] + d[0] * 170 - nr[0] * 70, tie[1] + d[1] * 170 - nr[1] * 70], [tie[0] - nr[0] * 18, tie[1] - nr[1] * 18]];
  s += part(fan, '#d9b46a', { shade: '#b38d45', shadeCtrl: [tie, [tie[0] + d[0] * 220 + nr[0] * 90, tie[1] + d[1] * 220 + nr[1] * 90], [tie[0] + d[0] * 220, tie[1] + d[1] * 220]], ink: 5 });
  for (let i = -3; i <= 3; i++) s += inkLine([[tie[0] + nr[0] * i * 4, tie[1] + nr[1] * i * 4], [tie[0] + d[0] * 160 + nr[0] * i * 18, tie[1] + d[1] * 160 + nr[1] * i * 18]], 2, { taper: 0.2 });
  s += part(limbPoly([[tie[0] - d[0] * 6, tie[1] - d[1] * 6], [tie[0] + d[0] * 14, tie[1] + d[1] * 14]], 44, 44), '#7c1d2c', { ink: 4 });
  return s;
}

// ---------- painted background: Shani dev's palace hall ----------
function background() {
  const vx = 540, vy = 820;
  let s = `<defs>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9ddd2"/><stop offset="0.38" stop-color="#5f9c9e"/><stop offset="0.6" stop-color="#9b5a45"/><stop offset="1" stop-color="#7a2226"/></linearGradient>
  <linearGradient id="flr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9846a"/><stop offset="0.5" stop-color="#9e3b33"/><stop offset="1" stop-color="#6f1a1e"/></linearGradient>
  <linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe6" stop-opacity="0.75"/><stop offset="1" stop-color="#fffbe6" stop-opacity="0"/></linearGradient>
  <linearGradient id="pil" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2e5874"/><stop offset="0.55" stop-color="#3f7590"/><stop offset="1" stop-color="#21405a"/></linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.4" r="0.55"><stop offset="0" stop-color="#fff3c4" stop-opacity="0.75"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx="0.5" cy="0.45" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#3a0a10" stop-opacity="0.45"/></radialGradient>
  <filter id="paint" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="3" seed="7"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 0.16"/></feComponentTransfer><feComposite in2="SourceGraphic" operator="in"/></filter>
  <filter id="soft"><feGaussianBlur stdDeviation="3.2"/></filter>
  <filter id="soft2"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="blur18"><feGaussianBlur stdDeviation="18"/></filter>
  </defs>`;
  s += `<rect width="${W}" height="${H}" fill="url(#wall)"/>`;
  // far wall arch + doorway glow
  s += `<g filter="url(#soft2)"><path d="M${vx - 150} ${vy + 10} L${vx - 150} ${vy - 260} Q${vx} ${vy - 420} ${vx + 150} ${vy - 260} L${vx + 150} ${vy + 10}Z" fill="#fff0c2" opacity="0.85"/>`;
  s += `<path d="M${vx - 190} ${vy + 10} L${vx - 190} ${vy - 270} Q${vx} ${vy - 470} ${vx + 190} ${vy - 270} L${vx + 190} ${vy + 10}" fill="none" stroke="#d9a441" stroke-width="16" opacity="0.6"/></g>`;
  // floor with runner and ornaments
  s += `<path d="M-300 ${H} L${vx - 170} ${vy} L${vx + 170} ${vy} L${W + 300} ${H}Z" fill="url(#flr)"/>`;
  s += `<g filter="url(#soft)"><path d="M140 ${H} L${vx - 70} ${vy} L${vx + 70} ${vy} L${W - 140} ${H}Z" fill="#8f2128" opacity="0.8"/>`;
  s += `<path d="M140 ${H} L${vx - 70} ${vy}" stroke="#e8b84c" stroke-width="18"/><path d="M${W - 140} ${H} L${vx + 70} ${vy}" stroke="#e8b84c" stroke-width="18"/>`;
  // ornamental paisley/scroll pattern on the runner, in perspective
  for (let r = 0; r < 6; r++) { const t = r / 6; const y = lerp(vy + 60, H - 120, Math.pow(t, 1.6)); const sc = lerp(0.25, 1.4, Math.pow(t, 1.6));
    s += `<g transform="translate(540 ${f1(y)}) scale(${f1(sc)} ${f1(sc * 0.45)})" fill="none" stroke="#c4504a" stroke-width="14" opacity="0.7">`;
    s += `<path d="M0 -60 C60 -60 80 0 40 20 C10 34 -10 10 6 -6 M0 -60 C-60 -60 -80 0 -40 20 C-10 34 10 10 -6 -6"/><path d="M-160 0 C-120 -50 -60 -40 -70 0 C-80 30 -120 20 -110 0 M160 0 C120 -50 60 -40 70 0 C80 30 120 20 110 0"/><circle r="10" fill="#c4504a"/></g>`; }
  s += `</g>`;
  // pillars: carved, with gold scroll work, near ones large and soft
  const pillar = (x, top, bot, w, fog, blur) => {
    let p = `<g ${blur ? `filter="url(#${blur})"` : ''}>`;
    p += `<rect x="${f1(x)}" y="${f1(top)}" width="${f1(w)}" height="${f1(bot - top)}" fill="url(#pil)"/>`;
    p += `<rect x="${f1(x - w * 0.12)}" y="${f1(bot - w * 0.7)}" width="${f1(w * 1.24)}" height="${f1(w * 0.7)}" fill="#3a6a86"/><rect x="${f1(x - w * 0.12)}" y="${f1(bot - w * 0.72)}" width="${f1(w * 1.24)}" height="${f1(w * 0.08)}" fill="#e8b84c"/>`;
    p += `<rect x="${f1(x - w * 0.1)}" y="${f1(top + w * 0.3)}" width="${f1(w * 1.2)}" height="${f1(w * 0.12)}" fill="#e8b84c"/>`;
    const cx = x + w / 2;
    for (let j = 0; j < 3; j++) { const cy = lerp(top + w * 1.2, bot - w * 1.4, j / 2); const k = w / 200;
      p += `<g transform="translate(${f1(cx)} ${f1(cy)}) scale(${f1(k)})" fill="none" stroke="#e8b84c" stroke-width="9" stroke-linecap="round"><path d="M0 -60 L34 0 L0 60 L-34 0Z"/><path d="M-50 -50 C-90 -40 -90 10 -60 12 C-40 14 -40 -12 -58 -12 M50 -50 C90 -40 90 10 60 12 C40 14 40 -12 58 -12 M-50 50 C-90 40 -90 -10 -60 -12 M50 50 C90 40 90 -10 60 -12"/><circle r="13" fill="#47c3b6" stroke="none"/></g>`; }
    p += `<rect x="${f1(x)}" y="${f1(top)}" width="${f1(w)}" height="${f1(bot - top)}" fill="#bfe6dc" opacity="${fog}"/>`;
    return p + '</g>';
  };
  const spec = [[0.92, 0.62], [0.7, 0.42], [0.4, 0.2]];
  for (const [k, fog] of spec) { const t = 1 - k; const w = lerp(40, 260, Math.pow(t, 1.4)); const top = lerp(vy - 320, -60, Math.pow(t, 1.2)); const bot = lerp(vy + 30, H - 420, Math.pow(t, 1.3));
    const xl = lerp(vx - 230, -120, Math.pow(t, 1.25)), xr = lerp(vx + 230, W + 120, Math.pow(t, 1.25)) - w;
    s += pillar(xl, top, bot, w, fog, 'soft') + pillar(xr, top, bot, w, fog, 'soft'); }
  // glow, light shafts, painterly texture, vignette
  s += `<rect width="${W}" height="${H}" fill="url(#glow)"/>`;
  for (const [x1, x2, o] of [[330, 160, 0.85], [560, 470, 0.6], [780, 930, 0.75]]) s += `<path d="M${x1 - 50} 0 L${x1 + 60} 0 L${x2 + 190} ${H * 0.82} L${x2 - 80} ${H * 0.82}Z" fill="url(#ray)" opacity="${o}" filter="url(#blur18)"/>`;
  s += `<rect width="${W}" height="${H}" fill="#ffffff" filter="url(#paint)" opacity="0.9"/>`;
  s += `<rect width="${W}" height="${H}" fill="url(#vig)"/>`;
  return s;
}

// ---------- effects ----------
function speedLines(x, y, dir, a) { if (a <= 0) return ''; let s = `<g opacity="${a}">`;
  for (const [dy, len] of [[-70, 120], [-20, 170], [30, 110], [80, 140]]) s += inkLine([[x, y + dy], [x - dir * len, y + dy - 4]], 5, { taper: 0.5, col: '#fff7e6' });
  return s + '</g>'; }
function dust(x, y, t) { if (t <= 0 || t >= 1) return ''; let s = `<g opacity="${f1((1 - t) * 0.85)}">`;
  for (const [dx, r] of [[-60, 30], [-10, 40], [40, 26]]) s += part(ov(x + dx * (1 + t), y - 14 - t * 30, r * (0.6 + t), r * (0.5 + t * 0.8)), '#f2dcc3', { ink: 4 });
  return s + '</g>'; }
function shock(x, y, t) { if (t <= 0 || t >= 1) return ''; let s = `<g opacity="${f1(1 - t)}">`;
  for (let i = 0; i < 7; i++) { const a = rad(-150 + i * 20); const r1 = 150 + t * 30, r2 = 200 + t * 50; s += inkLine([[x + Math.cos(a) * r1, y + Math.sin(a) * r1], [x + Math.cos(a) * r2, y + Math.sin(a) * r2]], 7, { taper: 0.3, col: '#fff7e6' }); }
  return s + '</g>'; }
function caption(t) { if (t <= 0) return ''; const k = backOut(t);
  return `<g transform="translate(540 300) scale(${f1(k)}) rotate(-3)"><rect x="-410" y="-74" width="820" height="138" rx="40" fill="#fff6dc"/><rect x="-410" y="-74" width="820" height="138" rx="40" fill="none" stroke="${INK}" stroke-width="7"/>
  <text x="0" y="22" text-anchor="middle" font-family="Inter" font-weight="800" font-size="62" fill="#8e2433">Surya dev aa rahe hain!</text></g>`; }

// ---------- the shot ----------
const BG = background();
function place(x, y, sc, flip, inner) { return `<g transform="translate(${f1(x)} ${f1(y)}) scale(${flip ? -sc : sc} ${sc})">${inner}</g>`; }
const shadow = (x, y, w) => `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${f1(w)}" ry="${f1(w * 0.16)}" fill="#3a0a10" opacity="0.35" filter="url(#soft)"/>`;

function frame(t) {
  CID = 0;
  const push = 1 + 0.05 * ease(t / DUR);
  const shk = t > 1.75 && t < 2.15 ? Math.sin(t * 95) * 9 * (2.15 - t) / 0.4 : 0;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
  s += `<g transform="translate(${f1(540 + shk)} 1150) scale(${push.toFixed(4)}) translate(-540 -1150)">` + BG;

  // Kallu (faces right): runs in 0..1.45, skids 1.45..1.75, shouts after
  const run = seg(t, 0, 1.45);
  const kx = lerp(-260, 270, easeOut(run)) + (t > 1.45 ? 16 * Math.sin(seg(t, 1.45, 1.75) * Math.PI) : 0), ky = 1730;
  let K;
  if (t < 1.45) { const ph = t * 12, sw = Math.sin(ph);
    K = { lean: 12, bob: -Math.abs(Math.cos(ph)) * 22, headRot: 4, headDy: Math.cos(ph * 2) * 4,
      legF: { fx: 40 * sw, lift: Math.max(0, sw) * 40, kx: 10 }, legB: { fx: -40 * sw, lift: Math.max(0, -sw) * 40, kx: 10 },
      handF: [70 - 60 * sw, -110], handB: [-10 + 60 * sw, -110], openF: 0.3, openB: 0.3,
      face: { eyes: 'wide', look: [1, 0], brow: 'worry', mouth: 'shout', amt: 0.75 } };
  } else if (t < 1.75) { const k = seg(t, 1.45, 1.75);
    K = { lean: lerp(12, -8, k), bob: 8 * Math.sin(k * Math.PI), headRot: lerp(4, -6, k), legF: { fx: 30, kx: 6 }, legB: { fx: -26 },
      handF: [110, -150], handB: [-70, -150], face: { eyes: 'wide', look: [1, 0], brow: 'up', mouth: 'o', amt: 0.9 } };
  } else { const k = backOut(seg(t, 1.75, 2.0)); const j = Math.sin(t * 38) * 2.5;
    K = { lean: -6 + j * 0.4, headRot: -8 + j, headSq: 1 + 0.06 * Math.sin(seg(t, 1.75, 2.05) * Math.PI), legF: { fx: 22 }, legB: { fx: -24 },
      handF: [lerp(110, 300, k), lerp(-150, -250, k)], handB: [lerp(-70, -170, k), lerp(-150, -390, k)], handAngF: rad(-60), handAngB: rad(-120), openF: 1.3, openB: 1.3,
      face: { eyes: 'wide', look: [1, -0.4], pop: 1.1, brow: 'up', browLift: 12, mouth: 'shout', amt: lerp(0.9, 1.15, k), mUp: 10 } };
  }
  // Lallu (faces left toward Kallu): lazy sweep, startled at 1.85, broom drops
  const lx = 840, ly = 1640, sw2 = Math.sin(t * 3.2);
  let L;
  if (t < 1.85) { const yawn = seg(t, 0.25, 1.25);
    const g = [40 + sw2 * 30, -330];
    L = { lean: 6, headRot: 8 + Math.sin(t * 2) * 2, legF: { fx: 10 }, legB: { fx: -14 },
      handB: [g[0] + 10, g[1] - 20], handF: [g[0] + 20, g[1] + 40], openF: 0.2, openB: 0.2, curlF: 0.6, curlB: 0.6,
      broom: { base: [g[0] + 14, g[1] + 6], ang: 38 + sw2 * 14 },
      face: { eyes: 'droopy', look: [0.6, 0.6], brow: 'up', mouth: yawn > 0 && yawn < 1 ? 'yawn' : 'smirk', amt: Math.max(0.2, Math.sin(yawn * Math.PI)) } };
  } else { const k = backOut(seg(t, 1.85, 2.05)); const fall = seg(t, 1.95, 2.55);
    L = { lean: lerp(6, -6, k), bob: -46 * Math.sin(seg(t, 1.85, 2.25) * Math.PI), headRot: -6, legF: { fx: 30, lift: 20 * Math.sin(seg(t, 1.85, 2.25) * Math.PI) }, legB: { fx: -30 },
      handF: [lerp(0, 230, k), lerp(-110, -500, k)], handB: [lerp(-10, -150, k), lerp(-130, -560, k)], handAngF: rad(-60), handAngB: rad(-120), openF: 1.3, openB: 1.3,
      broom: { free: true, base: [lerp(-20, -120, fall), lerp(-400, -70, fall * fall)], ang: lerp(-10, 84, fall * fall) },
      face: { eyes: 'wide', look: [1, -0.2], pop: 1.15, brow: 'up', browLift: 14, mouth: 'o', amt: lerp(0.6, 1.25, k) } };
  }
  s += shadow(kx + 10, ky + 4, 150) + shadow(lx, ly + 4, 130);
  s += place(lx, ly, 1.22, true, lallu(L));
  s += place(kx, ky, 1.28, false, kallu(K));
  if (t < 1.45) s += speedLines(kx - 170, ky - 260, 1, 0.9);
  s += dust(kx - 40, ky, seg(t, 1.45, 2.1));
  s += shock(kx + 60, ky - 470, seg(t, 1.75, 2.3)) + shock(lx - 40, ky - 760, seg(t, 1.9, 2.4));
  s += `</g>` + caption(seg(t, 1.85, 2.15));
  s += `<text x="1040" y="1880" text-anchor="end" font-family="Inter" font-weight="700" font-size="32" fill="#fff6dc" opacity="0.85">@tarottalkbysakshi</text>`;
  return s + `</svg>`;
}
function png(svg, out) { const r = new Resvg(svg, { fitTo: { mode: 'width', value: W }, font: { loadSystemFonts: true, defaultFontFamily: 'Inter' } }); fs.writeFileSync(out, r.render().asPng()); }
const [, , mode, a, b] = process.argv;
if (mode === 'still') png(frame(parseFloat(a)), b);
else if (mode === 'frames') { fs.mkdirSync(a, { recursive: true }); const n = Math.round(DUR * FPS);
  for (let i = 0; i < n; i++) png(frame(Math.floor(i / 2) * 2 / FPS), path.join(a, `f${String(i).padStart(4, '0')}.png`)); }
module.exports = { frame };
