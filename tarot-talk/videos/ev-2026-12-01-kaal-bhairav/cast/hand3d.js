// Anatomical hand rig: 27-bone simplification (palm slab, 4 fingers x 3 phalanges, thumb
// metacarpal + 2 phalanges). Built in 3D in millimetres from adult proportions, posed with
// joint angles, projected orthographically and drawn back-to-front with inked capsules.
// Hand length 190 mm (wrist crease to middle fingertip) = face length.

const INK = '#150c10';
const f1 = v => v.toFixed(1);
const D = Math.PI / 180;

// ---- vector helpers ----
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
function matMul(A, B) { const R = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) R[i][j] += A[i][k] * B[k][j]; return R; }
const apply = (M, v) => [M[0][0] * v[0] + M[0][1] * v[1] + M[0][2] * v[2], M[1][0] * v[0] + M[1][1] * v[1] + M[1][2] * v[2], M[2][0] * v[0] + M[2][1] * v[1] + M[2][2] * v[2]];
const Rx = a => { const c = Math.cos(a * D), s = Math.sin(a * D); return [[1, 0, 0], [0, c, -s], [0, s, c]]; };
const Ry = a => { const c = Math.cos(a * D), s = Math.sin(a * D); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]; };
const Rz = a => { const c = Math.cos(a * D), s = Math.sin(a * D); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]; };
const I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];

// ---- anatomy (mm). Local frame: +y wrist->fingers, +x toward the little finger, +z = back of hand.
// Flexion bends toward -z (palm side).
const FINGERS = {
  index:  { mcp: [-26, 82, -2], len: [40, 24, 18], r: [8.8, 7.9, 6.8], spread: -4 },
  middle: { mcp: [-8, 85, 0],  len: [45, 28, 20], r: [9.2, 8.3, 6.8], spread: 0 },
  ring:   { mcp: [10, 82, -2],  len: [42, 27, 19], r: [8.6, 7.7, 6.8], spread: 4 },
  little: { mcp: [26, 73, -6],  len: [33, 19, 17], r: [7.6, 6.8, 6.2], spread: 8 },
};
const THUMB = { cmc: [-22, 20, -12], len: [44, 32, 26], r: [12, 10, 8.5] };
// palm slab outline (dorsal face, z=+14) and palmar face (z=-14), with thenar and hypothenar mass
const PALM = [[-20, -8], [-34, 14], [-37, 32], [-36, 52], [-33, 72], [-27, 84], [-9, 88], [9, 86], [25, 80], [33, 72], [36, 50], [33, 24], [20, -8]];

// ---- pose -> 3D joints ----
function buildHand(pose) {
  const parts = [];
  // palm slab: top and bottom faces
  parts.push({ kind: 'palm', pts: PALM.flatMap(([x, y]) => [[x, y, 13], [x, y, -13]]) });
  for (const [name, F] of Object.entries(FINGERS)) {
    const [a1, a2, a3] = pose.fingers[name];
    let M = matMul(Rz(F.spread + (pose.spread || 0) * Math.sign(F.spread)), I3);
    let p = F.mcp, ang = 0;
    const joints = [p];
    const norms = [];
    [a1, a2, a3].forEach((a, i) => {
      ang += a;
      const R = matMul(M, Rx(-ang));
      p = add(p, mul(apply(R, [0, 1, 0]), F.len[i]));
      joints.push(p); norms.push(apply(R, [0, 0, 1]));
    });
    for (let i = 0; i < 3; i++) parts.push({ kind: 'bone', a: joints[i], b: joints[i + 1], ra: F.r[i], rb: (F.r[i + 1] || 6.0), nail: i === 2, finger: name, seg: i, n: norms[i] });
  }
  // thumb: base orientation (abduction away from palm, opposition toward palm), then flexion
  const T = pose.thumb;
  let M = matMul(Rz(T.abd), Ry(T.opp));
  let p = THUMB.cmc, ang = 0; const tj = [p];
  const tn = [];
  T.flex.forEach((a, i) => { ang += a; const R = matMul(M, Rx(-ang)); p = add(p, mul(apply(R, [0, 1, 0]), THUMB.len[i])); tj.push(p); tn.push(apply(R, [0, 0, 1])); });
  for (let i = 1; i < 3; i++) parts.push({ kind: 'bone', a: tj[i], b: tj[i + 1], ra: THUMB.r[i], rb: THUMB.r[i + 1] || 7.2, nail: i === 2, finger: 'thumb', seg: i, n: tn[i] });
  const ring = []; for (let k = 0; k < 12; k++) { const a = k / 12 * 2 * Math.PI; ring.push([tj[1][0] + Math.cos(a) * 9.5, tj[1][1] + Math.sin(a) * 9.5, tj[1][2]]); ring.push([tj[1][0], tj[1][1] + Math.cos(a) * 9.5, tj[1][2] + Math.sin(a) * 9.5]); }
  parts[0].web = [[-26, 82, -2], tj[1], [tj[1][0] + (tj[2][0] - tj[1][0]) * .4, tj[1][1] + (tj[2][1] - tj[1][1]) * .4, tj[1][2] + (tj[2][2] - tj[1][2]) * .4]];
  parts[0].thenar = [...ring, [-22, 20, 10], [-22, 20, -14], [-24, 0, 10], [-24, 0, -12], [-40, 32, 8], [-40, 32, -12], [tj[1][0], tj[1][1], tj[1][2] + 9], [tj[1][0], tj[1][1], tj[1][2] - 9]];
  return parts;
}

