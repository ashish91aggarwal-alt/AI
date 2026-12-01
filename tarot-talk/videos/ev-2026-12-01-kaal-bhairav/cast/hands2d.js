// Cartoon hand key drawings, authored as bezier paths (pure code), in the style of the
// owner's reference: rounded palm, tapered tube fingers with rounded tips, thin inner lines,
// thick outer line, distinct thumb with one crease and a nail.
// Local frame: wrist at (0,100), hand points toward +x. Prop axis (power grips) is the
// vertical line x = 132. Units are design units; scale ~0.62 px per unit on the figure.

const INK = '#150c10';
const f1 = v => (Math.round(v * 10) / 10).toString();

function X(cx, cy, ang, sc, mirror) {
  const c = Math.cos(ang * Math.PI / 180), s = Math.sin(ang * Math.PI / 180), mx = mirror ? -1 : 1;
  const pt = (x, y) => { const lx = x * sc * mx, ly = (y - 100) * sc; return [cx + lx * c - ly * s, cy + lx * s + ly * c]; };
  pt.path = d => d.replace(/(-?\d*\.?\d+),(-?\d*\.?\d+)/g, (_, a, b) => { const q = pt(+a, +b); return `${f1(q[0])},${f1(q[1])}`; });
  return pt;
}

// finger band: rounded left (fingertip tucked into the palm) and a fuller rounded right end (knuckle)
function band(x0, x1, y0, y1, bow = 2) {
  const h = y1 - y0, r0 = h * 0.45, r1 = h * 0.5;
  return `M${x0 + r0},${y0 + 1} C${(x0 + x1) / 2},${y0 - bow} ${x1 - r1},${y0 - bow} ${x1 - r1 * 0.6},${y0} ` +
    `C${x1 + r1 * 0.3},${y0 + 1} ${x1 + r1 * 0.3},${y1 - 1} ${x1 - r1 * 0.6},${y1} ` +
    `C${x1 - r1},${y1 + bow * 0.5} ${(x0 + x1) / 2},${y1 + bow * 0.5} ${x0 + r0},${y1 - 1} ` +
    `C${x0 - r0 * 0.4},${y1 - 2} ${x0 - r0 * 0.4},${y0 + 2} ${x0 + r0},${y0 + 1} Z`;
}

