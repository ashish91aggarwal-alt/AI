// Kaal Bhairav v2 - scripture-led design, hand-inked look, code only.
// Sources used for the design (see cast sheet): Kalabhairava Ashtakam (snake sacred
// thread, moon on head, dark body, fangs, gem sandals, compassion), Chola bronze
// iconography (flaming hair nimbus, bulging eyes, furrowed brows, serpent belt,
// yoga sash, drum in upper right hand), dog as vahana, garland of red flowers.
// Body = continuous skinned tubes merged into one silhouette (no bolted joints).

const INK = '#150c10';
const HR = require('./hand3d');
const { hand2d } = require('./hands2d');
const HAND_SCALE = 0.83; // px per mm: 190 mm hand = 157 px face (chin to hairline)
const lerp = (a, b, t) => a + (b - a) * t;
const f1 = v => v.toFixed(1);
let uid = 0, SEED = 11, ANIM_T = 0;
const rnd = () => (SEED = (SEED * 16807) % 2147483647) / 2147483647;

// ---------- curves ----------
function catmull(pts, n = 14) {
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
}
function profile(ws, t) { const k = ws.length - 1, s = Math.min(k - 1e-9, t * k), i = Math.floor(s); return lerp(ws[i], ws[i + 1], s - i); }
// variable-width ribbon along a spline; widths = profile from start to end
function ribbon(pts, ws, caps = true) {
  const c = catmull(pts), n = c.length - 1, L = [], R = [];
  for (let i = 0; i <= n; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(n, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    const w = Math.max(0.3, profile(ws, i / n) / 2);
    L.push([c[i][0] - dy * w, c[i][1] + dx * w]); R.push([c[i][0] + dy * w, c[i][1] - dx * w]);
  }
  const f = p => `${f1(p[0])},${f1(p[1])}`;
  const w0 = Math.max(0.3, ws[0] / 2), w1 = Math.max(0.3, ws[ws.length - 1] / 2);
  return `M${f(L[0])}` + L.slice(1).map(p => `L${f(p)}`).join('') + (caps ? `A${f1(w1)},${f1(w1)} 0 0 0 ${f(R[n])}` : `L${f(R[n])}`) +
    R.slice(0, n).reverse().map(p => `L${f(p)}`).join('') + (caps ? `A${f1(w0)},${f1(w0)} 0 0 0 ${f(L[0])}` : '') + 'Z';
}
// hand-inked tapered stroke
function ink(pts, w = 4, col = INK, op = 1) { return `<path d="${ribbon(pts, [w * 0.15, w, w, w * 0.15])}" fill="${col}" opacity="${op}"/>`; }
function celMulti(parts, base, shade, k, ky) {
  const id = 'c' + (uid++);
  const all = parts.map(d => `<path d="${d}"/>`).join('');
  return `<clipPath id="${id}">${all}</clipPath><g clip-path="url(#${id})">` +
    `<g fill="${shade}">${all}</g><rect width="1080" height="1920" fill="url(#hatch)"/>` +
    `<g fill="${base}" transform="translate(${-k},${-ky})" filter="url(#soft15)">${all}</g></g>`;
}
function cel(d, base, shade, k, ky, hatch = true) {
  const id = 'c' + (uid++);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/>${hatch ? `<path d="${d}" fill="url(#hatch)"/>` : ''}<path d="${d}" fill="${base}" transform="translate(${-k},${-ky})"/></g>`;
}


// transform every "x,y" pair of an absolute path (M/L/C/Q/Z only)
function T(cx, cy, ang = 0, sx = 1, sy = 1) {
  const c = Math.cos(ang * Math.PI / 180), s = Math.sin(ang * Math.PI / 180);
  const pt = (x, y) => { x *= sx; y *= sy; return [cx + x * c - y * s, cy + x * s + y * c]; };
  pt.path = d => d.replace(/(-?\d*\.?\d+),(-?\d*\.?\d+)/g, (_, a, b) => { const q = pt(+a, +b); return `${f1(q[0])},${f1(q[1])}`; });
  return pt;
}
// part of a limb ribbon between t0 and t1, widened: used for bands that wrap the limb
function ribbonPart(pts, ws, t0, t1, extra = 3) {
  const c = catmull(pts), n = c.length - 1, i0 = Math.round(t0 * n), i1 = Math.round(t1 * n), L = [], R = [];
  for (let i = i0; i <= i1; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(n, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    const w = profile(ws, i / n) / 2 + extra;
    L.push([c[i][0] - dy * w, c[i][1] + dx * w]); R.push([c[i][0] + dy * w, c[i][1] - dx * w]);
  }
  const f = p => `${f1(p[0])},${f1(p[1])}`;
  return { d: `M${f(L[0])}` + L.slice(1).map(p => `L${f(p)}`).join('') + R.reverse().map(p => `L${f(p)}`).join('') + 'Z', mid: c[Math.round((i0 + i1) / 2)] };
}

// ---- FIST around a prop axis. Local frame: prop axis = local y through x=0,
// wrist on local -x side at (-46,-3), knuckles on +x, index finger at top (y<0).
const FIST_SIL = 'M-58,-25 C-44,-36 -24,-40 -6,-40 C10,-42 26,-38 33,-29 C40,-21 40,-13 34,-8 C41,-3 41,7 34,10 C40,15 38,24 31,26 C35,31 31,38 22,39 C8,42 -10,38 -24,32 C-38,26 -48,20 -56,16 Z';
const WRIST_L = [-42, -3];
function fistAt(wrist, ang, sx, sy, sc) {
  // returns transform so that local WRIST_L lands on the given wrist point
  const c = Math.cos(ang * Math.PI / 180), s = Math.sin(ang * Math.PI / 180);
  const lx = WRIST_L[0] * sx * sc, ly = WRIST_L[1] * sy * sc;
  const cx = wrist[0] - (lx * c - ly * s), cy = wrist[1] - (lx * s + ly * c);
  const t = T(cx, cy, ang, sx * sc, sy * sc); t.center = [cx, cy]; return t;
}
function fistDetail(t, C) {
  const P = d => t.path(d);
  let s = '';
  // finger separations (staggered), knuckle creases
  s += `<path d="${P('M6,-9 C16,-10 26,-9 34,-8')}" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
  s += `<path d="${P('M4,9 C14,8 24,9 34,10')}" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
  s += `<path d="${P('M2,25 C12,24 22,25 31,26')}" fill="none" stroke="${INK}" stroke-width="2.8" stroke-linecap="round"/>`;
  s += `<path d="${P('M22,-30 C27,-26 27,-18 24,-14 M24,-4 C28,0 28,6 25,9 M22,13 C26,17 25,22 22,25')}" fill="none" stroke="${INK}" stroke-width="2" opacity=".6"/>`;
  s += `<path d="${P('M-34,-30 C-30,-10 -30,14 -36,24')}" fill="none" stroke="${INK}" stroke-width="2.2" opacity=".45"/>`;
  // thumb wrapped across index + middle at the top of the fist
  s += `<path d="${P('M-40,-28 C-30,-46 0,-48 20,-36 C28,-31 27,-20 18,-19 C6,-19 -8,-20 -20,-16 C-30,-13 -38,-18 -40,-28 Z')}" fill="${C.skin}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<path d="${P('M-30,-22 C-18,-30 0,-32 14,-27 C2,-24 -14,-22 -30,-22 Z')}" fill="${C.skinShade}" opacity=".7"/>`;
  s += `<path d="${P('M12,-34 C19,-34 22,-28 19,-24 C15,-24 12,-27 12,-34 Z')}" fill="${C.nail}" stroke="${INK}" stroke-width="1.5"/>`;
  return s;
}
// ---- open palm cupping the kapala. Local: wrist at 0,0, palm goes +x.
const PALM_SIL = 'M-22,-26 C4,-30 40,-28 66,-30 C72,-38 80,-38 84,-32 C90,-38 98,-36 100,-28 C106,-24 108,-14 104,-6 C104,6 98,14 88,18 C64,26 28,28 4,24 C-12,22 -22,12 -24,-4 Z';
function kapalaBowl(c, C, sc = 1, rot = 0) {
  const [x, y] = c; let s = `<g transform="translate(${f1(x)},${f1(y)}) rotate(${rot}) scale(${sc})">`;
  // skull-cap seen from the front: ovoid vault, rim = cut line just above the brow
  const body = 'M-62,0 C-66,24 -40,48 0,50 C40,48 66,24 62,0 C40,10 -40,10 -62,0 Z';
  s += `<path d="${body}" fill="${C.bone}"/><path d="M-60,14 C-50,36 -30,48 0,50 C30,48 52,36 60,14 C40,30 -40,30 -60,14 Z" fill="#c9b78e"/>`;
  s += `<path d="M-54,10 C-40,30 -20,40 -6,42 C-30,30 -44,20 -50,6 Z M30,30 C40,26 50,18 56,8 C50,22 40,34 26,40 Z" fill="#a8916a" opacity=".7"/>`;
  s += `<path d="M20,4 C40,8 58,10 60,0 C66,24 44,46 10,50 C34,40 44,22 20,4 Z" fill="${C.boneShade}" opacity=".75"/>`;
  s += `<path d="${body}" fill="none" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>`;
  // brow ridge on the front edge with two shallow eye-socket notches
  s += `<path d="M-58,6 C-50,14 -36,18 -22,16" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
    // wavy sagittal + short coronal suture
  s += `<path d="M-10,16 l4,5 l-4,5 l4,5 l-4,5 l4,5" fill="none" stroke="#2a1c14" stroke-width="3.5" stroke-linejoin="round"/>`;
  s += `<path d="M24,12 C22,24 30,34 26,46" fill="none" stroke="${INK}" stroke-width="2.6"/>`;
  // rim (ovoid 124x40) with dark inner shadow and red contents
  s += `<path d="M-62,0 C-60,-9 -44,-15 -30,-16 L-26,-13 L-20,-17 C-8,-18 4,-18 14,-17 L18,-13 L24,-17 C40,-15 58,-10 62,0 L58,3 L61,7 C50,14 30,17 10,17 L6,14 L0,17 C-24,17 -46,13 -60,6 L-57,3 Z" fill="${C.bone}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<ellipse cx="0" cy="1" rx="54" ry="8" fill="#3a1a14"/><ellipse cx="0" cy="2" rx="50" ry="5.5" fill="${C.bowlIn}"/>`;
  s += `<path d="M-40,1 C-24,-4 -4,-5 12,-4" fill="none" stroke="#a83232" stroke-width="2.2" opacity=".8"/>`;
  return s + '</g>';
}
function cupFingers(t, C) {
  // curled fingers BEHIND the bowl: only the tips rise above the far rim
  const P = d => t.path(d); let s = '';
  [[0, 0], [14, 3], [28, 7]].forEach(([dx, dy]) => {
    const x0 = 66 + dx, y0 = -24 + dy;
    s += `<path d="${P(`M${x0 - 6},${y0} C${x0 - 8},${y0 - 30} ${x0 - 4},${y0 - 56} ${x0 + 6},${y0 - 62} C${x0 + 14},${y0 - 64} ${x0 + 18},${y0 - 56} ${x0 + 16},${y0 - 46} C${x0 + 14},${y0 - 30} ${x0 + 12},${y0 - 14} ${x0 + 10},${y0} Z`)}" fill="${C.skin}" stroke="${INK}" stroke-width="3.4" stroke-linejoin="round"/>`;
    s += `<path d="${P(`M${x0 + 2},${y0 - 60} C${x0 + 8},${y0 - 64} ${x0 + 14},${y0 - 60} ${x0 + 13},${y0 - 54} C${x0 + 8},${y0 - 54} ${x0 + 4},${y0 - 56} ${x0 + 2},${y0 - 60} Z`)}" fill="${C.nail}" stroke="${INK}" stroke-width="1.3"/>`;
  });
  return s;
}

function cupThumb(t, C) {
  // thumb lies along the near rim, in front of the bowl
  const P = d => t.path(d);
  return `<path d="${P('M-12,-60 C-4,-68 12,-70 26,-66 C32,-64 32,-58 26,-56 C14,-54 2,-54 -8,-50 Z')}" fill="${C.skin}" stroke="${INK}" stroke-width="3.8" stroke-linejoin="round"/>` +
    `<path d="${P('M-4,-60 C4,-64 12,-64 20,-62')}" fill="none" stroke="${C.skinShade}" stroke-width="5" stroke-linecap="round" opacity=".7"/>` +
    `<path d="${P('M20,-65 C26,-66 30,-62 28,-58 C24,-58 21,-61 20,-65 Z')}" fill="${C.nail}" stroke="${INK}" stroke-width="1.3"/>`;
}

// ---------- pose ----------
function pose() {
  return {
    head: [548, 556], tilt: -4,
    uL: [[420, 722], [272, 642], [252, 504]],      // his right upper: damaru, pinch at the drum waist (precision grip)
    uR: [[668, 722], [796, 756], [912, 716]],      // his left upper: trishul, forearm out and up, shaft vertical (~30 deg ulnar)
    lL: [[436, 768], [316, 888], [232, 922]],      // his right lower: khadga in reverse grip, point down beside him
    lR: [[652, 768], [740, 894], [870, 966]],      // his left lower: kapala on the upturned palm
    legL: [[494, 1060], [486, 1300], [466, 1556]],
    legR: [[592, 1030], [604, 1286], [612, 1560]],
    expr: 'stern',
  };
}
const ARM_W = [74, 82, 62, 54, 50, 38, 27, 22];
const ARM_W_CUP = [74, 82, 62, 52, 44, 32, 21, 17];   // deltoid, biceps, elbow, forearm swell, wrist
const LEG_W = [104, 96, 84, 62, 72, 64, 44];   // thigh, knee, calf, ankle

// ---------- body ----------
function torso() {
  return 'M396,700 C428,680 476,672 548,672 C620,672 666,680 700,700 C722,770 706,836 680,884 C664,918 652,962 648,1016 L448,1016 C444,962 432,918 416,884 C390,836 376,770 396,700Z';
}
function neck(p) { const [x] = p.head; return `M${x - 46},604 C${x - 44},640 ${x - 52},676 ${x - 64},700 L${x + 64},700 C${x + 52},676 ${x + 44},640 ${x + 46},604Z`; }
function headShape(p) {
  const [x, y] = p.head;
  return `M${x - 76},${y - 30} C${x - 80},${y - 108} ${x + 80},${y - 108} ${x + 76},${y - 30} C${x + 78},${y + 16} ${x + 66},${y + 56} ${x + 38},${y + 84} C${x + 20},${y + 100} ${x - 20},${y + 100} ${x - 38},${y + 84} C${x - 66},${y + 56} ${x - 78},${y + 16} ${x - 76},${y - 30}Z`;
}
function ears(p) { const [x, y] = p.head; return [`M${x - 74},${y - 16} C${x - 104},${y - 30} ${x - 106},${y + 30} ${x - 72},${y + 34}Z`, `M${x + 74},${y - 16} C${x + 104},${y - 30} ${x + 106},${y + 30} ${x + 72},${y + 34}Z`]; }
function feet(p) {
  // feet with toes; relaxed foot turned toward the viewer (shorter), weight foot turned out
  const fo = (a, s, k) => `M${a[0] - 22 * s},${a[1] - 10} C${a[0] - 30 * s},${a[1] + 12} ${a[0] - 60 * s * k},${a[1] + 26} ${a[0] - 62 * s * k},${a[1] + 40} C${a[0] - 56 * s * k},${a[1] + 50} ${a[0] - 46 * s * k},${a[1] + 48} ${a[0] - 40 * s * k},${a[1] + 50} C${a[0] - 32 * s * k},${a[1] + 52} ${a[0] - 24 * s * k},${a[1] + 50} ${a[0] - 18 * s * k},${a[1] + 51} C${a[0] - 8 * s * k},${a[1] + 52} ${a[0]},${a[1] + 50} ${a[0] + 8 * s},${a[1] + 50} C${a[0] + 20 * s},${a[1] + 50} ${a[0] + 26 * s},${a[1] + 40} ${a[0] + 24 * s},${a[1] + 20} C${a[0] + 24 * s},${a[1] + 6} ${a[0] + 22 * s},${a[1]} ${a[0] + 20 * s},${a[1] - 10} Z`;
  return [fo(p.legL[2], 1, 0.7), fo(p.legR[2], -1, 1)];
}
function toeLines(p) {
  // big toe + four smaller toes along the front edge, instep line
  const tl = (a, s, k) => {
    let o = `<path d="M${a[0] - 8 * s},${a[1] + 4} C${a[0] - 22 * s * k},${a[1] + 18} ${a[0] - 40 * s * k},${a[1] + 28} ${a[0] - 52 * s * k},${a[1] + 34}" fill="none" stroke="${INK}" stroke-width="2.2" opacity=".55"/>`;
    const toes = [[-56, 4, 39], [-45, 4.6, 42], [-34, 5.2, 44], [-22, 6, 46], [-6, 10, 46]];
    toes.forEach(([o2, r, dy]) => { const tx = a[0] + o2 * s * k, ty = a[1] + dy; o += `<path d="M${f1(tx - r)},${f1(ty - r * .4)} C${f1(tx - r)},${f1(ty + r * .9)} ${f1(tx + r)},${f1(ty + r * .9)} ${f1(tx + r)},${f1(ty - r * .4)}" fill="#2f4e84" stroke="${INK}" stroke-width="2"/>`; });
    o += `<path d="M${a[0] + 4 * s},${a[1] + 6} C${a[0] - 2 * s},${a[1] + 20} ${a[0] - 6 * s * k},${a[1] + 32} ${a[0] - 8 * s * k},${a[1] + 40}" fill="none" stroke="${INK}" stroke-width="2" opacity=".5"/>`;
    return o;
  };
  return tl(p.legL[2], 1, 0.7) + tl(p.legR[2], -1, 1);
}

function anatomy(p, C) {
  let s = '';
  const L = (pts, w = 3.4, op = 0.75) => s += ink(pts, w, INK, op);
  // collarbones, sternum, pecs
  L([[452, 706], [500, 720], [540, 716]], 3); L([[644, 706], [596, 720], [556, 716]], 3);
  L([[432, 760], [470, 806], [520, 818], [546, 800]], 4.2); L([[664, 760], [626, 806], [576, 818], [550, 800]], 4.2);
  L([[548, 730], [548, 790]], 2.4, .5);
  // abdomen: linea alba + 3 rows, obliques, navel
  L([[548, 828], [548, 990]], 2.6, .6);
  [[860, 34], [906, 32], [950, 28]].forEach(([y, w]) => { L([[548 - w - 6, y + 4], [548 - w * .4, y - 4], [544, y]], 2.6, .6); L([[548 + w + 6, y + 4], [548 + w * .4, y - 4], [552, y]], 2.6, .6); });
  L([[470, 860], [486, 930], [500, 1000]], 3, .6); L([[626, 860], [610, 930], [596, 1000]], 3, .6);
  L([[440, 840], [452, 852]], 2.6, .6); L([[436, 864], [450, 876]], 2.6, .6); L([[656, 840], [644, 852]], 2.6, .6); L([[660, 864], [646, 876]], 2.6, .6);
  s += `<path d="M542,984 c4,8 10,8 14,0" fill="none" stroke="${INK}" stroke-width="3"/>`;
  // arms: deltoid split, biceps line, elbow crease
  const armLines = (q, sd) => {
    const [a, e, w] = q;
    const m = (t, u, v) => [lerp(u[0], v[0], t), lerp(u[1], v[1], t)];
    const d1 = m(.35, a, e), d2 = m(.6, a, e);
    L([[d1[0] + 8 * sd, d1[1] - 10], [d2[0], d2[1]], [m(.85, a, e)[0], m(.85, a, e)[1] + 6]], 2.8, .55);
    L([[e[0] - 8, e[1] + 4], [e[0] + 6, e[1] + 8]], 2.6, .6);
    const f1p = m(.3, e, w), f2p = m(.7, e, w);
    L([[f1p[0] + 6 * sd, f1p[1]], [f2p[0] + 4 * sd, f2p[1]]], 2.4, .45);
  };
  armLines(p.uL, 1); armLines(p.uR, -1); armLines(p.lL, 1); armLines(p.lR, -1);
  // legs: knee caps, calf split
  [p.legL, p.legR].forEach((g, i) => {
    const k = g[1];
    s += `<path d="M${k[0] - 18},${k[1] + 12} C${k[0] - 8},${k[1] + 22} ${k[0] + 10},${k[1] + 22} ${k[0] + 18},${k[1] + 10} C${k[0] + 10},${k[1] + 30} ${k[0] - 10},${k[1] + 30} ${k[0] - 18},${k[1] + 12} Z" fill="${C.skinShade}" opacity=".8"/>`;
    L([[k[0] + (i ? -14 : 14), k[1] + 50], [lerp(k[0], g[2][0], .45) + (i ? -18 : 18), lerp(k[1], g[2][1], .4)], [lerp(k[0], g[2][0], .75), lerp(k[1], g[2][1], .78)]], 2.8, .55);
  });
  // neck tendons (sternocleidomastoid) and Nilakantha band
  const [x] = p.head;
  L([[x - 30, 616], [x - 20, 660], [x - 4, 700]], 2.6, .6); L([[x + 30, 616], [x + 20, 660], [x + 4, 700]], 2.6, .6);
  return s;
}

// ---------- hair: flaming nimbus (jvala-kesha) ----------
function hairNimbus(p, C) {
  const [x, y] = p.head; let back = '', front = '';
  SEED = 31;
  // 1) fire: tapered S-curved flame tongues, sharp tips, bases merging, tallest at the crown
  const N = 15, fire = [];
  for (let i = 0; i < N; i++) {
    const u = i / (N - 1), a = -Math.PI * (0.94 - 0.88 * u) + (rnd() - .5) * 0.08; // from left-ish up to right-ish
    const crown = Math.sin(Math.PI * u);
    const len = (70 + 190 * Math.pow(crown, 1.4) + rnd() * 40), ph = rnd() * 6, amp = 14 + rnd() * 14; const lenA = len * (1 + 0.07 * Math.sin(ANIM_T * 9 + ph * 3));
    const ca = Math.cos(a), sa = Math.sin(a), pts = [];
    for (let k = 0; k <= 7; k++) {
      const t = k / 7, r = 66 + lenA * t, wob = Math.sin(t * 6.5 + ph + ANIM_T * 5) * amp * t;
      pts.push([x + ca * r - sa * wob, y - 40 + sa * r + ca * wob]);
    }
    fire.push({ pts, w: 46 + rnd() * 16 });
  }
  back += `<g filter="url(#b10)" opacity=".8">` + fire.map(f => `<path d="${ribbon(f.pts, [f.w * 1.3, f.w * 1.2, f.w * .9, f.w * .6, .5])}" fill="#ff5a1f"/>`).join('') + `</g>`;
  back += fire.map(f => `<path d="${ribbon(f.pts, [f.w, f.w * .95, f.w * .7, f.w * .42, f.w * .18, .5])}" fill="#e2401c" stroke="${INK}" stroke-width="3.5" stroke-linejoin="round"/>`).join('');
  back += fire.map(f => `<path d="${ribbon(f.pts.slice(0, 7), [f.w * .62, f.w * .6, f.w * .42, f.w * .22, .5])}" fill="#ff8a1f"/>`).join('');
  back += fire.map(f => `<path d="${ribbon(f.pts.slice(0, 5), [f.w * .3, f.w * .28, f.w * .16, .5])}" fill="#ffd23f"/>`).join('');
  // 2) matted locks (jata) close to the head, in front of the fire
  for (let i = 0; i < 11; i++) {
    const u = i / 10, a = -Math.PI * (0.98 - 0.96 * u), ca = Math.cos(a), sa = Math.sin(a);
    const len = 46 + 40 * Math.sin(Math.PI * u) + rnd() * 18, pts = [];
    for (let k = 0; k <= 4; k++) { const t = k / 4, r = 58 + len * t, wob = Math.sin(t * 5 + i) * 8 * t; pts.push([x + ca * r - sa * wob, y - 34 + sa * r + ca * wob]); }
    back += `<path d="${ribbon(pts, [30, 28, 22, 14, 5])}" fill="${i % 2 ? C.hair : C.hair2}" stroke="${INK}" stroke-width="3.5" stroke-linejoin="round"/>`;
    back += ink(pts.slice(0, 4).map(q => [q[0] + 3, q[1]]), 1.8, '#5a3a2c', .9);
  }
  // crown band, crescent moon
  front += `<path d="M${x - 80},${y - 70} C${x - 40},${y - 102} ${x + 40},${y - 102} ${x + 80},${y - 70} L${x + 76},${y - 48} C${x + 40},${y - 74} ${x - 40},${y - 74} ${x - 76},${y - 48}Z" fill="${C.gold}" stroke="${INK}" stroke-width="5"/>`;
  for (let i = -3; i <= 3; i++) front += `<circle cx="${x + i * 21}" cy="${y - 78 + Math.abs(i) * 3.4}" r="5.5" fill="${i ? C.gem : C.gem2}" stroke="${INK}" stroke-width="2"/>`;
  // topknot bun of coiled jata around the cobra
  front += `<path d="M${x - 2},${y - 90} C${x - 14},${y - 130} ${x + 14},${y - 166} ${x + 50},${y - 158} C${x + 88},${y - 150} ${x + 96},${y - 108} ${x + 70},${y - 90} Z" fill="#4a2f24" stroke="${INK}" stroke-width="4"/>`;
  [0, 1, 2].forEach(i => front += `<path d="M${x + 4 + i * 6},${y - 100 - i * 18} C${x + 20 + i * 4},${y - 124 - i * 16} ${x + 70 - i * 6},${y - 124 - i * 14} ${x + 80 - i * 8},${y - 98 - i * 16}" fill="none" stroke="#8a5a40" stroke-width="5" stroke-linecap="round"/>` + ink([[x + 4 + i * 6, y - 96 - i * 18], [x + 44, y - 116 - i * 16], [x + 80 - i * 8, y - 94 - i * 16]], 2, INK, .7));
  front += cobra(x + 48, y - 168, 1, C, 10);
  // crescent moon in front of the jata, his right side (screen-left), tilted
  front += `<g transform="translate(${x - 96},${y - 120}) rotate(-24) scale(1.2)"><path d="M0,-34 C-34,-26 -40,18 -6,32 C-22,14 -22,-16 0,-34 Z" fill="${C.moon}" stroke="${INK}" stroke-width="4"/></g>`;
  return { back, front };
}

// front-view hooded cobra: flared hood with spectacle mark, small head, forked tongue
function cobra(cx, cy, sc, C, rot = 8) {
  const t = T(cx, cy, rot, sc, sc); const P = d => t.path(d);
  // hood tapers smoothly into the neck; dark green with a thin pale rim; almond eyes, no highlights
  let s = `<path d="${P('M0,-26 C-10,-26 -26,-22 -34,-10 C-40,0 -36,14 -24,24 C-16,30 -11,40 -9,56 L-7,78 L7,78 L9,56 C11,40 16,30 24,24 C36,14 40,0 34,-10 C26,-22 10,-26 0,-26 Z')}" fill="#2f6e30" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<path d="${P('M-26,-6 C-26,8 -20,20 -10,28 M26,-6 C26,8 20,20 10,28')}" fill="none" stroke="#9cc27a" stroke-width="2.2" opacity=".8"/>`;
  s += `<path d="${P('M0,-14 C-8,-8 -10,6 -6,18 C-3,26 3,26 6,18 C10,6 8,-8 0,-14 Z')}" fill="#4f8a44" opacity=".8"/>`;
  s += `<path d="${P('M-12,-24 C-14,-46 14,-46 12,-24 C8,-18 -8,-18 -12,-24 Z')}" fill="#3a7a36" stroke="${INK}" stroke-width="3"/>`;
  s += `<path d="${P('M-9,-38 L-3,-36 L-4,-34 L-9,-35 Z')}" fill="#1a0f0c"/><path d="${P('M9,-38 L3,-36 L4,-34 L9,-35 Z')}" fill="#1a0f0c"/>`;
  s += `<path d="${P('M0,-20 L0,-12 L-3,-8 M0,-12 L3,-8')}" fill="none" stroke="#c4384a" stroke-width="1.8"/>`;
  return s;
}
// ---------- face with expressions ----------
const EXPR = {
  stern: { brow: 1, browUp: 0, eyeOpen: 0.9, iris: 1, mouth: 'closed', creases: 1 },
  roar: { brow: 1.25, browUp: 6, eyeOpen: 1.2, iris: 0.85, mouth: 'open', creases: 1.4 },   // attahasa
  grace: { brow: 0.35, browUp: -2, eyeOpen: 0.62, iris: 1, mouth: 'smile', creases: 0.5 },   // kripakara
};
function face(p, C) {
  const E0 = EXPR[p.expr] || EXPR.stern, E = { ...E0, eyeOpen: E0.eyeOpen * (1 - (p.blink || 0) * .92) }, LK = p.look || 0, [x, y] = p.head; let s = '';
  // shadow planes: under the brow ridge, sides of the cheeks, under the nose and moustache
  s += `<path d="M${x - 72},${y - 14} C${x - 40},${y - 4} ${x - 16},${y - 6} ${x},${y - 2} C${x + 16},${y - 6} ${x + 40},${y - 4} ${x + 72},${y - 14} L${x + 72},${y - 2} C${x + 40},${y + 10} ${x + 16},${y + 8} ${x},${y + 12} C${x - 16},${y + 8} ${x - 40},${y + 10} ${x - 72},${y - 2} Z" fill="${C.skinShade}" opacity=".55"/>`;
  s += `<path d="M${x + 76},${y - 10} C${x + 74},${y + 30} ${x + 62},${y + 60} ${x + 38},${y + 84} C${x + 50},${y + 56} ${x + 56},${y + 26} ${x + 54},${y - 6} Z" fill="${C.skinShade}" opacity=".7"/>`;
  s += `<path d="M${x - 76},${y - 10} C${x - 74},${y + 30} ${x - 66},${y + 52} ${x - 52},${y + 70} C${x - 60},${y + 46} ${x - 64},${y + 20} ${x - 64},${y - 6} Z" fill="${C.skinShade}" opacity=".45"/>`;
  s += `<path d="M${x - 36},${y + 66} C${x - 12},${y + 80} ${x + 12},${y + 80} ${x + 36},${y + 66} L${x + 30},${y + 90} C${x + 10},${y + 98} ${x - 10},${y + 98} ${x - 30},${y + 90} Z" fill="${C.skinShade}" opacity=".5"/>`;
  // tripundra (three ash lines) and the third eye
  for (let i = 0; i < 3; i++) s += ink([[x - 58, y - 50 + i * 11], [x, y - 58 + i * 11], [x + 58, y - 50 + i * 11]], 6.5, C.ash);
  s += `<path d="M${x},${y - 74} C${x + 11},${y - 62} ${x + 11},${y - 44} ${x},${y - 32} C${x - 11},${y - 44} ${x - 11},${y - 62} ${x},${y - 74}Z" fill="${C.eyeWhite}" stroke="${INK}" stroke-width="3.5"/>`;
  s += `<circle cx="${x}" cy="${y - 53}" r="6.5" fill="${C.iris}"/><circle cx="${x}" cy="${y - 53}" r="2.8" fill="${INK}"/>`;
  // furrowed brows (flame-like), glabella creases
  const brow = sd => {
    const b = E.brow, u = E.browUp;
    return `<path d="M${x + sd * 10},${y - 18 + 6 * b} C${x + sd * 26},${y - 30 - 2 * b} ${x + sd * 48},${y - 34 - u} ${x + sd * 70},${y - 24 - u * 1.4} C${x + sd * 76},${y - 30 - u} ${x + sd * 80},${y - 38 - u} ${x + sd * 78},${y - 44 - u} C${x + sd * 70},${y - 24 - u} ${x + sd * 50},${y - 18} ${x + sd * 14},${y - 10 + 6 * b}Z" fill="${C.hair}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`;
  };
  s += brow(-1) + brow(1);
  if (E.brow > 0.6) { s += ink([[x - 6, y - 26], [x - 4, y - 14]], 2.4, INK, .7) + ink([[x + 6, y - 26], [x + 4, y - 14]], 2.4, INK, .7); }
  // bulging round eyes (vartula), heavy upper lids, lower lids, red rims for fury
  const eye = sd => {
    const ex = x + sd * 36, ey = y, o = E.eyeOpen, r = 17;
    let e = `<ellipse cx="${ex}" cy="${ey}" rx="${r + 4}" ry="${r * o}" fill="${C.eyeWhite}" stroke="${INK}" stroke-width="3"/><ellipse cx="${ex}" cy="${ey}" rx="${r + 1}" ry="${r * o - 2}" fill="url(#redRim)"/>`;
    const id = 'e' + (uid++);
    e += `<clipPath id="${id}"><ellipse cx="${ex}" cy="${ey}" rx="${r + 4}" ry="${r * o}"/></clipPath><g clip-path="url(#${id})">`;
    e += `<circle cx="${ex - sd * 2 + LK}" cy="${ey + 1}" r="${11 * E.iris}" fill="${C.iris}"/><circle cx="${ex - sd * 2 + LK}" cy="${ey + 1}" r="${11 * E.iris}" fill="url(#irisG)"/><circle cx="${ex - sd * 2 + LK}" cy="${ey + 1}" r="${4.6 * E.iris}" fill="${INK}"/><circle cx="${ex - sd * 5 + LK}" cy="${ey - 3}" r="2.4" fill="#fff"/>`;
    e += `<rect x="${ex - 30}" y="${ey - 40}" width="60" height="${40 - r * o + 6}" fill="${C.skinShade}"/></g>`;
    e += ink([[ex - sd * 26, ey + 2], [ex - sd * 10, ey - r * o - 3], [ex + sd * 12, ey - r * o - 2], [ex + sd * 26, ey - 4]], 6.5);
    e += ink([[ex - sd * 20, ey + r * o * .6], [ex, ey + r * o + 2], [ex + sd * 20, ey + r * o * .5]], 2.6, INK, .85);
    if (E.creases > 1.2) e += ink([[ex - sd * 18, ey + r * o + 8], [ex + sd * 14, ey + r * o + 10]], 2, INK, .5);
    return e;
  };
  s += eye(-1) + eye(1);
  // nose
  s += ink([[x - 2, y + 2], [x - 8, y + 26], [x - 16, y + 38]], 3.2) + ink([[x - 16, y + 38], [x, y + 44], [x + 16, y + 38]], 3.4) + `<ellipse cx="${x - 9}" cy="${y + 40}" rx="3.4" ry="2.2" fill="${INK}"/><ellipse cx="${x + 9}" cy="${y + 40}" rx="3.4" ry="2.2" fill="${INK}"/>`;
  // cheekbones, under-eye, chin
  s += ink([[x - 70, y + 8], [x - 58, y + 24], [x - 50, y + 30]], 2.6, INK, .45) + ink([[x + 70, y + 8], [x + 58, y + 24], [x + 50, y + 30]], 2.6, INK, .45);
  s += ink([[x - 12, y + 96], [x, y + 92], [x + 12, y + 96]], 2.4, INK, .5);
  // nasolabial creases
  s += ink([[x - 24, y + 34], [x - 34, y + 54], [x - 36, y + 76]], 2.6 * E.creases, INK, .55) + ink([[x + 24, y + 34], [x + 34, y + 54], [x + 36, y + 76]], 2.6 * E.creases, INK, .55);
  // mouth
  if (E.mouth === 'open') {
    s += `<path d="M${x - 30},${y + 62} C${x - 16},${y + 54} ${x + 16},${y + 54} ${x + 30},${y + 62} C${x + 28},${y + 96} ${x - 28},${y + 96} ${x - 30},${y + 62}Z" fill="#5a0d14" stroke="${INK}" stroke-width="4"/>`;
    s += `<path d="M${x - 18},${y + 88} C${x - 8},${y + 76} ${x + 8},${y + 76} ${x + 18},${y + 88} C${x + 8},${y + 94} ${x - 8},${y + 94} ${x - 18},${y + 88}Z" fill="#c4384a"/>`;
    s += `<path d="M${x - 26},${y + 61} L${x + 26},${y + 61} L${x + 24},${y + 68} L${x - 24},${y + 68}Z" fill="#fff6e8"/>`;
    s += `<path d="M${x - 24},${y + 62} l5,20 l6,-20z M${x + 24},${y + 62} l-5,20 l-6,-20z" fill="#fff6e8" stroke="${INK}" stroke-width="1.8"/>`;
  } else if (E.mouth === 'smile') {
    s += ink([[x - 26, y + 66], [x, y + 74], [x + 26, y + 66]], 4) + `<path d="M${x - 18},${y + 69} l3,7 l4,-6z M${x + 18},${y + 69} l-3,7 l-4,-6z" fill="#fff6e8" stroke="${INK}" stroke-width="1.4"/>`;
  } else {
    s += ink([[x - 28, y + 70], [x - 8, y + 66], [x + 8, y + 66], [x + 28, y + 70]], 4.2) + `<path d="M${x - 26},${y + 68} C${x - 28},${y + 74} ${x - 28},${y + 79} ${x - 25},${y + 83} C${x - 21},${y + 78} ${x - 16},${y + 76} ${x - 14},${y + 67} Z M${x + 26},${y + 68} C${x + 28},${y + 74} ${x + 28},${y + 79} ${x + 25},${y + 83} C${x + 21},${y + 78} ${x + 16},${y + 76} ${x + 14},${y + 67} Z" fill="#fff6e8" stroke="${INK}" stroke-width="2"/>`;
    s += ink([[x - 12, y + 82], [x, y + 85], [x + 12, y + 82]], 2.4, INK, .6);
  }
  // thick upturned moustache (drawn over the mouth corners)
  const mo = sd => `<g transform="translate(0,-6)"><path d="M${x},${y + 52} C${x + sd * 20},${y + 44} ${x + sd * 44},${y + 48} ${x + sd * 58},${y + 58} C${x + sd * 68},${y + 64} ${x + sd * 74},${y + 54} ${x + sd * 70},${y + 46} C${x + sd * 80},${y + 50} ${x + sd * 78},${y + 70} ${x + sd * 62},${y + 72} C${x + sd * 40},${y + 70} ${x + sd * 16},${y + 62} ${x},${y + 60}Z" fill="${C.hair}" stroke="${INK}" stroke-width="3"/></g>`;
  s += mo(-1) + mo(1);
  s += ink([[x - 50, y + 58], [x - 20, y + 54]], 1.6, '#6a4a3a', .9) + ink([[x + 50, y + 58], [x + 20, y + 54]], 1.6, '#6a4a3a', .9);
  return s;
}
function earrings(p, C) {
  const [x, y] = p.head;
  // patra-kundala (rolled leaf) on one ear, makara-kundala on the other
  const patra = `<g transform="translate(${x - 92},${y + 40})"><path d="M-16,-20 C-30,0 -24,30 0,34 C24,30 28,4 14,-18 C8,-4 -6,-4 -16,-20Z" fill="${C.gold}" stroke="${INK}" stroke-width="4.5"/><path d="M-6,6 a8,8 0 1,0 12,0" fill="none" stroke="${INK}" stroke-width="2.6"/><circle cx="0" cy="40" r="6" fill="${C.gem}" stroke="${INK}" stroke-width="2"/></g>`;
  const makara = `<g transform="translate(${x + 94},${y + 44})"><path d="M-14,-24 C10,-28 22,-8 16,10 C12,24 -2,30 -10,22 C-2,18 4,10 0,2 C-6,-6 -18,-6 -20,-14 C-22,-20 -18,-24 -14,-24Z" fill="${C.gold}" stroke="${INK}" stroke-width="4.5"/><circle cx="-8" cy="-16" r="2.8" fill="${INK}"/><path d="M-20,-14 l-10,-2 l8,8z" fill="${C.gold}" stroke="${INK}" stroke-width="2.5"/><circle cx="4" cy="34" r="6" fill="${C.gem}" stroke="${INK}" stroke-width="2"/></g>`;
  return patra + makara;
}

// ---------- dress & ornaments ----------
function loincloth(C) {
  // one tiger hide wrapped round the hips: asymmetric jagged hem, head and paws hanging, tail
  const d = 'M436,996 C490,1014 610,1014 662,996 C672,1040 680,1090 676,1146 L660,1138 L648,1160 L630,1146 L614,1170 L596,1150 L578,1176 L560,1156 L536,1196 L516,1180 L492,1220 L470,1204 L448,1236 L428,1214 L416,1230 C410,1150 418,1060 436,996 Z';
  let s = cel(d, C.tiger, C.tigerShade, 18, 0);
  s += `<path d="${d}" fill="none" stroke="${INK}" stroke-width="5.5" stroke-linejoin="round"/>`;
  const id = 'lc' + (uid++);
  s += `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})">`;
  // stripes follow the drape (diagonal, curving round the hip)
  for (let i = 0; i < 9; i++) { const yy = 1016 + i * 26, xx = 420 + i * 6; s += ink([[xx, yy], [xx + 34, yy + 14], [xx + 58, yy + 34]], 10) + ink([[xx + 150, yy - 4], [xx + 186, yy + 6], [xx + 214, yy + 26]], 9); }
  for (let i = 0; i < 6; i++) s += ink([[600 + i * 8, 1020 + i * 24], [632 + i * 6, 1030 + i * 24], [660, 1048 + i * 24]], 8);
  s += `</g>`;
  const hx = 560, hy = 1150;
  // flat paw flaps with pads and dark hooked claws
  [[-118, 52], [100, 4]].forEach(([dx, dy]) => {
    const px = hx + dx, py = hy + dy;
    s += `<path d="M${px - 12},${py - 30} C${px - 16},${py} ${px - 14},${py + 20} ${px - 12},${py + 30} C${px - 4},${py + 36} ${px + 6},${py + 36} ${px + 12},${py + 30} C${px + 14},${py + 10} ${px + 12},${py - 10} ${px + 10},${py - 30} Z" fill="${C.tiger}" stroke="${INK}" stroke-width="3.8" stroke-linejoin="round"/>`;
    s += `<ellipse cx="${px}" cy="${py + 22}" rx="6" ry="4.5" fill="#4a2a16"/>`;
    s += `<path d="M${px - 9},${py + 34} C${px - 12},${py + 42} ${px - 8},${py + 46} ${px - 5},${py + 44} M${px},${py + 36} C${px - 2},${py + 44} ${px + 2},${py + 48} ${px + 4},${py + 45} M${px + 8},${py + 34} C${px + 8},${py + 42} ${px + 12},${py + 45} ${px + 13},${py + 42}" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
    s += ink([[px - 8, py - 14], [px + 8, py - 10]], 3.5);
  });
  // tail end hanging at the other side
  s += `<path d="${ribbon([[430, 1150], [424, 1210], [436, 1260], [456, 1280]], [16, 14, 12, 8])}" fill="${C.tiger}" stroke="${INK}" stroke-width="4"/>`;
  s += ink([[422, 1196], [436, 1200]], 4) + ink([[426, 1232], [442, 1234]], 4) + `<path d="M448,1272 C460,1276 466,1288 456,1294 Z" fill="${INK}"/>`;
  // serpent belt: two entwined snakes, heads meeting in a knot at the navel
  const belt = [[430, 1000], [490, 1018], [548, 1022], [606, 1018], [668, 1000]];
  const wave = ph => belt.map((q, i) => [q[0], q[1] + Math.sin(i * 2.2 + ph) * 7]);
  [0, Math.PI].forEach((ph, k) => { s += `<path d="${ribbon(wave(ph), [14, 17, 17, 17, 12])}" fill="${k ? C.snake : C.snake2}" stroke="${INK}" stroke-width="3.5"/>`; s += `<path d="${ribbon(wave(ph), [4, 5, 5, 5, 3])}" fill="${C.snakeBelly}" opacity=".7"/>`; });
  s += `<path d="M528,1010 C522,992 552,986 566,998 C576,1008 566,1030 548,1030 C534,1030 530,1022 528,1010 Z" fill="${C.snake2}" stroke="${INK}" stroke-width="3.5"/>`;
  s += `<path d="M520,1000 C506,988 512,972 526,976 C536,980 536,994 528,1002 Z" fill="${C.snake}" stroke="${INK}" stroke-width="3"/><path d="M576,1000 C590,988 584,972 570,976 C560,980 560,994 568,1002 Z" fill="${C.snake2}" stroke="${INK}" stroke-width="3"/>`;
  s += `<circle cx="522" cy="984" r="2" fill="${INK}"/><circle cx="574" cy="984" r="2" fill="${INK}"/>`;
  // golden kinkini cord with bells
  for (let i = 0; i < 9; i++) { const bx = 452 + i * 24, by = 1040 + Math.sin(i / 8 * Math.PI) * 14; s += `<line x1="${bx}" y1="${by - 10}" x2="${bx}" y2="${by}" stroke="${C.gold}" stroke-width="2.4"/><path d="M${bx - 6},${by + 8} C${bx - 6},${by - 2} ${bx + 6},${by - 2} ${bx + 6},${by + 8}Z" fill="${C.gold}" stroke="${INK}" stroke-width="2"/>`; }
  return s;
}

function ornaments(p, C) {
  let s = '';
  // gold collar
  s += `<path d="M482,690 C510,734 586,734 614,690 L626,706 C590,760 506,760 470,706Z" fill="${C.gold}" stroke="${INK}" stroke-width="5"/>`;
  for (let i = -3; i <= 3; i++) s += `<path d="M${548 + i * 19},${732 + (9 - i * i)} l-6,4 l6,10 l6,-10z" fill="${i % 2 ? C.gem : C.gem2}" stroke="${INK}" stroke-width="2"/>`;
  // garland: red flowers with small carved skull beads (mundamala), every fourth
  for (let i = 0; i <= 24; i++) {
    const t = i / 24, a = Math.PI * t, bx = 548 - Math.cos(a) * 128, by = 716 + Math.sin(a) * 300;
    if (i % 4 === 2 && i !== 6) {
      s += `<g transform="translate(${f1(bx)},${f1(by)})"><path d="M-12,-2 C-13,-16 13,-16 12,-2 C12,6 8,9 6,12 L-6,12 C-8,9 -12,6 -12,-2 Z" fill="${C.bone}" stroke="${INK}" stroke-width="2.6"/><ellipse cx="-5" cy="0" rx="3.4" ry="3" fill="#3b2a22"/><ellipse cx="5" cy="0" rx="3.4" ry="3" fill="#3b2a22"/><path d="M-4,9 v4 M0,9 v4 M4,9 v4" stroke="${INK}" stroke-width="1.4"/></g>`;
      continue;
    }
    s += `<g transform="translate(${f1(bx)},${f1(by)}) rotate(${i * 41})">`;
    for (let k = 0; k < 5; k++) s += `<path d="M0,0 C-8,-6 -8,-18 0,-20 C8,-18 8,-6 0,0Z" transform="rotate(${k * 72})" fill="${i % 3 === 1 ? C.flower2 : C.flower}" stroke="${INK}" stroke-width="1.8"/>`;
    s += `<circle r="4" fill="${C.gold}" stroke="${INK}" stroke-width="1.4"/></g>`;
  }
  // vyala-yajnasutra: one serpent from his left shoulder across the chest to the right hip
  const sn = [[708, 716], [652, 800], [574, 884], [508, 962], [470, 1004]];
  s += `<path d="${ribbon(sn, [16, 17, 17, 14, 2])}" fill="#3f8a3c" stroke="${INK}" stroke-width="3.5"/>`;
  s += `<path d="${ribbon(sn.map(q => [q[0] + 2, q[1] + 2]), [5, 6, 6, 5, 1])}" fill="#cfe3a0"/>`;
  const cc = catmull(sn); for (let i = 6; i < cc.length - 6; i += 5) { const a2 = cc[i], b2 = cc[i + 1], dx = b2[0] - a2[0], dy = b2[1] - a2[1], d = Math.hypot(dx, dy) || 1; s += `<path d="M${f1(a2[0] - dy / d * 7)},${f1(a2[1] + dx / d * 7)} Q${f1(a2[0] + dx / d * 4)},${f1(a2[1] + dy / d * 4)} ${f1(a2[0] + dy / d * 7)},${f1(a2[1] - dx / d * 7)}" fill="none" stroke="#24562a" stroke-width="1.5"/>`; }
  s += cobra(700, 670, 0.7, C, -12);
  // armlets and bracelets wrap the limb (built from the limb's own width), anklets
  const wrapBand = (q, ws, t0, t1, gem = true) => {
    const c = catmull(q), n = c.length - 1;
    const edge = (tt) => { const i = Math.round(tt * n), A = c[Math.max(0, i - 1)], B = c[Math.min(n, i + 1)]; let dx = B[0] - A[0], dy = B[1] - A[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d; const w = profile(ws, i / n) / 2 + 3; return { L: [c[i][0] - dy * w, c[i][1] + dx * w], R: [c[i][0] + dy * w, c[i][1] - dx * w], M: c[i], t: [dx, dy], w }; };
    const e0 = edge(t0), e1 = edge(t1), bow = 0.24 * e0.w;
    const q0 = [e0.M[0] + e0.t[0] * bow, e0.M[1] + e0.t[1] * bow], q1 = [e1.M[0] + e1.t[0] * bow, e1.M[1] + e1.t[1] * bow];
    const f = p => `${f1(p[0])},${f1(p[1])}`;
    const d = `M${f(e0.L)} Q${f(q0)} ${f(e0.R)} L${f(e1.R)} Q${f(q1)} ${f(e1.L)} Z`;
    let o = `<path d="${d}" fill="${C.band}" stroke="${INK}" stroke-width="3.4" stroke-linejoin="round"/>`;
    o += `<path d="M${f(e1.L)} Q${f(q1)} ${f(e1.R)}" fill="none" stroke="${C.goldShade}" stroke-width="3.5" transform="translate(${f1(-e1.t[0] * 3)},${f1(-e1.t[1] * 3)})"/>`;
    o += `<path d="M${f(e0.L)} Q${f(q0)} ${f(e0.R)}" fill="none" stroke="#ffe7a8" stroke-width="2" transform="translate(${f1(e0.t[0] * 3)},${f1(e0.t[1] * 3)})"/>`;
    if (gem) { const g = [(q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2]; o += `<circle cx="${f1(g[0])}" cy="${f1(g[1])}" r="6" fill="${C.gem}" stroke="${INK}" stroke-width="2"/>`; }
    return o;
  };
  ['uL', 'uR', 'lL', 'lR'].forEach(k => { s += wrapBand(p[k], ARM_W, 0.3, 0.36); const t0 = k === 'lR' ? 0.66 : 0.78; s += wrapBand(p[k], ARM_W, t0, t0 + 0.06, false); });
  s += wrapBand(p.legL, LEG_W, 0.955, 0.99, false) + wrapBand(p.legR, LEG_W, 0.955, 0.99, false);
  return s;
}

function padukas(p, C) {
  return [[p.legL[2], 1, 0.7], [p.legR[2], -1, 1]].map(([a, s, k]) => {
    const toe = a[0] - 66 * s * k, heel = a[0] + 30 * s, y = a[1] + 52;
    const L = Math.min(toe, heel) - 8, R = Math.max(toe, heel) + 8;
    const top = `M${L},${y} C${L},${y - 10} ${R},${y - 10} ${R},${y} C${R},${y + 6} ${L},${y + 6} ${L},${y} Z`;
    return `<path d="M${L},${y} L${L},${y + 10} C${L},${y + 16} ${R},${y + 16} ${R},${y + 10} L${R},${y} Z" fill="#6e4422" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>` +
      `<path d="${top}" fill="#a8743c" stroke="${INK}" stroke-width="4"/>`;
  }).join('');
}
function padukaKnobs(p, C) {
  return [[p.legL[2], 1, 0.7], [p.legR[2], -1, 1]].map(([a, s, k]) => {
    const kx = a[0] - 14 * s * k;
    return `<path d="M${kx - 2.5},${a[1] + 50} L${kx - 2.5},${a[1] + 40} L${kx + 2.5},${a[1] + 40} L${kx + 2.5},${a[1] + 50} Z" fill="${C.gold}" stroke="${INK}" stroke-width="1.6"/><circle cx="${kx}" cy="${a[1] + 38}" r="9" fill="${C.gold}" stroke="${INK}" stroke-width="2.2"/><circle cx="${kx}" cy="${a[1] + 38}" r="3.4" fill="${C.gem}"/>`;
  }).join('');
}

// ---------- hands ----------
function fist(at, ang, C, sc = 1.25) {
  const [x, y] = at;
  let s = `<g transform="translate(${x},${y}) rotate(${ang}) scale(${sc})">`;
  s += `<path d="M-24,-34 C-32,-10 -32,18 -22,36 C-6,44 20,42 30,32 C36,10 34,-16 26,-34 C12,-42 -12,-42 -24,-34Z" fill="${C.skin}" stroke="${INK}" stroke-width="5.5"/>`;
  s += `<path d="M-24,-34 C-32,-10 -32,18 -22,36 C-14,40 -6,42 0,42 C-10,20 -12,-12 -6,-38 C-14,-40 -20,-38 -24,-34Z" fill="${C.skinShade}"/>`;
  // four finger rolls with knuckles and nails
  for (let i = 0; i < 4; i++) { const fy = -26 + i * 16; s += `<path d="M10,${fy - 7} C30,${fy - 8} 36,${fy + 6} 26,${fy + 9} L8,${fy + 8}" fill="${C.skin}" stroke="${INK}" stroke-width="3.4" stroke-linejoin="round"/><path d="M22,${fy - 2} C27,${fy - 2} 28,${fy + 4} 24,${fy + 5}" fill="${C.nail}" stroke="${INK}" stroke-width="1.5"/>`; }
  // thumb over
  s += `<path d="M-24,-6 C-8,-16 12,-12 16,0 C18,6 12,10 4,8 C-6,6 -14,4 -22,6Z" fill="${C.skin}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M8,-2 C13,-2 14,4 10,5" fill="${C.nail}" stroke="${INK}" stroke-width="1.4"/>`;
  return s + '</g>';
}
function cupHand(at, C) {
  const [x, y] = at;
  return `<g transform="translate(${x},${y})">
  <path d="M-58,-8 C-54,30 -28,48 2,48 C32,48 56,30 58,-8 Z" fill="${C.bone}" stroke="${INK}" stroke-width="5.5" stroke-linejoin="round"/>
  <path d="M-58,-8 C-30,2 30,2 58,-8 C30,-18 -30,-18 -58,-8Z" fill="${C.bowlIn}" stroke="${INK}" stroke-width="4.5"/>
  <path d="M-40,16 C-20,24 -6,14 8,24 C22,32 34,22 46,26" fill="none" stroke="${INK}" stroke-width="2.2" opacity=".45"/>
  <path d="M-64,38 C-40,66 40,66 64,38 C56,60 26,74 -4,74 C-36,74 -58,60 -64,38Z" fill="${C.skin}" stroke="${INK}" stroke-width="5.5"/>
  ${[-44, -24, -4, 16].map(o => `<path d="M${o},62 C${o + 4},70 ${o + 14},70 ${o + 18},62" fill="none" stroke="${INK}" stroke-width="2.6"/>`).join('')}
  <path d="M60,40 C70,30 76,40 70,50" fill="${C.skin}" stroke="${INK}" stroke-width="4"/>
  </g>`;
}
function damaruAxis(c, ang, C) {
  const [x, y] = c;
  let lace = '';
  for (let i = 0; i < 6; i++) { const t = -32 + i * 12.8; lace += `M-100,${f1(t)} L-42,${f1(t * 0.22 + (i % 2 ? 4 : -4))} M100,${f1(t)} L42,${f1(t * 0.22 + (i % 2 ? 4 : -4))} `; }
  return `<g transform="translate(${f1(x)},${f1(y)}) rotate(${f1(ang)})">
  <path d="M-40,-8 L-40,8 L-100,38 L-100,-38 Z M40,-8 L40,8 L100,38 L100,-38 Z" fill="${C.drum}" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>
  <path d="M-40,-8 L-100,-38 L-100,-22 L-40,-2 Z M40,-8 L100,-38 L100,-22 L40,-2 Z" fill="#a8622f"/>
  <path d="${lace}" stroke="#f3e6c4" stroke-width="2.2" opacity=".85"/>
  <rect x="-41" y="-8" width="82" height="16" fill="#6d3618" stroke="${INK}" stroke-width="3.5"/>
  <ellipse cx="-100" cy="0" rx="14" ry="38" fill="${C.drumHead}" stroke="${INK}" stroke-width="4"/>
  <ellipse cx="100" cy="0" rx="14" ry="38" fill="${C.drumHead}" stroke="${INK}" stroke-width="4"/>
  <path d="M18,8 C24,22 20,36 28,46 M22,8 C30,20 30,32 38,40" fill="none" stroke="${C.sash}" stroke-width="5" stroke-linecap="round"/>
  </g>`;
}
let BEAD_SW = 0;
function damaruCords(c, ang, C) {
  // the two knotted cords swing as pendulums from the drum waist; when the wrist twists they whip up and strike the heads
  const [x, y] = c, sw = BEAD_SW;
  const cord = (sd) => { const a = (sd > 0 ? 50 : 130) * Math.PI / 180 - sd * sw * Math.PI / 180, L = 74, ax = sd * 30, ay = 8;
    const bx = ax + Math.cos(a) * L, by = ay + Math.sin(a) * L, mx = ax + Math.cos(a) * L * .5 + sd * 6, my = ay + Math.sin(a) * L * .5 + 8;
    return `<path d="M${ax},${ay} Q${f1(mx)},${f1(my)} ${f1(bx)},${f1(by)}" fill="none" stroke="${INK}" stroke-width="2.4"/><circle cx="${f1(bx)}" cy="${f1(by)}" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="3"/>`; };
  return `<g transform="translate(${f1(x)},${f1(y)}) rotate(${f1(ang)})">${cord(-1)}${cord(1)}</g>`;
}
function damaru(c, C, rot = 0) {
  const [x, y] = c;
  return `<g transform="translate(${f1(x)},${f1(y)}) rotate(${rot}) scale(1.35)">
  <path d="M-36,-60 L36,-60 L8,0 L36,60 L-36,60 L-8,0Z" fill="${C.drum}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
  <path d="M-36,-60 L-8,0 L-36,60 L-22,60 L2,0 L-22,-60Z" fill="#6d3618"/>
  ${[-1, 1].map(k => `<path d="M-30,${k * 48} L30,${k * 48} M-22,${k * 32} L22,${k * 32}" stroke="${INK}" stroke-width="2" opacity=".45"/>`).join('')}
  <ellipse cx="0" cy="-60" rx="36" ry="10" fill="${C.drumHead}" stroke="${INK}" stroke-width="4.5"/>
  <ellipse cx="0" cy="60" rx="36" ry="10" fill="${C.drumHead}" stroke="${INK}" stroke-width="4.5"/>
  <path d="M-5,-26 C-30,-24 -52,-30 -64,-34 M-5,26 C-24,40 -44,48 -58,56" fill="none" stroke="${INK}" stroke-width="2.6"/>
  <circle cx="-64" cy="-36" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="3"/><circle cx="-58" cy="58" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="3"/>
  <path d="M-6,-4 C-16,10 -18,30 -10,44" fill="none" stroke="${C.sash}" stroke-width="5" stroke-linecap="round"/>
  </g>`;
}

function trishulShaft(x, C) {
  let s = `<rect x="${x - 9}" y="300" width="18" height="1316" rx="8" fill="${C.shaft}" stroke="${INK}" stroke-width="5.5"/>`;
  s += ink([[x - 3, 340], [x - 3, 1600]], 2.4, '#8a6240', .8);
  for (let yy = 700; yy < 1600; yy += 180) s += `<path d="M${x - 9},${yy} h18" stroke="${INK}" stroke-width="2" opacity=".5"/>`;
  return s;
}
function trishulHead(x, C) {
  let s = `<path d="${ribbon([[x, 350], [x - 36, 400], [x - 30, 460], [x - 64, 520]], [10, 12, 10, 6])}" fill="${C.sash}" stroke="${INK}" stroke-width="3"/>`;
  s += `<path d="${ribbon([[x, 356], [x + 30, 400], [x + 26, 450], [x + 52, 494]], [10, 12, 10, 6])}" fill="${C.sash}" stroke="${INK}" stroke-width="3"/>`;
  // three prongs: straight centre spear, curved side blades with inner barbs
  s += `<path d="M${x - 16},300 C${x - 46},292 ${x - 70},262 ${x - 76},214 C${x - 80},196 ${x - 76},182 ${x - 70},176 C${x - 66},196 ${x - 60},228 ${x - 42},250 C${x - 32},262 ${x - 22},268 ${x - 14},270 L${x - 12},170 L${x},108 L${x + 12},170 L${x + 14},270 C${x + 22},268 ${x + 32},262 ${x + 42},250 C${x + 60},228 ${x + 66},196 ${x + 70},176 C${x + 76},182 ${x + 80},196 ${x + 76},214 C${x + 70},262 ${x + 46},292 ${x + 16},300 Z" fill="${C.steel}" stroke="${INK}" stroke-width="5.5" stroke-linejoin="round"/>`;
  s += `<path d="M${x - 60},228 l14,-6 M${x + 60},228 l-14,-6" stroke="${INK}" stroke-width="3.5"/>`;
  s += ink([[x - 3, 134], [x - 4, 280]], 3.5, '#ffffff', .9) + ink([[x - 70, 200], [x - 56, 250], [x - 26, 280]], 3, '#ffffff', .75);
  s += `<path d="M${x - 24},296 h48 l-4,30 h-40z" fill="${C.gold}" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/><circle cx="${x}" cy="311" r="6" fill="${C.gem}" stroke="${INK}" stroke-width="2"/>`;
  return s;
}

function khadga(center, ang, C, sc = 1) {
  // khadga: broad blade widening to a curved tip, long grip so pommel and guard show around the fist
  const t = T(center[0], center[1], ang, sc, sc); const P = d => t.path(d);
  let s = `<path d="${P('M-11,48 L11,48 C16,180 22,300 30,390 C34,430 22,462 0,480 C-6,450 -14,420 -18,380 C-16,280 -13,170 -11,56 Z')}" fill="${C.steel}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>`;
  s += `<path d="${P('M-2,66 C0,200 4,320 10,420')}" fill="none" stroke="#ffffff" stroke-width="3" opacity=".85"/>`;
  s += `<path d="${P('M4,66 C8,200 14,320 22,410')}" fill="none" stroke="${INK}" stroke-width="1.6" opacity=".35"/>`;
  s += `<path d="${P('M-40,36 C-26,50 26,50 40,36 C42,44 38,52 32,54 C14,62 -14,62 -32,54 C-38,52 -42,44 -40,36 Z')}" fill="${C.gold}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<path d="${P('M-10,-78 L10,-78 L12,48 L-12,48 Z')}" fill="${C.shaft}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<path d="${P('M-14,-82 C-20,-96 -10,-108 0,-108 C10,-108 20,-96 14,-82 Z')}" fill="${C.gold}" stroke="${INK}" stroke-width="4"/>`;
  return s;
}

// ---------- the dog (vahana): Indian street dog, seated, alert ----------
function dog(C) {
  let s = '<g transform="translate(212,1336)">';
  const leg = (pts, w) => `<path d="${ribbon(pts, w)}" fill="${C.dog}" stroke="${INK}" stroke-width="5"/>`;
  s += `<path d="M-60,250 C-110,250 -130,200 -118,150 C-106,104 -64,84 -30,80 C0,78 20,90 30,110 C46,150 46,210 30,250Z" fill="${C.dog}" stroke="${INK}" stroke-width="6"/>`; // haunch + body
  s += `<path d="M-118,232 C-170,244 -190,214 -176,186 C-170,206 -150,220 -118,212" fill="${C.dog}" stroke="${INK}" stroke-width="5"/>`; // tail curled round
  s += leg([[18, 96], [30, 170], [34, 250]], [30, 22, 18]) + leg([[-6, 100], [2, 176], [6, 250]], [28, 20, 17]);
  s += `<path d="M10,252 l34,0 M-10,252 l24,0" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
  s += `<path d="${ribbon([[-14, 96], [4, 40], [16, 4]], [64, 44, 40])}" fill="${C.dog}" stroke="${INK}" stroke-width="6"/>`; // neck
  s += `<path d="M-14,4 C-14,-30 20,-44 46,-34 C70,-26 96,-12 104,4 C108,14 98,22 86,20 C70,18 52,22 40,30 C14,40 -14,30 -14,4Z" fill="${C.dog}" stroke="${INK}" stroke-width="6"/>`; // head + long muzzle
  s += `<path d="M-6,-24 C-14,-60 -2,-84 8,-90 C18,-70 20,-46 16,-30Z" fill="${C.dog}" stroke="${INK}" stroke-width="5"/><path d="M0,-34 C-4,-56 2,-70 8,-76 C12,-62 12,-48 10,-38Z" fill="${C.dogInner}"/>`;
  s += `<path d="M18,-34 C20,-70 36,-90 48,-94 C52,-72 46,-50 38,-36Z" fill="${C.dog}" stroke="${INK}" stroke-width="5"/>`;
  s += `<ellipse cx="102" cy="6" rx="8" ry="6" fill="${INK}"/><path d="M60,22 C74,24 88,22 96,16" fill="none" stroke="${INK}" stroke-width="3"/>`;
  s += `<path d="M34,-12 C38,-18 48,-18 50,-12 C46,-6 38,-6 34,-12Z" fill="${C.iris}" stroke="${INK}" stroke-width="2.2"/><circle cx="44" cy="-12" r="2.6" fill="${INK}"/>`;
  s += ink([[-60, 160], [-40, 200], [-20, 236]], 2.6, '#3e3433', .9) + ink([[10, 60], [20, 90]], 2.4, '#3e3433', .9);
  s += `<path d="M0,38 C16,50 40,48 52,36 L56,46 C40,62 12,62 -4,48Z" fill="${C.sash}" stroke="${INK}" stroke-width="3.5"/><circle cx="28" cy="58" r="6" fill="${C.gold}" stroke="${INK}" stroke-width="2"/>`;
  return s + '</g>';
}

// ---------- palette & background (cinematic night ink) ----------
const C = {
  skin: '#2a4677', skinShade: '#16264a', nail: '#c9b7c8', hair: '#1c1214', hair2: '#2c1b17', goldShade: '#8f611c', band: '#d4a03e', boneShade: '#bfae8a', hairTip: '#e8642a', gold: '#f0bd4c', gem: '#d32f37', gem2: '#2f8fd0',
  moon: '#fff4d1', snake: '#3a8a55', snake2: '#5f9a3a', snakeBelly: '#d6e9a8', ash: '#f8f2e4', eyeWhite: '#fff1dc', iris: '#ff9a2e',
  tiger: '#e08a30', tigerShade: '#a4561e', sash: '#b0202d', flower: '#e02c2c', flower2: '#ff9f1c', bone: '#e6d9b8', bowlIn: '#5e1414',
  drum: '#8f4a24', drumHead: '#efe0bb', shaft: '#4f321c', steel: '#d6dee6', paduka: '#6b3f22', dog: '#1c1717', dogInner: '#4a3232',
};
function defs() {
  return `<defs>
  <pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="9" stroke="${INK}" stroke-width="2.2" opacity=".32"/></pattern>
  <radialGradient id="nila"><stop offset="0" stop-color="#3f5fd8" stop-opacity=".45"/><stop offset="1" stop-color="#3f5fd8" stop-opacity="0"/></radialGradient><radialGradient id="redRim"><stop offset=".6" stop-color="#ff3b30" stop-opacity="0"/><stop offset="1" stop-color="#c0221b" stop-opacity=".55"/></radialGradient><radialGradient id="irisG"><stop offset=".3" stop-color="#ffe08a" stop-opacity=".9"/><stop offset="1" stop-color="#c2410c" stop-opacity=".2"/></radialGradient>
  <radialGradient id="glowB" cx="50%" cy="28%" r="62%"><stop offset="0" stop-color="#ffe6a8"/><stop offset=".22" stop-color="#e48a2e" stop-opacity=".75"/><stop offset=".72" stop-color="#160e2e" stop-opacity="0"/></radialGradient>
  <linearGradient id="pillar" x1="0" x2="1"><stop offset="0" stop-color="#fff3c8" stop-opacity="0"/><stop offset=".5" stop-color="#fffbea"/><stop offset="1" stop-color="#fff3c8" stop-opacity="0"/></linearGradient>
  <radialGradient id="vig" cx="50%" cy="46%" r="76%"><stop offset=".58" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".66"/></radialGradient>
  <filter id="rimF" x="-5%" y="-5%" width="110%" height="110%"><feOffset in="SourceAlpha" dy="7" result="er"/><feComposite in="SourceAlpha" in2="er" operator="out" result="edge"/><feGaussianBlur in="edge" stdDeviation="3.5" result="eb"/><feComposite in="eb" in2="SourceAlpha" operator="in" result="eb2"/><feFlood flood-color="#ffb066"/><feComposite in2="eb2" operator="in"/></filter><filter id="soft15"><feGaussianBlur stdDeviation="1.5"/></filter><filter id="b6"><feGaussianBlur stdDeviation="5"/></filter><filter id="b30"><feGaussianBlur stdDeviation="30"/></filter><filter id="b10"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="ashF"><feTurbulence type="fractalNoise" baseFrequency=".09 .16" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .86  0 0 0 0 .86  0 0 0 0 .9  0 0 0 1.6 -.75"/></filter>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .45  0 0 0 0 .4  0 0 0 .10 0"/></filter>
  </defs>`;
}
function background() {
  let s = `<rect width="1080" height="1920" fill="#0a0918"/><rect width="1080" height="1920" fill="url(#glowB)"/>`;
  // painterly cloud bands
  for (let i = 0; i < 7; i++) { const yy = 200 + i * 230; s += `<path d="M-40,${yy} C200,${yy - 60} 400,${yy + 40} 620,${yy - 20} C820,${yy - 70} 960,${yy + 30} 1120,${yy - 10} L1120,${yy + 60} C900,${yy + 90} 700,${yy + 20} 480,${yy + 70} C280,${yy + 110} 120,${yy + 40} -40,${yy + 80}Z" fill="#2b1d4a" opacity=".35" filter="url(#b10)"/>`; }
  s += `<rect x="410" y="0" width="260" height="1150" fill="url(#pillar)" filter="url(#b30)" opacity=".85"/><rect x="505" y="0" width="70" height="1100" fill="url(#pillar)" filter="url(#b10)" opacity=".9"/>`;
  SEED = 7; for (let i = 0; i < 110; i++) s += `<circle cx="${(rnd() * 1080).toFixed(0)}" cy="${(rnd() * 1920).toFixed(0)}" r="${(1 + rnd() * 3.2).toFixed(1)}" fill="${rnd() > .5 ? '#ffb347' : '#ffd890'}" opacity="${(0.25 + rnd() * 0.6).toFixed(2)}"/>`;
  // ground: cracked stone with mist
  s += `<path d="M0,1600 C300,1580 780,1580 1080,1600 L1080,1920 L0,1920Z" fill="#1a1328"/>`;
  s += `<ellipse cx="540" cy="1640" rx="620" ry="120" fill="#3a2a52" opacity=".7" filter="url(#b30)"/>`;
  return s;
}

// stylised hand built from 3 simple shapes in the hand's own frame (mm; y wrist->knuckles, x across):
// back-of-hand block (joins the body outline), a finger roll with 3 knuckle notches, a separate thumb.
function smoothPath(pts, k = 8) {
  const n = pts.length, p = i => pts[(i + n) % n];
  let d = `M${f1(p(0)[0])},${f1(p(0)[1])}`;
  for (let i = 0; i < n; i++) { const p0 = p(i - 1), p1 = p(i), p2 = p(i + 1), p3 = p(i + 2); d += ` C${f1(p1[0] + (p2[0] - p0[0]) / k)},${f1(p1[1] + (p2[1] - p0[1]) / k)} ${f1(p2[0] - (p3[0] - p1[0]) / k)},${f1(p2[1] - (p3[1] - p1[1]) / k)} ${f1(p2[0])},${f1(p2[1])}`; }
  return d + ' Z';
}
function capsuleLocal(a, c, r, notches = []) {
  // outline of a capsule from a to c (local mm), notches = x positions on the far (+y) side
  const pts = [];
  const dx = c[0] - a[0], dy = c[1] - a[1], L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, nx = -uy, ny = ux;
  for (let k = 0; k <= 6; k++) { const t = Math.PI / 2 + Math.PI * k / 6; pts.push([a[0] + (ux * Math.cos(t) + nx * Math.sin(t)) * r * -1, a[1] + (uy * Math.cos(t) + ny * Math.sin(t)) * r * -1]); }
  for (let k = 0; k <= 6; k++) { const t = -Math.PI / 2 + Math.PI * k / 6; pts.push([c[0] + (ux * Math.cos(t) + nx * Math.sin(t)) * r, c[1] + (uy * Math.cos(t) + ny * Math.sin(t)) * r]); }
  if (notches.length) {
    // rebuild the far edge (y = a[1] + r) from right to left with V-notches
    const far = [], y = a[1] + r;
    const xs = [c[0], ...notches.slice().sort((p, q) => q - p).flatMap(x => [x + 2.5, x, x - 2.5]), a[0]];
    xs.forEach((x, i) => far.push([x, notches.includes(x) ? y - 4 : y]));
    return { pts, far };
  }
  return { pts };
}
function rigHand(grip, o, C) {
  const M = HR.matMul(HR.Rz(o.angle - 90), HR.matMul(HR.Rx(o.pitch || 0), HR.Ry(o.roll || 0)));
  const sx = o.mirror ? -1 : 1, sc = o.scale * (o.fist || 1);
  const P = v => { const w = HR.apply(M, [v[0] * sx, v[1], v[2] || 0]); return [o.wrist[0] + w[0] * sc, o.wrist[1] + w[1] * sc, w[2] * sc]; };
  const P2 = pts => pts.map(q => P(q));
  const silParts = [], front = [];
  let gripX, axisA, axisB;
  if (grip === 'cup') {
    // open palm under the bowl: palm ellipse (in the body outline), fingertip bumps, thumb over the near rim
    const ell = []; for (let k = 0; k < 16; k++) { const t = k / 16 * 2 * Math.PI; ell.push([Math.cos(t) * 22, 46 + Math.sin(t) * 30]); }
    silParts.push(smoothPath(P2(ell)));
    const tips = [[-16, 80], [-5, 85], [6, 85], [16, 80]].map(q => P(q));
    const r = 6.5 * sc;
    front.push({ layer: 'tips', svg: tips.map(t => `<circle cx="${f1(t[0])}" cy="${f1(t[1])}" r="${f1(r)}" fill="${C.skin}" stroke="${INK}" stroke-width="3.5"/>`).join('') });
    const th = capsuleLocal([-22, 26], [-14, 58], 7.5);
    front.push({ layer: 'thumb', svg: `<path d="${smoothPath(P2(th.pts))}" fill="${C.skin}" stroke="${INK}" stroke-width="4"/>` });
    axisA = P([0, 50]);
  } else {
    const block = [[-26, 0], [0, -2], [26, 0], [29, 29], [31, 58], [0, 60], [-31, 58], [-29, 29]];
    silParts.push(smoothPath(P2(block)));
    // finger roll across the prop axis with 3 knuckle notches on its far edge
    const roll = capsuleLocal([-30, 70], [30, 70], 15, [-15, 0, 15]);
    // assemble outline: near edge (y=55) left->right, right cap, far edge with notches right->left, left cap
    const near = [[-30, 55], [-10, 55], [10, 55], [30, 55]];
    const rc = []; for (let k = 1; k < 6; k++) { const t = -Math.PI / 2 + Math.PI * k / 6; rc.push([30 + Math.cos(t) * 15, 70 + Math.sin(t) * 15]); }
    const lc = []; for (let k = 1; k < 6; k++) { const t = Math.PI / 2 + Math.PI * k / 6; lc.push([-30 + Math.cos(t) * 15, 70 + Math.sin(t) * 15]); }
    const rollPts = [...near, ...rc, ...roll.far, ...lc];
    const rollD = smoothPath(P2(rollPts), 12);
    let svg = `<path d="${rollD}" fill="${C.skin}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
    // fold shadow where the roll meets the back of the hand, grooves from each notch
    const fA = P([-24, 57]), fB = P([24, 57]);
    svg += `<path d="M${f1(fA[0])},${f1(fA[1])} L${f1(fB[0])},${f1(fB[1])}" stroke="${C.skinShade}" stroke-width="5" stroke-linecap="round" opacity=".7"/>`;
    [-15, 0, 15].forEach(x => { const g1 = P([x, 81]), g2 = P([x, 69]); svg += `<path d="M${f1(g1[0])},${f1(g1[1])} L${f1(g2[0])},${f1(g2[1])}" stroke="${INK}" stroke-width="3" stroke-linecap="round" opacity=".55"/>`; });
    front.push({ layer: 'roll', svg });
    const th = capsuleLocal([-28, 30], [-6, 74], 8);
    const thD = smoothPath(P2(th.pts));
    const i1 = P([-24, 32]), i2 = P([-4, 70]);
    front.push({ layer: 'thumb', svg: `<path d="${thD}" fill="${C.skin}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/><path d="M${f1(i1[0] + 3)},${f1(i1[1])} L${f1(i2[0] + 3)},${f1(i2[1])}" stroke="${C.skinShade}" stroke-width="3" stroke-linecap="round" opacity=".8"/>` });
    axisA = P([0, 70]); axisB = P([60, 70]); gripX = axisA[0];
  }
  return { silParts, front: front.map(f => f.svg).join(''), tips: front.filter(f => f.layer === 'tips').map(f => f.svg).join(''), thumbOnly: front.filter(f => f.layer === 'thumb').map(f => f.svg).join(''), P, gripX, axisA, axisB, shade: '' };
}
// a straight prop piece set (for depth sorting against the fingers) along local x at the grip
function axisPieces(P, half, rf, fill, n = 30) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const fa = -half + 2 * half * i / n, fb = -half + 2 * half * (i + 1) / n;
    const A = P([fa, 76, -26]), B = P([fb, 76, -26]); const r = rf((fa + fb) / 2) * HAND_SCALE;
    const dx = B[0] - A[0], dy = B[1] - A[1], d = Math.hypot(dx, dy) || 1, nx = -dy / d * r, ny = dx / d * r, ex = dx / d * .6, ey = dy / d * .6;
    out.push({ z: (A[2] + B[2]) / 2, svg: `<path d="M${f1(A[0] + nx - ex)},${f1(A[1] + ny - ey)} L${f1(B[0] + nx + ex)},${f1(B[1] + ny + ey)} L${f1(B[0] - nx + ex)},${f1(B[1] - ny + ey)} L${f1(A[0] - nx - ex)},${f1(A[1] - ny - ey)} Z" fill="${fill}"/><path d="M${f1(A[0] + nx - ex)},${f1(A[1] + ny - ey)} L${f1(B[0] + nx + ex)},${f1(B[1] + ny + ey)} M${f1(B[0] - nx + ex)},${f1(B[1] - ny + ey)} L${f1(A[0] - nx - ex)},${f1(A[1] - ny - ey)}" stroke="${INK}" stroke-width="3.5"/>` });
  }
  return out;
}