// ---- grip presets (joint angles in degrees: MCP, PIP, DIP) ----
const GRIPS = {
  // (damaru uses power with fingers packed on the drum waist)
  // power grip round a 22-24 mm shaft lying across the palm at the finger roots
  power: {
    fingers: { index: [62, 96, 58], middle: [66, 98, 60], ring: [70, 98, 60], little: [76, 96, 58] },
    thumb: { abd: 12, opp: -75, flex: [18, 30, 22] }, spread: -4,
  },
  damaru: {
    fingers: { index: [62, 96, 58], middle: [66, 98, 60], ring: [70, 98, 60], little: [76, 96, 58] },
    thumb: { abd: 35, opp: -45, flex: [25, 45, 30] }, spread: -8,
  },
  // pinch at the damaru waist: thumb + index meet, other fingers loosely curled
  pinch: {
    fingers: { index: [40, 50, 20], middle: [50, 70, 40], ring: [58, 80, 44], little: [64, 84, 44] },
    thumb: { abd: 35, opp: -40, flex: [34, 14, 12] },
  },
  // open, slightly cupped palm holding a bowl from below
  cup: {
    fingers: { index: [34, 44, 24], middle: [36, 46, 24], ring: [38, 48, 26], little: [42, 50, 26] }, spread: 3,
    thumb: { abd: 22, opp: -35, flex: [14, 20, 14] },
  },
};

// ---- place in the picture: wrist point, in-plane angle of the hand axis, roll about the
// hand axis (0 = back of hand to viewer, 90 = thumb side to viewer), pitch toward viewer,
// mirror for the other hand, scale px per mm ----
function placeHand(parts, o) {
  const M = matMul(Rz(o.angle - 90), matMul(Rx(o.pitch || 0), Ry(o.roll || 0)));
  const sx = o.mirror ? -1 : 1;
  const P = v => { const w = apply(M, [v[0] * sx, v[1], v[2]]); return [o.wrist[0] + w[0] * o.scale, o.wrist[1] + w[1] * o.scale, w[2] * o.scale]; };
  const N = v => apply(M, [v[0] * sx, v[1], v[2]]);
  return parts.map(q => q.kind === 'palm' ? { ...q, P: q.pts.map(P), TH: (q.thenar || []).map(P), WEB: (q.web || []).map(P), nrm: N([0, 0, 1]) } : { ...q, A: P(q.a), B: P(q.b), RA: q.ra * o.scale, RB: q.rb * o.scale, N: N(q.n) });
}