// narrow wrist (y 80..120, 40 units) flaring to a broad palm (y 56..152 at the knuckles)
function fingerTube(pts, w0, w1, rb) {
  // slender finger along a 3-point centre line, tapering w0 -> w1, rounded tip
  const [a, b, c] = pts;
  const n = (p, q) => { const dx = q[0] - p[0], dy = q[1] - p[1], d = Math.hypot(dx, dy) || 1; return [-dy / d, dx / d]; };
  const na = n(a, b), nb = n(a, c), nc = n(b, c);
  const L = [[a[0] + na[0] * w0 / 2, a[1] + na[1] * w0 / 2], [b[0] + nb[0] * (w0 + w1) / 4, b[1] + nb[1] * (w0 + w1) / 4], [c[0] + nc[0] * w1 / 2, c[1] + nc[1] * w1 / 2]];
  const R = [[a[0] - na[0] * w0 / 2, a[1] - na[1] * w0 / 2], [b[0] - nb[0] * (w0 + w1) / 4, b[1] - nb[1] * (w0 + w1) / 4], [c[0] - nc[0] * w1 / 2, c[1] - nc[1] * w1 / 2]];
  const dx = c[0] - b[0], dy = c[1] - b[1], d = Math.hypot(dx, dy) || 1, tx = dx / d * w1 * 0.9, ty = dy / d * w1 * 0.9;
  const f = p => `${f1(p[0])},${f1(p[1])}`;
  return `M${f(L[0])} Q${f(L[1])} ${f(L[2])} C${f([L[2][0] + tx, L[2][1] + ty])} ${f([R[2][0] + tx, R[2][1] + ty])} ${f(R[2])} Q${f(R[1])} ${f(R[0])}${rb ? (() => { const ex = a[0] - b[0], ey = a[1] - b[1], ed = Math.hypot(ex, ey) || 1, bx = ex / ed * w0 * 0.8, by = ey / ed * w0 * 0.8; return ` C${f([R[0][0] + bx, R[0][1] + by])} ${f([L[0][0] + bx, L[0][1] + by])} ${f(L[0])}`; })() : ''} Z`;
}
function thumbOpen([pts, w0, w1]) {
  // the thumb's own line: starts inside the palm (no cut at the root), runs along the underside, rounds the tip, fades back along the top
  const d = fingerTube(pts, w0, w1);
  const nums = d.match(/-?\d*\.?\d+/g).map(Number);
  const L0 = [nums[0], nums[1]], L1 = [nums[2], nums[3]], L2 = [nums[4], nums[5]], c1 = [nums[6], nums[7]], c2 = [nums[8], nums[9]], R2 = [nums[10], nums[11]], R1 = [nums[12], nums[13]], R0 = [nums[14], nums[15]];
  const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const t = 0.5, p01 = lerp(L0, L1, t), p12 = lerp(L1, L2, t), S = lerp(p01, p12, t);
  const u = 0.4, q01 = lerp(R2, R1, u), q12 = lerp(R1, R0, u), E = lerp(q01, q12, u);
  const f = p => `${f1(p[0])},${f1(p[1])}`;
  return `M${f(S)} Q${f(p12)} ${f(L2)} C${f(c1)} ${f(c2)} ${f(R2)} Q${f(q01)} ${f(E)}`;
}
const FIST = {
  // wrist narrow at x=0, palm flares to the knuckles at x~100
  palm: 'M-6,86 C22,84 44,70 70,60 C88,55 102,58 108,66 C114,90 114,122 106,146 C96,156 72,158 50,150 C30,142 16,122 -6,116 Z',
  fingers: [ // little (back) to index (front): curled over the shaft, knuckle bump on the right, tip tucked into the palm
    { d: band(96, 150, 132, 150, 2) },
    { d: band(92, 158, 111, 133, 3) },
    { d: band(90, 161, 89, 112, 3) },
    { d: band(92, 157, 67, 90, 2) },
  ],
  // short thumb lying along the index finger: one soft bend, rounded tip, no hook
  thumb: fingerTube([[34, 86], [78, 58], [112, 78]], 28, 21),
  thumbSil: fingerTube([[34, 86], [78, 58], [112, 78]], 28, 21),
  thumbPts: [[[34, 86], [78, 58], [112, 78]], 28, 21],
  thumbNail: null,
  thumbCrease: null,
  palmLine: 'M34,128 C52,120 70,116 86,118',
  tips: ['M98,72 C95,76 95,84 98,88', 'M96,94 C93,98 93,106 96,110', 'M96,116 C93,120 93,126 96,130', 'M98,136 C96,139 96,145 98,148'],
};