function armEnd(q) {
  const c = catmull(q), n = c.length - 1, a = c[n - 1], e = c[n];
  let dx = e[0] - a[0], dy = e[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
  const w = ARM_W[ARM_W.length - 1] / 2;
  return [[e[0] - dy * w, e[1] + dx * w], [e[0] + dy * w, e[1] - dx * w]];
}
function build(p = pose(), opts = {}) {
  uid = 0; ANIM_T = p.t || 0; BEAD_SW = p.beadSw || 0;
  const ext = (q, L = 34) => { const [e, w] = [q[1], q[2]]; const dx = w[0] - e[0], dy = w[1] - e[1], d = Math.hypot(dx, dy); return [q[0], q[1], q[2], [w[0] + dx / d * L, w[1] + dy / d * L]]; };
  const arm = q => ribbon(ext(q), ARM_W, false), leg = q => ribbon(q, LEG_W);
  const A = { uL: arm(p.uL), uR: ribbon(ext(p.uR, 18), ARM_W, false), lL: arm(p.lL), lR: ribbon(ext(p.lR, 10), ARM_W_CUP, false) };
  const armFill = q => null;
  const S = HAND_SCALE, HC = { skin: C.skin, skinShade: C.skinShade, nail: C.nail, thumb: C.skin };
  // trishul (his upper left): hand horizontal, shaft vertical through the grip
  // cartoon key-drawing hands (pure code), each placed at its wrist
  const HS = 0.74;
  const wrap = h => ({ ...h, silParts: [h.palm, ...h.fingerPaths, ...(h.axis ? [h.thumbPath] : [])] });
  const TRI = -8 + (p.triAng || 0); const hT = wrap(hand2d('fist', { wrist: p.uR[2], angle: TRI, scale: HS }, HC));
  const triAxis = [hT.axis.A[0], 0];
  const hS = wrap(hand2d('fist', { wrist: p.lL[2], angle: (p.swAng || 0), mirror: true, scale: HS }, HC));
  const swA = (q => [q[0], q[1] + 12])(hS.t(124, 108)), swTilt = 0;
  const hD = wrap(hand2d('fist', { wrist: p.uL[2], angle: 90 + (p.damTw || 0), scale: HS, thumbIn: true, mirror: true }, HC));
  const dA = hD.t(124, 108), dB = hD.axis.B; let damAng = Math.atan2(dB[1] - dA[1], dB[0] - dA[0]) * 180 / Math.PI; if (Math.abs(damAng) > 90) damAng += 180;
  const CUPV = process.env.CUPV || 'side2'; let FC = 0; const shadeFront = (paths, palmD) => { const id = 'fgc' + (++FC); return `<clipPath id="${id}">${paths.map(d => `<path d="${d}"/>`).join('')}</clipPath><g clip-path="url(#${id})">` + celMulti([ribbon(p.lR, ARM_W_CUP, false), palmD, ...paths], C.skin, C.skinShade, 10, 4) + '</g>'; };
  const hK = wrap(hand2d('open', { wrist: p.lR[2], angle: p.lRAng ?? 4, scale: HS, variant: CUPV, shadeFront }, HC));
  const kapC = CUPV === 'top' ? hK.t(70, 76) : CUPV === 'side2' ? hK.t(62, 58) : hK.t(84, 60);
  const hands = [hT.palm, hS.palm, hD.palm, hK.palm];
  const skin = [A.uL, A.uR, A.lL, A.lR, torso(), neck(p), leg(p.legL), leg(p.legR), ...feet(p), ...ears(p), headShape(p), ...hands];
  const vb = opts.viewBox || '0 0 1080 1920';
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${opts.w || 1080}" height="${opts.h || 1920}" viewBox="${vb}">` + defs();
  if (!opts.noBg) s += background();
  const H = hairNimbus(p, C);
  s += `<g filter="url(#b10)" opacity=".45"><circle cx="${p.head[0]}" cy="${p.head[1] - 40}" r="230" fill="#ff7a2a"/></g>`;
  s += `<g transform="rotate(${p.tilt} ${p.head[0]} 640)">${H.back}</g>`;
  if (opts.dog) s += dog(C);
  // props behind the body; the grip region is re-drawn depth-sorted with the fingers
  { const g = hT.t(124, 108); s += `<g transform="rotate(${TRI} ${g[0].toFixed(1)} ${g[1].toFixed(1)})">` + trishulShaft(g[0], C) + trishulHead(g[0], C) + '</g>'; }
  s += khadga([swA[0], swA[1]], swTilt, C, 0.86);
  s += damaruAxis([dA[0], dA[1]], damAng, C) + damaruCords([dA[0], dA[1]], damAng, C);
  s += `<ellipse cx="530" cy="1618" rx="190" ry="26" fill="#000" opacity=".55" filter="url(#b10)"/>`;
  s += padukas(p, C);
  s += `<g stroke="${INK}" stroke-width="13" stroke-linejoin="round" fill="${INK}">${skin.map(d => `<path d="${d}"/>`).join('')}</g>`;
  s += `<g fill="${C.skin}">${skin.map(d => `<path d="${d}"/>`).join('')}</g>`;
  [[p.uR, hT], [p.lL, hS], [p.uL, hD], [p.lR, hK]].forEach(([q, hh]) => { s += celMulti([ribbon(q, hh === hK ? ARM_W_CUP : ARM_W, false), ...hh.silParts], C.skin, C.skinShade, 10, 4); });
  [leg(p.legL), leg(p.legR)].forEach(d => s += cel(d, C.skin, C.skinShade, 14, 5));
  // carry the same arm shading straight on into each hand (same light direction), so nothing ends at the wrist

  s += cel(torso(), C.skin, C.skinShade, 30, 8) + cel(neck(p), C.skin, C.skinShade, 16, 0);
  const hx = p.head[0];
  s += `<ellipse cx="${hx}" cy="660" rx="40" ry="26" fill="url(#nila)"/>`;
  s += `<clipPath id="skinClip2">${skin.map(d => `<path d="${d}"/>`).join('')}</clipPath><rect width="1080" height="1920" filter="url(#ashF)" clip-path="url(#skinClip2)" opacity=".13"/>`;
  s += `<g filter="url(#rimF)" opacity=".3">${skin.map(d => `<path d="${d}" fill="#fff"/>`).join('')}</g>`;
  s += anatomy(p, C) + padukaKnobs(p, C) + toeLines(p);
  s += loincloth(C);
  s += ornaments(p, C);
  [hT, hS, hD].forEach(h => s += h.palmDetail + h.fingers + h.thumb);
  s += hK.palmDetail + (opts.noKapala ? '' : kapalaBowl([kapC[0], kapC[1] - 14], C, CUPV === 'side2' ? 0.7 : 0.8, 4)) + hK.lip + hK.fingers + (CUPV === 'ulnar' ? '' : hK.thumb);
  s += `<g transform="rotate(${p.tilt} ${p.head[0]} 640)">` + cel(headShape(p), C.skin, C.skinShade, 18, 4) + H.front + earrings(p, C) + face(p, C) + `</g>`;
  if (!opts.noBg) s += `<rect width="1080" height="1920" fill="url(#vig)"/><rect width="1080" height="1920" filter="url(#grain)"/>`;
  return s + '</svg>';
}
module.exports = { build, pose, EXPR, kapalaBowl, C, cupAt: (p) => { const { hand2d: h } = require('./hands2d'); const hh = h('open', { wrist: p.lR[2], angle: p.lRAng ?? 4, scale: 0.74, variant: 'side2' }, { skin: '#000', skinShade: '#000', nail: '#000', thumb: '#000' }); const c = hh.t(62, 58); return [c[0], c[1] - 14]; }, fingertip: (p) => { const { hand2d: h } = require('./hands2d'); const hh = h('open', { wrist: p.lR[2], angle: p.lRAng ?? 4, scale: 0.74, variant: 'side2' }, { skin: '#000', skinShade: '#000', nail: '#000', thumb: '#000' }); return hh.t(146, 63); } };