// capsule path between two projected joints with radii ra, rb
function capsule(A, B, ra, rb) {
  const dx = B[0] - A[0], dy = B[1] - A[1], d = Math.hypot(dx, dy) || 0.001, ux = dx / d, uy = dy / d, nx = -uy, ny = ux;
  const a1 = [A[0] + nx * ra, A[1] + ny * ra], a2 = [A[0] - nx * ra, A[1] - ny * ra], b1 = [B[0] + nx * rb, B[1] + ny * rb], b2 = [B[0] - nx * rb, B[1] - ny * rb];
  const p = q => `${f1(q[0])},${f1(q[1])}`;
  return `M${p(a1)} L${p(b1)} A${f1(rb)},${f1(rb)} 0 0 0 ${p(b2)} L${p(a2)} A${f1(ra)},${f1(ra)} 0 0 0 ${p(a1)} Z`;
}
function hull(pts) {
  const P = pts.map(p => [p[0], p[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const p of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
  for (const p of P.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
  const h = lo.slice(0, -1).concat(up.slice(0, -1));
  return 'M' + h.map(q => `${f1(q[0])},${f1(q[1])}`).join(' L') + ' Z';
}

// draw: returns {sil: palm silhouette path (joins the body union), back: svg behind palm, front: svg in front}
function smoothClosed(pts) {
  // closed Catmull-Rom through hull points -> cubic path
  const n = pts.length, p = i => pts[(i + n) % n];
  let d = `M${f1(p(0)[0])},${f1(p(0)[1])}`;
  for (let i = 0; i < n; i++) {
    const p0 = p(i - 1), p1 = p(i), p2 = p(i + 1), p3 = p(i + 2);
    const c1 = [p1[0] + (p2[0] - p0[0]) / 8, p1[1] + (p2[1] - p0[1]) / 8], c2 = [p2[0] - (p3[0] - p1[0]) / 8, p2[1] - (p3[1] - p1[1]) / 8];
    d += ` C${f1(c1[0])},${f1(c1[1])} ${f1(c2[0])},${f1(c2[1])} ${f1(p2[0])},${f1(p2[1])}`;
  }
  return d + ' Z';
}
function hullPts(pts) {
  const P = pts.map(p => [p[0], p[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const p of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
  for (const p of P.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}
function drawHand(placed, C, opts = {}) {
  const palm = placed.find(q => q.kind === 'palm');
  const palmPts = palm.P.concat(palm.TH);
  const hp = hullPts(palmPts).filter((q, i, a) => i === 0 || Math.hypot(q[0] - a[i - 1][0], q[1] - a[i - 1][1]) > 6);
  const sil = smoothClosed(hp);
  const zAvg = palm.P.reduce((s, p) => s + p[2], 0) / palm.P.length;
  const dorsal = palm.nrm[2] > 0;
  // palm: one smooth shape (palm + thenar), creases on the palm side, tendons + knuckles on the back
  let palmSvg = `<path d="${sil}" fill="${C.skin}"/>` + (opts.armFill ? `<path d="${opts.armFill}" fill="${C.skin}"/>` : '');
  const mcps = placed.filter(q => q.kind === 'bone' && q.finger !== 'thumb' && q.seg === 0);
  if (palm.nrm[2] > 0.6) {
    const w = palm.P[0]; const w2 = palm.P[palm.P.length - 2]; const wc = [(w[0] + w2[0]) / 2, (w[1] + w2[1]) / 2];
    mcps.forEach(q => { palmSvg += `<path d="M${f1(wc[0] + (q.A[0] - wc[0]) * 0.35)},${f1(wc[1] + (q.A[1] - wc[1]) * 0.35)} L${f1(wc[0] + (q.A[0] - wc[0]) * 0.85)},${f1(wc[1] + (q.A[1] - wc[1]) * 0.85)}" stroke="${INK}" stroke-width="1.5" opacity=".2"/>`; });
    mcps.forEach(q => { palmSvg += `<path d="M${f1(q.A[0] - q.RA * .6)},${f1(q.A[1])} Q${f1(q.A[0])},${f1(q.A[1] - q.RA * .7)} ${f1(q.A[0] + q.RA * .6)},${f1(q.A[1])}" fill="none" stroke="${INK}" stroke-width="1.6" opacity=".4"/>`; });
  } else if (palm.nrm[2] < -0.6) {
    // distal palmar crease (across under the finger roots) and thenar crease
    const m = mcps.map(q => [q.A[0] * 0.8 + palm.P[0][0] * 0.2, q.A[1] * 0.8 + palm.P[0][1] * 0.2]);
    if (m.length === 4) palmSvg += `<path d="M${f1(m[0][0])},${f1(m[0][1])} Q${f1(m[1][0])},${f1(m[1][1])} ${f1((m[2][0] + m[3][0]) / 2)},${f1((m[2][1] + m[3][1]) / 2)}" fill="none" stroke="${INK}" stroke-width="1.5" opacity=".4"/>`;
    if (palm.TH.length) { const a = palm.TH[0], b = palm.TH[2]; palmSvg += `<path d="M${f1(a[0])},${f1(a[1])} Q${f1((a[0] + b[0]) / 2 + 6)},${f1((a[1] + b[1]) / 2)} ${f1(b[0])},${f1(b[1])}" fill="none" stroke="${INK}" stroke-width="1.5" opacity=".4"/>`; }
  }
  // fingers: one merged outline per finger (all its segments), creases at PIP/DIP, nails only when the nail faces us
  const groups = {};
  placed.filter(q => q.kind === 'bone').forEach(q => (groups[q.finger] = groups[q.finger] || []).push(q));
  const items = [{ z: zAvg - 0.01, svg: palmSvg, isPalm: true }];
  if (palm.WEB.length === 3) { const W = palm.WEB; items.push({ z: (W[0][2] + W[1][2] + W[2][2]) / 3, svg: `<path d="M${f1(W[0][0])},${f1(W[0][1])} L${f1(W[1][0])},${f1(W[1][1])} L${f1(W[2][0])},${f1(W[2][1])} Z" fill="${C.skin}"/>` }); }
  for (const [name, segs] of Object.entries(groups)) {
    // split a finger where it passes the palm plane, so the near and far parts sort correctly
    const near = segs.filter(q => (q.A[2] + q.B[2]) / 2 >= zAvg - 6), far = segs.filter(q => (q.A[2] + q.B[2]) / 2 < zAvg - 6);
    [far, near].forEach(set => {
      if (!set.length) return;
      const caps = set.map(q => capsule(q.A, q.B, q.RA, q.RB));
      let g = caps.map(d => `<path d="${d}" fill="${INK}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>`).join('');
      const fill = set === far ? C.skinShade : (name === 'thumb' ? (C.thumb || '#3b5c99') : C.skin);
      g += caps.map(d => `<path d="${d}" fill="${fill}"/>`).join('');
      set.forEach(q => {
        const dx = q.B[0] - q.A[0], dy = q.B[1] - q.A[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, nx = -uy, ny = ux;
        if (q.seg > 0 && L > q.RA * 2.2 && !(opts.noTick && opts.noTick(q))) { const cx = q.A[0], cy = q.A[1]; g += `<path d="M${f1(cx + nx * q.RA * 0.55)},${f1(cy + ny * q.RA * 0.55)} L${f1(cx - nx * q.RA * 0.55)},${f1(cy - ny * q.RA * 0.55)}" stroke="${INK}" stroke-width="1.4" opacity=".2"/>`; }
        if (q.finger === 'thumb' && L > 2) g += `<path d="M${f1(q.A[0] + nx * (q.RA + 2))},${f1(q.A[1] + ny * (q.RA + 2))} L${f1(q.B[0] + nx * (q.RB + 2))},${f1(q.B[1] + ny * (q.RB + 2))}" stroke="${INK}" stroke-width="4" opacity=".5" stroke-linecap="round"/>`;
        if (q.nail && q.N && q.N[2] > 0.3 && L > q.RB && (opts.nails || ['thumb']).includes(name)) {
          const t = 0.62, cx = q.A[0] + dx * t, cy = q.A[1] + dy * t, ang = Math.atan2(dy, dx) * 180 / Math.PI;
          g += `<ellipse cx="${f1(cx)}" cy="${f1(cy)}" rx="${f1(q.RB * 0.5)}" ry="${f1(q.RB * 0.38)}" opacity=".5" transform="rotate(${f1(ang)} ${f1(cx)} ${f1(cy)})" fill="${C.nailMix || '#7f86b0'}" stroke="${INK}" stroke-width="1.1"/>`;
        }
      });
      items.push({ z: set.reduce((s, q) => s + (q.A[2] + q.B[2]) / 2, 0) / set.length, svg: g });
    });
  }
  (opts.extra || []).forEach(e => items.push(e));
  items.sort((a, b) => a.z - b.z);
  let back = '', front = '', seen = false;
  for (const q of items) { if (q.isPalm) { seen = true; front += q.svg; continue; } if (!seen) back += q.svg; else front += q.svg; }
  return { sil, back, front };
}

module.exports = { buildHand, placeHand, drawHand, GRIPS, capsule, Rz, Rx, Ry, matMul, apply, hullPts, smoothClosed };