const OPEN_HUG = { // side view: slim palm under the bowl, fingers curl up and hug the bowl's far wall, thumb on the near rim
  palm: 'M-10,90 C20,88 50,86 80,86 C92,86 100,88 104,92 L106,112 C80,118 40,118 20,115 C8,113 -2,111 -10,111 Z',
  fingers: [
    { d: fingerTube([[94, 92], [134, 88], [142, 58]], 22, 18) },
    { d: fingerTube([[96, 99], [142, 96], [152, 64]], 23, 19) },
    { d: fingerTube([[96, 105], [146, 104], [160, 72]], 23, 19) },
    { d: fingerTube([[94, 111], [142, 112], [158, 84]], 22, 18) },
  ],
  thumb: fingerTube([[34, 100], [52, 86], [58, 66]], 22, 17),
  thumbPts: [[[34, 100], [52, 86], [58, 66]], 22, 17],
  thumbNail: null, thumbCrease: null,
  palmLine: 'M20,108 C46,110 72,110 96,106',
};
const OPEN_ULNAR = { // his left arm out to the side, palm up: the viewer sees the little-finger edge; thumb is on the far side, only its tip shows over the rim
  palm: 'M-10,88 C20,84 50,80 80,80 C94,80 102,84 106,90 L108,116 C80,124 40,124 18,120 C6,117 -2,114 -10,113 Z',
  fingers: [ // index (far) to little (near), following the bowl's lower wall
    { d: fingerTube([[94, 88], [132, 84], [142, 62]], 24, 19) },
    { d: fingerTube([[96, 95], [140, 93], [152, 70]], 25, 20) },
    { d: fingerTube([[96, 102], [142, 102], [155, 80]], 24, 19) },
    { d: fingerTube([[94, 109], [136, 111], [150, 92]], 22, 17.5) },
  ],
  thumb: fingerTube([[50, 84], [58, 50], [70, 22]], 18, 15),
  thumbPts: [[[50, 84], [58, 50], [70, 22]], 18, 15],
  thumbNail: null, thumbCrease: null,
  palmLine: 'M20,108 C46,110 72,110 96,106',
};
function jointFinger(J, W) {
  // one finger seen from the side as straight phalanx segments that bend at the joints (MCP, PIP, DIP), rounded tip
  const nrm = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1; return [-dy / d, dx / d]; };
  const L = [], R = [];
  for (let i = 0; i < J.length; i++) {
    const n0 = i > 0 ? nrm(J[i - 1], J[i]) : nrm(J[0], J[1]), n1 = i < J.length - 1 ? nrm(J[i], J[i + 1]) : n0;
    let n = [n0[0] + n1[0], n0[1] + n1[1]]; const d = Math.hypot(n[0], n[1]) || 1; n = [n[0] / d, n[1] / d];
    const k = 1 / Math.max(0.6, (n[0] * n0[0] + n[1] * n0[1]));
    L.push([J[i][0] + n[0] * W[i] / 2 * k, J[i][1] + n[1] * W[i] / 2 * k]); R.push([J[i][0] - n[0] * W[i] / 2 * k, J[i][1] - n[1] * W[i] / 2 * k]);
  }
  const e = J.length - 1, dx = J[e][0] - J[e - 1][0], dy = J[e][1] - J[e - 1][1], dd = Math.hypot(dx, dy), tx = dx / dd * W[e] * 0.75, ty = dy / dd * W[e] * 0.75;
  const f = p => `${f1(p[0])},${f1(p[1])}`;
  return `M${L.map(f).join(' L')} C${f([L[e][0] + tx, L[e][1] + ty])} ${f([R[e][0] + tx, R[e][1] + ty])} ${f(R[e])} L${R.slice(0, e).reverse().map(f).join(' L')} Z`;
}
const OPEN_SIDE = { // true side view from the little-finger edge: one palm wedge, the fingers read as one jointed finger that bends up at the knuckle, middle and end joints
  palm: 'M-10,91 C16,88 50,82 80,82 C88,82 94,86 97,90 L99,109 C90,117 70,121 44,120 C24,118 6,114 -10,110 Z',
  joints: [[96, 99], [126, 96], [142, 80], [146, 63]],
  widths: [32, 23, 18, 15],
  ring: { joints: [[94, 92], [120, 86], [133, 68], [135, 54]], widths: [28, 25, 21, 18] },
  thumb: null, thumbNail: null, thumbCrease: null,
  palmLine: 'M30,112 C52,114 74,114 94,110',
};
const OPEN_TOP = { // palm up, seen a little from above: broad oval palm, bowl sits in it, four fingertips curl up in front of the bowl
  palm: 'M-10,92 C14,84 50,70 92,70 C122,72 136,90 132,108 C126,126 92,134 50,128 C24,124 4,118 -10,112 Z',
  fingers: [
    { d: fingerTube([[112, 80], [138, 78], [146, 60]], 20, 17) },
    { d: fingerTube([[118, 92], [146, 92], [156, 72]], 21, 18) },
    { d: fingerTube([[118, 104], [146, 106], [156, 88]], 21, 18) },
    { d: fingerTube([[112, 116], [138, 120], [148, 104]], 19, 16) },
  ],
  thumb: fingerTube([[30, 120], [62, 124], [84, 110]], 24, 19),
  thumbPts: [[[30, 120], [62, 124], [84, 110]], 24, 19],
  thumbNail: null, thumbCrease: null,
  palmLine: 'M30,110 C56,116 84,116 104,108',
};
const FIST_IN = { thumb: fingerTube([[52, 74], [76, 90], [96, 112]], 26, 21), thumbPts: [[[52, 74], [76, 90], [96, 112]], 26, 21] };
const OPEN = { // side view of an upturned hand: slim palm, four fingers stacked in depth (far ones peek above the near one), tips lifting
  palm: 'M-10,90 C20,88 50,86 80,86 C92,86 100,88 104,92 L106,112 C80,118 40,118 20,115 C8,113 -2,111 -10,111 Z',
  fingers: [ // far to near
    { d: fingerTube([[92, 90], [128, 84], [146, 64]], 22, 18) },
    { d: fingerTube([[94, 97], [136, 93], [158, 74]], 23, 19) },
    { d: fingerTube([[94, 104], [140, 102], [162, 85]], 23, 19) },
    { d: fingerTube([[92, 110], [136, 111], [158, 97]], 22, 18) },
  ],
  thumb: fingerTube([[34, 100], [52, 86], [58, 66]], 22, 17),
  thumbPts: [[[34, 100], [52, 86], [58, 66]], 22, 17],
  thumbNail: null,
  thumbCrease: null,
  palmLine: 'M20,108 C46,110 72,110 96,106',
};

