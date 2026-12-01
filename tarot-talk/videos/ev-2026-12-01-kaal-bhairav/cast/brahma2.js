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
let uid = 0, SEED = 11;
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
    uL: [[420, 722], [300, 776], [252, 664]],      // his right upper: damaru, pinch at the drum waist (precision grip)
    uR: [[668, 722], [796, 776], [844, 664]],      // his left upper: trishul, forearm out and up, shaft vertical (~30 deg ulnar)
    lL: [[436, 768], [330, 880], [236, 908]],      // his right lower: khadga in reverse grip, point down beside him
    lR: [[652, 768], [740, 894], [860, 940]],      // his left lower: kapala on the upturned palm
    legL: [[494, 1060], [486, 1300], [466, 1556]],
    legR: [[592, 1030], [604, 1286], [612, 1560]],
    expr: 'proud',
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
  const L = (pts, w = 3.4, op = 0.75) => s += ink(pts, w * 0.8, INK, op * 0.6);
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
  [].forEach((g, i) => {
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
function crown(cx, cy, k, tiers = 1) {
    // low kirita: a jewelled band, a rounded gold dome, a lotus-bud finial; no tall cone
    const X = v => cx + v * k, Y = v => cy + v * k; let o = '';
    o += `<path d="M${X(-66)},${Y(-40)} C${X(-70)},${Y(-90)} ${X(-50)},${Y(-128)} ${X(0)},${Y(-136)} C${X(50)},${Y(-128)} ${X(70)},${Y(-90)} ${X(66)},${Y(-40)} C${X(30)},${Y(-54)} ${X(-30)},${Y(-54)} ${X(-66)},${Y(-40)} Z" fill="${C.gold}" stroke="${INK}" stroke-width="${4.2 * k}" stroke-linejoin="round"/>`;
    o += `<path d="M${X(-40)},${Y(-96)} C${X(-20)},${Y(-118)} ${X(20)},${Y(-118)} ${X(40)},${Y(-96)}" fill="none" stroke="${C.goldShade}" stroke-width="${4 * k}"/>`;
    o += `<path d="M${X(-64)},${Y(-50)} C${X(-30)},${Y(-66)} ${X(30)},${Y(-66)} ${X(64)},${Y(-50)}" fill="none" stroke="${C.goldShade}" stroke-width="${8 * k}"/>`;
    for (let i = -3; i <= 3; i++) o += `<circle cx="${X(i * 17)}" cy="${Y(-58 + Math.abs(i) * 1.4)}" r="${4.6 * k}" fill="${i % 2 ? C.gem : C.gem2}" stroke="${INK}" stroke-width="${1.6 * k}"/>`;
    o += `<path d="M${X(-20)},${Y(-70)} C${X(-22)},${Y(-100)} ${X(22)},${Y(-100)} ${X(20)},${Y(-70)} L${X(10)},${Y(-74)} C${X(6)},${Y(-86)} ${X(-6)},${Y(-86)} ${X(-10)},${Y(-74)} Z" fill="#ffd87a" stroke="${INK}" stroke-width="${2.6 * k}"/><circle cx="${X(0)}" cy="${Y(-82)}" r="${5 * k}" fill="${C.gem}" stroke="${INK}" stroke-width="${1.6 * k}"/>`;
    o += `<path d="M${X(-12)},${Y(-134)} C${X(-14)},${Y(-152)} ${X(-5)},${Y(-164)} ${X(0)},${Y(-170)} C${X(5)},${Y(-164)} ${X(14)},${Y(-152)} ${X(12)},${Y(-134)} Z" fill="${C.gold}" stroke="${INK}" stroke-width="${2.8 * k}"/>`;
    return o;
  }
function profileHead(cx, cy, k, dir, C) {
  // a side face in true profile, looking outward (dir = -1 left, +1 right): skull, brow, nose, open proud eye, lips, full beard
  const X = v => cx + dir * v * k, Y = v => cy + v * k, sw = w => w * k; let s = '';
  const sk = `M${X(-60)},${Y(-40)} C${X(-62)},${Y(-100)} ${X(10)},${Y(-112)} ${X(46)},${Y(-74)} C${X(58)},${Y(-60)} ${X(62)},${Y(-36)} ${X(60)},${Y(-16)} C${X(70)},${Y(-2)} ${X(80)},${Y(14)} ${X(76)},${Y(24)} C${X(70)},${Y(30)} ${X(62)},${Y(28)} ${X(60)},${Y(36)} C${X(58)},${Y(60)} ${X(30)},${Y(86)} ${X(-10)},${Y(84)} C${X(-50)},${Y(80)} ${X(-66)},${Y(30)} ${X(-60)},${Y(-40)} Z`;
  s += `<path d="${sk}" fill="${C.skin}" stroke="${INK}" stroke-width="${sw(5)}" stroke-linejoin="round"/>`;
  s += `<path d="M${X(-60)},${Y(-40)} C${X(-66)},${Y(30)} ${X(-50)},${Y(80)} ${X(-10)},${Y(84)} C${X(-30)},${Y(60)} ${X(-40)},${Y(10)} ${X(-30)},${Y(-40)} Z" fill="${C.skinShade}" opacity=".4"/>`;
  // ear
  s += `<path d="M${X(-6)},${Y(-8)} C${X(-22)},${Y(-20)} ${X(-30)},${Y(14)} ${X(-10)},${Y(26)}" fill="${C.skin}" stroke="${INK}" stroke-width="${sw(3)}"/>`;
  // brow (level, haughty) and open eye with heavy lid looking ahead and slightly down
  s += `<path d="M${X(22)},${Y(-22)} C${X(34)},${Y(-30)} ${X(48)},${Y(-30)} ${X(58)},${Y(-24)} C${X(48)},${Y(-24)} ${X(34)},${Y(-22)} ${X(24)},${Y(-16)} Z" fill="${C.hair}" stroke="${INK}" stroke-width="${sw(2.2)}"/>`;
  s += `<path d="M${X(34)},${Y(-6)} C${X(42)},${Y(-12)} ${X(52)},${Y(-10)} ${X(56)},${Y(-4)} C${X(50)},${Y(2)} ${X(40)},${Y(2)} ${X(34)},${Y(-6)} Z" fill="${C.eyeWhite}" stroke="${INK}" stroke-width="${sw(2.4)}"/><circle cx="${X(50)}" cy="${Y(-3)}" r="${sw(3.4)}" fill="${INK}"/>`;
  s += ink([[X(32), Y(-8)], [X(44), Y(-13)], [X(58), Y(-6)]], sw(4.5));
  // tilak on the brow line
  s += `<path d="M${X(54)},${Y(-60)} L${X(58)},${Y(-60)} L${X(58)},${Y(-34)} L${X(54)},${Y(-34)} Z" fill="#fff3da" stroke="${INK}" stroke-width="${sw(1.4)}"/>`;
  // beard from the ear to the chin, white, full; moustache
  s += `<path d="M${X(-8)},${Y(30)} C${X(10)},${Y(40)} ${X(40)},${Y(40)} ${X(62)},${Y(36)} C${X(66)},${Y(60)} ${X(60)},${Y(100)} ${X(44)},${Y(124)} C${X(36)},${Y(132)} ${X(26)},${Y(128)} ${X(22)},${Y(120)} C${X(14)},${Y(130)} ${X(0)},${Y(128)} ${X(-4)},${Y(116)} C${X(-16)},${Y(110)} ${X(-24)},${Y(80)} ${X(-24)},${Y(50)} C${X(-22)},${Y(40)} ${X(-16)},${Y(32)} ${X(-8)},${Y(30)} Z" fill="${C.hair}" stroke="${INK}" stroke-width="${sw(3)}" stroke-linejoin="round"/>`;
  [0, 14, 28, 42].forEach(o => s += ink([[X(o), Y(52)], [X(o + 2), Y(86)], [X(o - 2), Y(114)]], sw(1.6), '#b8ae9c', .9));
  s += `<path d="M${X(52)},${Y(40)} C${X(64)},${Y(38)} ${X(74)},${Y(44)} ${X(76)},${Y(52)} C${X(66)},${Y(50)} ${X(58)},${Y(50)} ${X(50)},${Y(52)} Z" fill="${C.hair}" stroke="${INK}" stroke-width="${sw(2.2)}"/>`;
  // crown in profile
  s += `<path d="M${X(-62)},${Y(-44)} C${X(-66)},${Y(-104)} ${X(-30)},${Y(-136)} ${X(0)},${Y(-138)} C${X(34)},${Y(-136)} ${X(56)},${Y(-104)} ${X(54)},${Y(-50)} C${X(20)},${Y(-62)} ${X(-30)},${Y(-60)} ${X(-62)},${Y(-44)} Z" fill="${C.gold}" stroke="${INK}" stroke-width="${sw(4)}" stroke-linejoin="round"/>`;
  s += `<path d="M${X(-60)},${Y(-54)} C${X(-20)},${Y(-70)} ${X(30)},${Y(-70)} ${X(54)},${Y(-60)}" fill="none" stroke="${C.goldShade}" stroke-width="${sw(7)}"/>`;
  for (let i = 0; i < 5; i++) s += `<circle cx="${X(-44 + i * 22)}" cy="${Y(-64 + Math.abs(i - 2) * 1.5)}" r="${sw(4.4)}" fill="${i % 2 ? C.gem : C.gem2}" stroke="${INK}" stroke-width="${sw(1.5)}"/>`;
  s += `<path d="M${X(-10)},${Y(-136)} C${X(-12)},${Y(-152)} ${X(-4)},${Y(-162)} ${X(0)},${Y(-168)} C${X(4)},${Y(-162)} ${X(12)},${Y(-152)} ${X(10)},${Y(-136)} Z" fill="${C.gold}" stroke="${INK}" stroke-width="${sw(2.6)}"/>`;
  return s;
}
function hairNimbus(p, C) {
  // Brahma's heads as in the Puranas before Bhairav: four faces round one neck (front, two profiles; the fourth faces back,
  // hidden) and the fifth head above them. The fifth head has its own neck rising out of a white hair knot that the four
  // crowns ring round, so it grows from the cluster instead of sitting on a crown.
  const [x, y] = p.head; let back = '', front = '';
  back += `<circle cx="${x}" cy="${y - 70}" r="270" fill="#ffd27a" opacity=".2"/><circle cx="${x}" cy="${y - 70}" r="270" fill="none" stroke="${C.gold}" stroke-width="6" opacity=".7"/>`;
  // long white hair falling behind the shoulders
  back += `<path d="M${x - 150},${y - 10} C${x - 176},${y + 60} ${x - 170},${y + 140} ${x - 150},${y + 190} L${x + 150},${y + 190} C${x + 170},${y + 140} ${x + 176},${y + 60} ${x + 150},${y - 10} Z" fill="${C.hair2}" stroke="${INK}" stroke-width="4"/>`;
  // the fifth head faces upward/back and is not seen from this front angle; it is shown in the cutting scene from another angle
  // the two profile faces, looking left and right, set into the same skull mass
  back += profileHead(x - 96, y + 4, 0.86, -1, C) + profileHead(x + 96, y + 4, 0.86, 1, C);
  front = crown(x, y, 1, 1);
  return { back, front };
}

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
  proud: {},
  stern: { brow: 1, browUp: 0, eyeOpen: 0.9, iris: 1, mouth: 'closed', creases: 1 },
  roar: { brow: 1.25, browUp: 6, eyeOpen: 1.2, iris: 0.85, mouth: 'open', creases: 1.4 },   // attahasa
  grace: { brow: 0.35, browUp: -2, eyeOpen: 0.62, iris: 1, mouth: 'smile', creases: 0.5 },   // kripakara
};
function face(p, C) {
  // Brahma: an old, regal face; heavy half-lidded eyes looking down the nose (pride), white beard and moustache, vertical tilak
  const [x, y] = p.head; return headFace(x, y, 1, 0, C, MOUTH > .04 ? 'speak' : 'proud');
}
function headFace(x, y, k, turn, C, mood) {
  // one bearded face; k = scale, turn = -1..1 shifts the features toward one side (3/4 view)
  let s = ''; const X = v => x + (v + turn * 18) * k, Y = v => y + v * k, sw = w => w * k;
  s += `<path d="M${X(-60)},${Y(-6)} C${X(-30)},${Y(2)} ${X(30)},${Y(2)} ${X(60)},${Y(-6)} L${X(60)},${Y(6)} C${X(30)},${Y(14)} ${X(-30)},${Y(14)} ${X(-60)},${Y(6)} Z" fill="${C.skinShade}" opacity=".45"/>`;
  // tilak: sandal-paste vertical mark with a red dot
  s += `<path d="M${X(-5)},${Y(-60)} L${X(5)},${Y(-60)} L${X(3)},${Y(-26)} L${X(-3)},${Y(-26)} Z" fill="#fff3da" stroke="${INK}" stroke-width="${sw(1.6)}"/><circle cx="${X(0)}" cy="${Y(-30)}" r="${sw(4.5)}" fill="#c4202a"/>`;
  // white brows, a little arched
  const lift = mood === 'calm' ? 8 : 0;
  [-1, 1].forEach(sd => { const up = (mood === 'speak' && sd > 0) ? 8 : 0; s += `<path d="M${X(sd * 12)},${Y(-22 - lift)} C${X(sd * 28)},${Y(-27 - lift - up)} ${X(sd * 52)},${Y(-28 - lift - up)} ${X(sd * 62)},${Y((mood === 'proud' ? -25 : -31) - lift - up * .6)} C${X(sd * 50)},${Y(-22 - lift - up)} ${X(sd * 30)},${Y(-20 - lift - up)} ${X(sd * 14)},${Y(-16 - lift)} Z" fill="${C.hair}" stroke="${INK}" stroke-width="${sw(2.4)}" stroke-linejoin="round"/>`; });
  // eyes: heavy upper lids; proud = lids low, irises at the bottom (looking down at others); calm = closed arcs
  [-1, 1].forEach(sd => {
    const ex = X(sd * 34), ey = Y(0);
    if (mood === 'calm') { s += ink([[ex - sw(18), ey - sw(2)], [ex, ey + sw(5)], [ex + sw(18), ey - sw(2)]], sw(4.5)); return; }
    const id = 'bf' + (uid++), ry = Math.max(0.6, sw(mood === 'calm' ? 13 : mood === 'proud' ? 5.2 : 6.5) * (1 - BLINK)), rx = sw(19);
    s += `<ellipse cx="${ex}" cy="${ey + sw(2)}" rx="${rx}" ry="${ry}" fill="${C.eyeWhite}" stroke="${INK}" stroke-width="${sw(2.6)}"/>`;
    s += `<clipPath id="${id}"><ellipse cx="${ex}" cy="${ey + sw(2)}" rx="${rx}" ry="${ry}"/></clipPath><g clip-path="url(#${id})"><circle cx="${ex + sw(turn * 4)}" cy="${ey + sw(6)}" r="${sw(9)}" fill="${C.iris}"/><circle cx="${ex + sw(turn * 4)}" cy="${ey + sw(6)}" r="${sw(4)}" fill="${INK}"/></g>`;
    s += ink([[ex - sw(22), ey + sw(1)], [ex - sw(6), ey - ry], [ex + sw(10), ey - ry + sw(1)], [ex + sw(22), ey - sw(2)]], sw(6));
    s += ink([[ex - sw(16), ey + ry + sw(4)], [ex, ey + ry + sw(6)], [ex + sw(16), ey + ry + sw(3)]], sw(2), INK, .5);
  });
  // nose (long, straight)
  s += ink([[X(-2), Y(4)], [X(-6), Y(28)], [X(-14), Y(38)]], sw(3)) + ink([[X(-14), Y(38)], [X(0), Y(43)], [X(14), Y(38)]], sw(3.2));
  // white beard: a full, rounded beard covering cheeks and chin, wavy locks
  const bd = `M${X(-66)},${Y(8)} C${X(-74)},${Y(60)} ${X(-66)},${Y(104)} ${X(-50)},${Y(124)} C${X(-44)},${Y(134)} ${X(-34)},${Y(132)} ${X(-30)},${Y(126)} C${X(-26)},${Y(138)} ${X(-12)},${Y(142)} ${X(-6)},${Y(132)} C${X(-2)},${Y(142)} ${X(14)},${Y(142)} ${X(16)},${Y(130)} C${X(22)},${Y(138)} ${X(36)},${Y(136)} ${X(36)},${Y(124)} C${X(44)},${Y(130)} ${X(54)},${Y(124)} ${X(54)},${Y(114)} C${X(68)},${Y(96)} ${X(74)},${Y(56)} ${X(66)},${Y(8)} C${X(58)},${Y(40)} ${X(40)},${Y(54)} ${X(20)},${Y(56)} C${X(8)},${Y(48)} ${X(-8)},${Y(48)} ${X(-20)},${Y(56)} C${X(-40)},${Y(54)} ${X(-58)},${Y(40)} ${X(-66)},${Y(8)} Z`;
  s += `<path d="${bd}" fill="${C.hair}" stroke="${INK}" stroke-width="${sw(3.5)}" stroke-linejoin="round"/>`;
  for (let i = -3; i <= 3; i++) s += ink([[X(i * 14), Y(72)], [X(i * 15 + 2), Y(98)], [X(i * 14), Y(122 - Math.abs(i) * 2)]], sw(1.8), '#b8ae9c', .9);
  // mouth: a thin line inside the beard; proud = one corner up (a small smirk)
  const mouth = mood === 'speak' ? `<path d="M${X(-16)},${Y(78)} C${X(-16)},${Y(96)} ${X(16)},${Y(96)} ${X(16)},${Y(78)} Z" fill="${C.skin}"/><ellipse cx="${X(0)}" cy="${Y(84 + 4 * MOUTH)}" rx="${sw(8 + 3 * MOUTH)}" ry="${sw(2 + 9 * MOUTH)}" fill="#5a1a14" stroke="${INK}" stroke-width="${sw(2.6)}"/>`
    : mood === 'proud' ? `<path d="M${X(-14)},${Y(80)} C${X(-6)},${Y(85)} ${X(6)},${Y(85)} ${X(14)},${Y(80)} C${X(17)},${Y(78)} ${X(19)},${Y(74)} ${X(20)},${Y(71)}" fill="none" stroke="${INK}" stroke-width="${sw(3.4)}" stroke-linecap="round"/>`
    : `<path d="M${X(-12)},${Y(84)} C${X(-4)},${Y(86)} ${X(4)},${Y(86)} ${X(12)},${Y(84)}" fill="none" stroke="${INK}" stroke-width="${sw(3)}" stroke-linecap="round"/>`;
  // moustache: white, sweeping down and out over the beard
  [-1, 1].forEach(sd => s += `<path d="M${X(0)},${Y(50)} C${X(sd * 16)},${Y(44)} ${X(sd * 36)},${Y(50)} ${X(sd * 46)},${Y(64)} C${X(sd * 50)},${Y(72)} ${X(sd * 44)},${Y(76)} ${X(sd * 40)},${Y(70)} C${X(sd * 30)},${Y(60)} ${X(sd * 14)},${Y(58)} ${X(0)},${Y(60)} Z" fill="${C.hair}" stroke="${INK}" stroke-width="${sw(2.6)}" stroke-linejoin="round"/>`);
  s += mouth;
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
  // red silk dhoti with a gold border, front pleats falling between the legs, waist sash
  const d = 'M436,996 C490,1014 610,1014 662,996 C680,1120 690,1300 680,1500 C650,1514 620,1514 596,1506 C590,1400 572,1300 552,1236 C532,1300 512,1400 506,1506 C482,1514 452,1514 424,1500 C410,1300 418,1120 436,996 Z';
  let s = cel(d, '#b3202c', '#6e0f18', 18, 0) + `<path d="${d}" fill="none" stroke="${INK}" stroke-width="5.5" stroke-linejoin="round"/>`;
  s += `<path d="M424,1500 C452,1514 482,1514 506,1506 M596,1506 C620,1514 650,1514 680,1500" fill="none" stroke="${C.gold}" stroke-width="10"/>`;
  s += `<path d="M424,1500 C452,1514 482,1514 506,1506 M596,1506 C620,1514 650,1514 680,1500" fill="none" stroke="${INK}" stroke-width="2" transform="translate(0,-7)"/>`;
  // front pleats (gold-bordered fan) from the navel knot down
  const pl = 'M532,1020 C526,1160 516,1340 506,1506 C530,1516 574,1516 598,1506 C588,1340 576,1160 564,1020 Z';
  s += `<path d="${pl}" fill="#c9303a" stroke="${INK}" stroke-width="4"/>`;
  [[536, 520], [548, 546], [560, 572], [572, 592]].forEach(([x0, x1]) => s += ink([[x0, 1030], [(x0 + x1) / 2, 1260], [x1, 1500]], 2.2, INK, .55));
  s += `<path d="M506,1506 C530,1516 574,1516 598,1506" fill="none" stroke="${C.gold}" stroke-width="9"/>`;
  // fold lines over the thighs
  [[450, 1040, 440, 1480], [474, 1080, 486, 1470], [646, 1040, 664, 1480], [624, 1080, 612, 1470]].forEach(([a, b, c2, d2]) => s += ink([[a, b], [(a + c2) / 2 + 6, (b + d2) / 2], [c2, d2]], 2.4, INK, .5));
  // gold waist sash with a knot
  s += `<path d="M430,992 C490,1014 610,1014 668,992 L670,1024 C610,1044 490,1044 428,1024 Z" fill="${C.gold}" stroke="${INK}" stroke-width="4.5"/>`;
  s += `<path d="M534,1012 C524,1040 528,1070 540,1092 L556,1092 C568,1070 572,1040 562,1012 Z" fill="${C.gold}" stroke="${INK}" stroke-width="3.5"/>`;
  return s;
}

function ornaments(p, C) {
  let s = '';
  // gold collar
  s += `<path d="M482,690 C510,734 586,734 614,690 L626,706 C590,760 506,760 470,706Z" fill="${C.gold}" stroke="${INK}" stroke-width="5"/>`;
  for (let i = -3; i <= 3; i++) s += `<path d="M${548 + i * 19},${732 + (9 - i * i)} l-6,4 l6,10 l6,-10z" fill="${i % 2 ? C.gem : C.gem2}" stroke="${INK}" stroke-width="2"/>`;
  // white uttariya: a scarf over his left shoulder, falling down the back and front
  s += `<path d="M640,696 C690,700 716,730 712,780 C706,860 690,950 700,1010 L668,1010 C660,940 670,860 676,790 C680,750 664,724 630,716 Z" fill="#f4efe4" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>`;
  s += ink([[684, 760], [690, 880], [684, 990]], 2.2, '#bdb3a0', 1);
  // yajnopavita: the sacred thread, from his left shoulder across the chest to the right hip
  const sn = [[662, 712], [620, 800], [566, 880], [510, 950], [474, 1000]];
  s += `<path d="${ribbon(sn, [6, 6, 6, 6, 5])}" fill="#fffaf0" stroke="${INK}" stroke-width="2"/>`;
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
function damaruCords(c, ang, C) {
  const [x, y] = c;
  return `<g transform="translate(${f1(x)},${f1(y)}) rotate(${f1(ang)})"><path d="M-34,8 C-40,40 -52,60 -66,66 M34,8 C40,40 52,60 66,66" fill="none" stroke="${INK}" stroke-width="2.4"/><circle cx="-68" cy="68" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="3"/><circle cx="68" cy="68" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="3"/></g>`;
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


// ---------- Brahma's four attributes ----------
function vedaBook(c, ang, C) {
  // palm-leaf pothi: a stack of long narrow leaves between two wooden boards, a cord wound round it; held through the fist
  const t = T(c[0], c[1], ang, 1, 1), P = d => t.path(d);
  let s = `<path d="${P('M-18,-130 L18,-130 L18,130 L-18,130 Z')}" fill="#ead9a6" stroke="${INK}" stroke-width="4"/>`;
  for (let i = -2; i <= 2; i++) s += `<path d="${P(`M${i * 6},-126 L${i * 6},126`)}" stroke="#bda46a" stroke-width="1.6"/>`;
  s += `<path d="${P('M-23,-130 L-18,-130 L-18,130 L-23,130 Z M18,-130 L23,-130 L23,130 L18,130 Z')}" fill="#6e4020" stroke="${INK}" stroke-width="3"/>`;
  s += `<path d="${P('M-24,-136 L24,-136 L24,-122 L-24,-122 Z M-24,122 L24,122 L24,136 L-24,136 Z')}" fill="#8a5228" stroke="${INK}" stroke-width="3.5"/>`;
  [-90, -78, 78, 90].forEach(y => s += `<path d="${P(`M-25,${y} L25,${y}`)}" stroke="#b0202d" stroke-width="4"/>`);

  return s;
}
function lotusStem(c, ang, C) {
  // pink lotus on a green stem, held upright through the fist, flower above
  const t = T(c[0], c[1], ang, 1, 1), P = d => t.path(d);
  let s = `<path d="${P('M-8,-150 C-9,-60 -7,40 -5,130 L5,130 C7,40 9,-60 8,-150 Z')}" fill="#3e7d3a" stroke="${INK}" stroke-width="3"/>`;
  const petal = (a, len, col) => `<path d="${P(`M0,-150 C${-14 + a},${-170} ${-10 + a * 1.6},${-150 - len} ${a * 1.4},${-158 - len} C${10 + a * 1.6},${-150 - len} ${14 + a},${-170} 0,-150 Z`)}" fill="${col}" stroke="${INK}" stroke-width="3"/>`;
  s += petal(-30, 30, '#e98aa6') + petal(30, 30, '#e98aa6') + petal(-14, 46, '#f3a6bd') + petal(14, 46, '#f3a6bd') + petal(0, 54, '#f9c2d2');
  s += `<path d="${P('M-22,-150 C-12,-140 12,-140 22,-150')}" fill="none" stroke="#3e7d3a" stroke-width="5"/>`;
  return s;
}
function kamandalu(c, ang, C) {
  // kamandalu: round-bellied water pot with a narrow neck, a spout, and an arched handle whose top bar passes through the fist
  const [x, y] = c; let s = '';
  s += `<path d="M${x - 42},${y + 4} L${x + 42},${y + 4} M${x - 40},${y + 2} C${x - 46},${y + 30} ${x - 40},${y + 58} ${x - 28},${y + 74} M${x + 40},${y + 2} C${x + 46},${y + 30} ${x + 40},${y + 58} ${x + 28},${y + 74}" fill="none" stroke="#6e4a20" stroke-width="8" stroke-linecap="round"/>`;
  s += `<path d="M${x - 24},${y + 70} L${x - 20},${y + 86} L${x + 20},${y + 86} L${x + 24},${y + 70} Z" fill="#c48a3c" stroke="${INK}" stroke-width="3.5"/>`;
  s += `<path d="M${x - 30},${y + 70} C${x - 24},${y + 64} ${x + 24},${y + 64} ${x + 30},${y + 70} C${x + 24},${y + 76} ${x - 24},${y + 76} ${x - 30},${y + 70} Z" fill="#8a5a24" stroke="${INK}" stroke-width="3"/>`;
  s += `<path d="M${x + 22},${y + 84} L${x + 40},${y + 74} L${x + 44},${y + 82} L${x + 26},${y + 92} Z" fill="#c48a3c" stroke="${INK}" stroke-width="3"/>`;
  s += `<path d="M${x - 20},${y + 86} C${x - 86},${y + 100} ${x - 92},${y + 200} ${x - 44},${y + 226} C${x - 16},${y + 240} ${x + 16},${y + 240} ${x + 44},${y + 226} C${x + 92},${y + 200} ${x + 86},${y + 100} ${x + 20},${y + 86} Z" fill="#b07a34" stroke="${INK}" stroke-width="4.5"/>`;
  s += `<path d="M${x - 50},${y + 120} C${x - 58},${y + 150} ${x - 46},${y + 178} ${x - 26},${y + 188}" fill="none" stroke="#e7b86a" stroke-width="6" opacity=".8"/>`;
  s += `<path d="M${x - 76},${y + 150} C${x - 30},${y + 164} ${x + 30},${y + 164} ${x + 76},${y + 150}" fill="none" stroke="${C.goldShade}" stroke-width="3"/>`;
  return s;
}
function malaLoop(c, ang, C, w) {
  // the beads wrap over the closed fingers; both strands fall from the two sides of the fist and meet in a short loop
  // that lies on the inside of the forearm, with the guru bead and tassel resting at the wrist
  const [cx, cy] = c, [wx, wy] = w; let s = '';
  const strand = (sx) => { const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; const x = cx + sx * 26 * (1 - u) + (wx - cx) * u * 0.9, y = cy - 6 + (wy + 40 - cy) * u + Math.sin(u * Math.PI) * 18; pts.push([x, y]); } return pts; };
  [-1, 1].forEach(sx => strand(sx).forEach(([x, y]) => s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="6.5" fill="#8a3a22" stroke="${INK}" stroke-width="2"/>`));
  for (let i = -2; i <= 2; i++) s += `<circle cx="${f1(cx + i * 12)}" cy="${f1(cy - 16 + Math.abs(i) * 4)}" r="6.5" fill="#8a3a22" stroke="${INK}" stroke-width="2"/>`;
  const gx = cx + (wx - cx) * 0.9, gy = wy + 40;
  s += `<circle cx="${f1(gx)}" cy="${f1(gy + 8)}" r="9" fill="${C.gold}" stroke="${INK}" stroke-width="2"/><path d="M${f1(gx - 6)},${f1(gy + 16)} L${f1(gx + 6)},${f1(gy + 16)} L${f1(gx + 2)},${f1(gy + 40)} L${f1(gx - 2)},${f1(gy + 40)} Z" fill="#b0202d" stroke="${INK}" stroke-width="1.6"/>`;
  return s;
}
function lotusSeat(p, C) {
  // a full sacred lotus (padmasana) in perspective: tall back petals behind the feet, a broad seed-pod disc, two front rings of
  // big rounded petals curving toward us, each petal shaded from deep pink at the base to pale at the tip, with a mid-vein
  const cx = 548, cy = 1214; let back = `<defs><linearGradient id="ptl" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#c94f7c"/><stop offset=".55" stop-color="#f08fb0"/><stop offset="1" stop-color="#fde4ec"/></linearGradient><linearGradient id="ptl2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8406c"/><stop offset=".5" stop-color="#ea7fa3"/><stop offset="1" stop-color="#fbd3e0"/></linearGradient></defs>`, front = '';
  const petal = (bx, by, ang, len, wid, grad) => { const t = T(bx, by, ang, 1, 1); return `<path d="${t.path(`M0,0 C${-wid},${-len * .25} ${-wid * .9},${-len * .8} 0,${-len} C${wid * .9},${-len * .8} ${wid},${-len * .25} 0,0 Z`)}" fill="url(#${grad})" stroke="${INK}" stroke-width="3.6" stroke-linejoin="round"/><path d="${t.path(`M0,-6 C${wid * .1},${-len * .4} ${wid * .05},${-len * .7} 0,${-len * .88}`)}" fill="none" stroke="#a83a62" stroke-width="2.2" opacity=".55"/>`; };
  for (let i = 0; i < 11; i++) { const a = Math.PI + Math.PI * (i + 0.5) / 11; back += petal(cx + Math.cos(a) * 300, cy + Math.sin(a) * 60, Math.cos(a) * 30, 150, 50, 'ptl'); }
  for (let i = 0; i < 10; i++) { const a = Math.PI + Math.PI * (i + 1) / 11; back += petal(cx + Math.cos(a) * 350, cy + Math.sin(a) * 40 + 14, Math.cos(a) * 56, 124, 48, 'ptl'); }
  back += `<ellipse cx="${cx}" cy="${cy}" rx="340" ry="62" fill="#f2c94c" stroke="${INK}" stroke-width="4.5"/><ellipse cx="${cx}" cy="${cy - 4}" rx="312" ry="50" fill="#f7da78"/>`;
  for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2, r = 280 + (i % 3) * 10; back += `<circle cx="${f1(cx + Math.cos(a) * r)}" cy="${f1(cy + Math.sin(a) * r * 0.2)}" r="3.4" fill="#d9a12a"/>`; }
  for (let i = 0; i < 13; i++) { const a = Math.PI * (i + 0.5) / 13; front += petal(cx + Math.cos(a) * 340, cy + Math.sin(a) * 60, 180 + Math.cos(a) * 52, 112, 54, 'ptl2'); }
  for (let i = 0; i < 11; i++) { const a = Math.PI * (i + 0.5) / 11; front += petal(cx + Math.cos(a) * 300, cy + Math.sin(a) * 74 + 22, 180 + Math.cos(a) * 40, 100, 52, 'ptl'); }
  return { back, front };
}

// ---------- seated in padmasana ----------
const SEAT = {
  thighL: [[486, 1030], [390, 1092], [292, 1148]], thighR: [[610, 1030], [706, 1092], [804, 1148]],
  shinL: [[292, 1162], [440, 1190], [610, 1146]], shinR: [[804, 1162], [656, 1194], [486, 1150]],
};
function seatedFoot(a, dir) {
  // sole turned up, resting on the opposite thigh; toes point outward and a little up
  const [x, y] = a, d = dir;
  return `M${x - 30 * d},${y - 22} C${x},${y - 34} ${x + 40 * d},${y - 36} ${x + 70 * d},${y - 30} C${x + 86 * d},${y - 26} ${x + 92 * d},${y - 12} ${x + 84 * d},${y} C${x + 92 * d},${y + 10} ${x + 84 * d},${y + 22} ${x + 70 * d},${y + 20} C${x + 40 * d},${y + 26} ${x},${y + 26} ${x - 30 * d},${y + 18} Z`;
}
function seatedDhoti(C) {
  // red dhoti over the hips and thighs to the knees, folds running from the waist to the knees; gold border at the knees
  const d = 'M436,996 C490,1014 610,1014 662,996 C700,1040 770,1090 830,1140 C840,1170 820,1190 790,1196 C700,1204 620,1200 548,1196 C476,1200 396,1204 306,1196 C276,1190 256,1170 266,1140 C326,1090 396,1040 436,996 Z';
  let s = cel(d, '#b3202c', '#6e0f18', 18, 0) + `<path d="${d}" fill="none" stroke="${INK}" stroke-width="5.5" stroke-linejoin="round"/>`;
  s += `<path d="M266,1150 C276,1186 300,1194 330,1196 M766,1196 C796,1194 820,1186 830,1150" fill="none" stroke="${C.gold}" stroke-width="9"/>`;
  [[460, 1024, 300, 1150, 0], [482, 1040, 350, 1170, 14], [506, 1050, 410, 1186, 20], [636, 1024, 796, 1150, 0], [614, 1040, 746, 1170, 14], [590, 1050, 686, 1186, 20]].forEach(([a, b, c2, d2, bow]) => s += ink([[a, b], [(a + c2) / 2, (b + d2) / 2 + 18 + bow], [c2, d2]], 2.6, INK, .5));
  s += `<path d="M330,1120 C380,1090 450,1080 500,1100 C450,1110 390,1124 340,1146 Z M766,1120 C716,1090 646,1080 596,1100 C646,1110 706,1124 756,1146 Z" fill="#6e0f18" opacity=".45"/>`;
  // front pleat fan between the knees
  s += `<path d="M532,1020 C528,1080 520,1140 504,1196 L592,1196 C576,1140 568,1080 564,1020 Z" fill="#c9303a" stroke="${INK}" stroke-width="4"/>`;
  [[538, 516], [548, 538], [558, 560], [568, 580]].forEach(([x0, x1]) => s += ink([[x0, 1030], [(x0 + x1) / 2, 1120], [x1, 1190]], 2.2, INK, .55));
  s += `<path d="M430,992 C490,1014 610,1014 668,992 L670,1024 C610,1044 490,1044 428,1024 Z" fill="${C.gold}" stroke="${INK}" stroke-width="4.5"/>`;
  s += `<path d="M534,1012 C524,1036 528,1056 540,1070 L556,1070 C568,1056 572,1036 562,1012 Z" fill="${C.gold}" stroke="${INK}" stroke-width="3.5"/>`;
  return s;
}
function potOnPalm(c, C) {
  // kamandalu standing upright on the palm: round brass body, narrow neck, flared rim, short spout on the shoulder
  const [x, y] = c; let s = '';
  s += `<path d="M${x + 26},${y - 66} C${x + 44},${y - 74} ${x + 54},${y - 86} ${x + 58},${y - 98} L${x + 72},${y - 92} C${x + 68},${y - 74} ${x + 56},${y - 54} ${x + 40},${y - 42} Z" fill="#b07a34" stroke="${INK}" stroke-width="3.6" stroke-linejoin="round"/>`;
  s += `<path d="M${x - 12},${y - 70} L${x - 12},${y - 104} C${x - 22},${y - 108} ${x - 28},${y - 114} ${x - 26},${y - 120} L${x + 26},${y - 120} C${x + 28},${y - 114} ${x + 22},${y - 108} ${x + 12},${y - 104} L${x + 12},${y - 70} Z" fill="#b07a34" stroke="${INK}" stroke-width="3.4" stroke-linejoin="round"/><path d="M${x - 24},${y - 118} L${x + 24},${y - 118}" stroke="#d29a46" stroke-width="3"/>`;

  s += `<path d="M${x - 12},${y - 70} C${x - 70},${y - 62} ${x - 74},${y + 8} ${x - 34},${y + 16} C${x - 12},${y + 20} ${x + 12},${y + 20} ${x + 34},${y + 16} C${x + 74},${y + 8} ${x + 70},${y - 62} ${x + 12},${y - 70} Z" fill="#b07a34" stroke="${INK}" stroke-width="4.2"/>`;
  s += `<path d="M${x - 50},${y - 30} C${x - 30},${y - 22} ${x + 30},${y - 22} ${x + 50},${y - 30}" fill="none" stroke="${C.goldShade}" stroke-width="3"/>`;
  s += `<path d="M${x - 46},${y - 46} C${x - 52},${y - 20} ${x - 40},${y + 2} ${x - 24},${y + 8}" fill="none" stroke="#e7b86a" stroke-width="5" opacity=".8"/>`;
  return s;
}
function malaWound(h, C) {
  // the beads are wound twice round the closed fingers (over the knuckle band) with a short end lying on the back of the hand
  let s = ''; const bead = (q) => `<circle cx="${f1(q[0])}" cy="${f1(q[1])}" r="6.2" fill="#8a3a22" stroke="${INK}" stroke-width="2"/>`;
  for (let i = 1; i <= 6; i++) s += bead(h.t(108 + i * 5, 64 + i * 12.5));
  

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
  skin: '#e0a25a', skinShade: '#a8642c', nail: '#c9b7c8', hair: '#f1ece2', hair2: '#d9d1c2', goldShade: '#8f611c', band: '#d4a03e', boneShade: '#bfae8a', hairTip: '#e8642a', gold: '#f0bd4c', gem: '#d32f37', gem2: '#2f8fd0',
  moon: '#fff4d1', snake: '#3a8a55', snake2: '#5f9a3a', snakeBelly: '#d6e9a8', ash: '#f8f2e4', eyeWhite: '#fff1dc', iris: '#6b3a1e',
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
let BLINK = 0, MOUTH = 0;
function build(p = pose(), opts = {}) {
  BLINK = p.blink || 0; MOUTH = p.mouthOpen || 0;
  uid = 0;
  const ext = (q, L = 34) => { const [e, w] = [q[1], q[2]]; const dx = w[0] - e[0], dy = w[1] - e[1], d = Math.hypot(dx, dy); return [q[0], q[1], q[2], [w[0] + dx / d * L, w[1] + dy / d * L]]; };
  const arm = q => ribbon(ext(q), ARM_W, false), leg = q => ribbon(q, LEG_W);
  const A = { uL: arm(p.uL), uR: ribbon(ext(p.uR, 18), ARM_W, false), lL: arm(p.lL), lR: ribbon(ext(p.lR, 10), ARM_W, false) };
  const armFill = q => null;
  const S = HAND_SCALE, HC = { skin: C.skin, skinShade: C.skinShade, nail: C.nail, thumb: C.skin };
  // trishul (his upper left): hand horizontal, shaft vertical through the grip
  // cartoon key-drawing hands (pure code), each placed at its wrist
  const HS = 0.74;
  const wrap = h => ({ ...h, silParts: [h.palm, ...h.fingerPaths, ...(h.axis ? [h.thumbPath] : [])] });
  const TRI = 0; const hT = wrap(hand2d('fist', { wrist: p.uR[2], angle: -67, scale: HS, thumbIn: true }, HC));
  const hS = wrap(hand2d('fist', { wrist: p.lL[2], angle: 0, mirror: true, scale: HS }, HC));
  const hD = wrap(hand2d('fist', { wrist: p.uL[2], angle: 67, scale: HS, thumbIn: true, mirror: true }, HC));
  let FC = 0; const shadeFront = (paths, palmD) => { const id = 'fgc' + (++FC); return `<clipPath id="${id}">${paths.map(d => `<path d="${d}"/>`).join('')}</clipPath><g clip-path="url(#${id})">` + celMulti([ribbon(p.lR, ARM_W, false), palmD, ...paths], C.skin, C.skinShade, 10, 4) + '</g>'; };
  const hK = wrap(hand2d('open', { wrist: p.lR[2], angle: 4, scale: HS, variant: 'side2', shadeFront }, HC));
  const hands = [hT.palm, hS.palm, hD.palm, hK.palm];
  const seatSkin = [ribbon(SEAT.thighL, [110, 100, 86]), ribbon(SEAT.thighR, [110, 100, 86])];
  const shins = [ribbon(SEAT.shinL, [84, 70, 50]), ribbon(SEAT.shinR, [84, 70, 50]), seatedFoot(SEAT.shinL[2], 1), seatedFoot(SEAT.shinR[2], -1)];
  const skin = [A.uL, A.uR, A.lL, A.lR, torso(), neck(p), ...seatSkin, ...ears(p), headShape(p), ...hands];
  const vb = opts.viewBox || '0 0 1080 1920';
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${opts.w || 1080}" height="${opts.h || 1920}" viewBox="${vb}">` + defs();
  if (!opts.noBg) s += background();
  const H = hairNimbus(p, C);
  s += '<g transform="translate(0,250)">';
  s += `<g transform="rotate(${p.tilt} ${p.head[0]} 640)">${H.back}</g>`;
  if (opts.dog) s += dog(C);
  // props behind the body; the grip region is re-drawn depth-sorted with the fingers
  { const g = hT.t(124, 108); s += vedaBook(g, 113, C); }
  { const g = hS.t(124, 108); s += lotusStem(g, 0, C); }
  const LS = lotusSeat(p, C); s += LS.back;
  s += `<g stroke="${INK}" stroke-width="13" stroke-linejoin="round" fill="${INK}">${skin.map(d => `<path d="${d}"/>`).join('')}</g>`;
  s += `<g fill="${C.skin}">${skin.map(d => `<path d="${d}"/>`).join('')}</g>`;
  [[p.uR, hT], [p.lL, hS], [p.uL, hD], [p.lR, hK]].forEach(([q, hh]) => { s += celMulti([ribbon(q, ARM_W, false), ...hh.silParts], C.skin, C.skinShade, 10, 4); });
  seatSkin.forEach(d => s += cel(d, C.skin, C.skinShade, 14, 5));
  // carry the same arm shading straight on into each hand (same light direction), so nothing ends at the wrist

  s += cel(torso(), C.skin, C.skinShade, 30, 8) + cel(neck(p), C.skin, C.skinShade, 16, 0);
  const hx = p.head[0];
  s += `<g filter="url(#rimF)" opacity=".3">${skin.map(d => `<path d="${d}" fill="#fff"/>`).join('')}</g>`;
  s += anatomy(p, C);
  s += seatedDhoti(C);
  s += `<g stroke="${INK}" stroke-width="10" stroke-linejoin="round" fill="${INK}">${shins.map(d => `<path d="${d}"/>`).join('')}</g><g fill="${C.skin}">${shins.map(d => `<path d="${d}"/>`).join('')}</g>` + shins.map(d => cel(d, C.skin, C.skinShade, 10, 4)).join('');
  s += LS.front;
  s += ornaments(p, C);
  [hT, hS, hD].forEach(h => s += h.palmDetail + h.fingers + h.thumb);
  s += hK.palmDetail + potOnPalm(hK.t(62, 46), C) + hK.fingers;
  s += malaWound(hD, C);
  s += `<g transform="rotate(${p.tilt} ${p.head[0]} 640)">` + cel(headShape(p), C.skin, C.skinShade, 18, 4) + H.front + earrings(p, C) + face(p, C) + `</g>`;
  s += '</g>';
  if (!opts.noBg) s += `<rect width="1080" height="1920" fill="url(#vig)"/><rect width="1080" height="1920" filter="url(#grain)"/>`;
  return s + '</svg>';
}
module.exports = { build, pose, EXPR };