// draw one hand. Returns {palm: outline path that joins the body union, under: svg drawn under the
// prop-front (fingers behind the bowl), front: svg after the body, axis: prop line in world space}
let MASKN = 0;
function hand2d(kind, o, C) {
  const t = X(o.wrist[0], o.wrist[1], o.angle, o.scale, o.mirror), P = d => t.path(d);
  const lw = 4.2, iw = 2.4;
  const H = kind === 'open' ? (o.variant === 'hug' ? OPEN_HUG : o.variant === 'top' ? OPEN_TOP : o.variant === 'ulnar' ? OPEN_ULNAR : o.variant === 'side2' ? OPEN_SIDE : OPEN) : (o.thumbIn ? { ...FIST, ...FIST_IN, thumbSil: FIST_IN.thumb } : FIST);
  const fill = C.skin, sh = C.skinShade;
  let fingers = '', frontPaths = [];
  if (kind === 'open') {
    if (o.variant !== 'top') { const q0 = t(6, 100), q1 = t(40, 100), id = 'pm' + (++MASKN);
      fingers += `<defs><linearGradient id="${id}g" gradientUnits="userSpaceOnUse" x1="${f1(q0[0])}" y1="${f1(q0[1])}" x2="${f1(q1[0])}" y2="${f1(q1[1])}"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="${id}" maskUnits="userSpaceOnUse" x="-5000" y="-5000" width="10000" height="10000"><rect x="-5000" y="-5000" width="10000" height="10000" fill="url(#${id}g)"/></mask></defs>`;
      fingers += `<path d="${P(o.variant === 'side2' ? 'M-4,90 C16,88 50,82 80,82 C88,82 94,86 97,90 M99,110 C92,119 70,122 44,120 C24,118 6,114 -4,110.5' : o.variant === 'ulnar' ? 'M-4,87.5 C20,84 50,80 80,80 C94,80 102,84 106,90 M108,116 C80,124 40,124 18,120 C6,117 0,114.4 -4,113.6' : 'M-4,89.6 C20,88 50,86 80,86 C92,86 100,88 104,92 M106,112 C80,118 40,118 20,115 C8,113 0,111.4 -4,111.2')}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linecap="round" mask="url(#${id})"/>`; }
    if (o.variant === 'side2') {
      const ring = jointFinger(H.ring.joints, H.ring.widths), fg = jointFinger(H.joints, H.widths);
      frontPaths = [P(ring), P(fg)];
      const pmk = 'pk' + (++MASKN);


      fingers += `<path d="${P(ring.replace(/ Z$/, ''))}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round" stroke-linecap="round"/>`;

      fingers += `<path d="${P(fg.replace(/ Z$/, ''))}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round" stroke-linecap="round"/>`;
      // joint creases on the palm side of the bends
      fingers += `<path d="${P('M124,104 L129,100')}" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".55"/>`;
    } else if (o.variant === 'ulnar') {
      fingers += H.fingers.map(fg => `<path d="${P(fg.d.replace(/ Z$/, ''))}" fill="none" stroke="${INK}" stroke-width="${lw * 2}" stroke-linejoin="round" stroke-linecap="round"/>`).join('');
      fingers += H.fingers.map(fg => `<path d="${P(fg.d)}" fill="${fill}"/>`).join('');
      fingers += H.fingers.slice(1).map(fg => `<path d="${P(fg.d.replace(/ Z$/, ''))}" fill="none" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".5"/>`).join('');
    } else fingers += H.fingers.map(fg => `<path d="${P(fg.d)}" fill="${fill}"/><path d="${P(fg.d.replace(/ Z$/, ''))}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round" stroke-linecap="round"/>`).join('');
  } else H.fingers.forEach(fg => {
    fingers += `<path d="${P(fg.d)}" fill="${fill}" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round"/>`;
    if (fg.crease) { const [a, b, c, d] = fg.crease; fingers += `<path d="${P(`M${a},${b} C${a + 2},${(b + d) / 2} ${c + 2},${(b + d) / 2} ${c},${d}`)}" fill="none" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".7"/>`; }
  });
  const mid = 'tm' + (++MASKN), r0 = kind === 'open' ? (o.variant === 'top' ? t(34, 120) : t(38, 98)) : o.thumbIn ? t(52, 74) : t(46, 84), r1 = kind === 'open' ? (o.variant === 'top' ? t(54, 122) : t(50, 88)) : o.thumbIn ? t(66, 84) : t(74, 74);
  const maskDef = `<defs><linearGradient id="${mid}g" gradientUnits="userSpaceOnUse" x1="${f1(r0[0])}" y1="${f1(r0[1])}" x2="${f1(r1[0])}" y2="${f1(r1[1])}"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="${mid}" maskUnits="userSpaceOnUse" x="-5000" y="-5000" width="10000" height="10000"><rect x="-5000" y="-5000" width="10000" height="10000" fill="url(#${mid}g)"/></mask></defs>`;
  let thumb = !H.thumb ? '' : maskDef + (kind === 'open' ? `<path d="${P(H.thumb)}" fill="${fill}"/><path d="${P(thumbOpen(H.thumbPts))}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round" stroke-linecap="round" mask="url(#${mid})"/>`
    : `<path d="${P(H.thumbSil)}" fill="${fill}"/><path d="${P(thumbOpen(H.thumbPts))}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round" stroke-linecap="round" mask="url(#${mid})"/>`);
  if (H.thumbNail) thumb += `<path d="${P(H.thumbNail)}" fill="${C.nail}" stroke="${INK}" stroke-width="1.6"/>`;
  if (H.thumbCrease) thumb += `<path d="${P(H.thumbCrease)}" fill="none" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".7"/>`;
  let palmDetail = `<path d="${P(H.palmLine)}" fill="none" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".45"/>`;
  if (H.tips) H.tips.forEach(d => palmDetail += `<path d="${P(d)}" fill="none" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".55"/>`);
  const lip = false ? `<path d="${P('M-6,104 C30,100 86,96 110,98 L114,110 C84,113 44,113 -6,108 Z')}" fill="${fill}"/><path d="${P('M28,101 C56,97 86,97 108,99')}" fill="none" stroke="${INK}" stroke-width="${iw}" stroke-linecap="round" opacity=".6"/>` : '';
  const axis = kind === 'open' ? null : { A: t(124, 100), B: t(124, 40) };
  return { frontPaths, lip, palm: P(H.palm), thumbPath: (o.thumbIn || !H.thumb) ? P(H.palm) : P(H.thumbSil || H.thumb), fingerPaths: frontPaths, fingers, thumb, palmDetail, axis, t };
}

module.exports = { hand2d };
