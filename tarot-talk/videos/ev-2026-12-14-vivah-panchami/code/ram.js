// Shri Ram, young prince of Ayodhya, cinematic event-reel style (flat inked, cel shaded), pure SVG code.
// Design sources (see ../PROMPTS.md section 1):
//  - Skin dark like a rain cloud (neel-megh shyam), lotus eyes, long arms, broad shoulders: Valmiki + Manas descriptions.
//  - Pitambar (yellow dhoti), uttariya, sacred thread, quiver on the back (he travels with Vishwamitra as an archer prince).
//  - No tall crown in Mithila: hair in a topknot with a thin gold band. Vaishnava urdhva-pundra tilak.
//  - No bow in his hands (the only bow in the film is Shiva's).
// Moves only through joints: shoulder-elbow-wrist IK, wrist turn, neck tilt, breath, eyelids.
const INK = '#150c10';
const f = v => (+v).toFixed(1);
const lerp = (a, b, t) => a + (b - a) * t;
const C = {
  skin: '#2f4f86', skinSh: '#1f3562', skinLt: '#45679e', lip: '#5b4a7e',
  dhoti: '#f2b51f', dhotiSh: '#cf8c12', border: '#b3261e', gold: '#f3c444', goldSh: '#b8861d',
  utt: '#f08a2c', uttSh: '#c8641a', hair: '#1a1220', hairLt: '#3a2a44', thread: '#f6efe0',
  strap: '#7a4a28', quiver: '#8a5530', quiverSh: '#5e3820', feather: '#e9e2d0', featherR: '#c0392b',
  eyeW: '#fbf6ee', iris: '#2a1a14', tilakW: '#fbf6ee', tilakR: '#d0262e', anklet: '#e9e9ef'
};
let UID = 0, ARMS_FRONT = '', UPPER = '';
// closed smooth path through points (Catmull-Rom)
function smooth(pts, closed = true) {
  const n = pts.length, g = i => pts[(i + n) % n];
  let d = `M${f(pts[0][0])},${f(pts[0][1])}`;
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = closed ? g(i - 1) : pts[Math.max(0, i - 1)], p1 = g(i), p2 = closed ? g(i + 1) : pts[Math.min(n - 1, i + 1)], p3 = closed ? g(i + 2) : pts[Math.min(n - 1, i + 2)];
    d += ` C${f(p1[0] + (p2[0] - p0[0]) / 6)},${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)},${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])},${f(p2[1])}`;
  }
  return d + (closed ? ' Z' : '');
}
// cel shading: shadow colour, then the lit colour shifted toward the light (upper left), clipped to the shape
function cel(d, base, shade, k = 9, lw = 5) {
  const id = 'rc' + (UID++);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/><path d="${d}" fill="${base}" transform="translate(${-k},${-k * 0.6})"/></g><path d="${d}" fill="none" stroke="${INK}" stroke-width="${lw}" stroke-linejoin="round"/>`;
}
const line = (pts, w = 3, op = 0.6, col = INK) => `<path d="${smooth(pts, false)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" opacity="${op}"/>`;
// tapered limb outline along a 3-point chain with widths at each point
function limb(a, b, c, wa, wb, wc) {
  const pts = [a, b, c], ws = [wa, wb, wc], L = [], R = [];
  for (let i = 0; i < 3; i++) {
    const p = pts[Math.max(0, i - 1)], q = pts[Math.min(2, i + 1)];
    let dx = q[0] - p[0], dy = q[1] - p[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    L.push([pts[i][0] - dy * ws[i] / 2, pts[i][1] + dx * ws[i] / 2]); R.push([pts[i][0] + dy * ws[i] / 2, pts[i][1] - dx * ws[i] / 2]);
  }
  // round caps
  const capEnd = [c[0] + (c[0] - b[0]) / Math.hypot(c[0] - b[0], c[1] - b[1]) * wc * 0.35, c[1] + (c[1] - b[1]) / Math.hypot(c[0] - b[0], c[1] - b[1]) * wc * 0.35];
  const capStart = [a[0] - (b[0] - a[0]) / Math.hypot(b[0] - a[0], b[1] - a[1]) * wa * 0.4, a[1] - (b[1] - a[1]) / Math.hypot(b[0] - a[0], b[1] - a[1]) * wa * 0.4];
  return smooth([capStart, ...L, capEnd, ...R.reverse()]);
}
// two-bone IK: elbow on the side given by sgn
function ik(S, W, a, b, sgn) {
  let dx = W[0] - S[0], dy = W[1] - S[1], d = Math.hypot(dx, dy);
  d = Math.min(d, a + b - 1);
  const ang = Math.atan2(dy, dx), cosA = (a * a + d * d - b * b) / (2 * a * d), A = Math.acos(Math.max(-1, Math.min(1, cosA)));
  const e = ang + sgn * A;
  return [S[0] + Math.cos(e) * a, S[1] + Math.sin(e) * a];
}
// flat cartoon hand in a local frame: wrist at 0,0, fingers toward +y. thumb on +x side (mirror flips it)
function hand(W, angDeg, sx, mirror, sy = 1) {
  const r = (angDeg - 90) * Math.PI / 180, c = Math.cos(r), s = Math.sin(r), m = mirror ? -1 : 1; sx *= 1.22; sy *= 1.22;
  const T = ([x, y0]) => { const y = y0 * sy; return [W[0] + (x * sx * m) * c - y * s, W[1] + (x * sx * m) * s + y * c]; };
  const palm = [[-17, -4], [-21, 26], [-20, 58], [-16, 84], [-8, 96], [3, 97], [12, 90], [18, 70], [20, 44], [19, 18], [16, -4]].map(T);
  const thumb = [[12, 14], [26, 30], [31, 48], [28, 60], [21, 58], [16, 42]].map(T);
  let o = `<path d="${smooth(thumb)}" fill="${C.skin}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  o += cel(smooth(palm), C.skin, C.skinSh, 5, 4.5);
  o += line([[-9, 58], [-9, 92]].map(T), 2.4, 0.5) + line([[1, 60], [1, 94]].map(T), 2.4, 0.5) + line([[10, 58], [10, 86]].map(T), 2.4, 0.5);
  o += line([[14, 22], [18, 40]].map(T), 2.4, 0.5);
  return o;
}
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);

// pose params: breath (0..1 phase value -1..1), pranam 0..1, bow 0..1, eyes open 0..1, look x, sway
function build(p = {}) {
  const br = p.breath || 0, pr = p.pranam || 0, bow = p.bow || 0, eye = p.eye ?? 1, sway = p.sway || 0, lookX = p.lookX || 0;
  UID = 0;
  const lift = br * 3;                 // shoulders rise on the in-breath
  const hx = 540 + sway * 3 + bow * 2, hy = 600 - lift * 0.6 + bow * 10, hTilt = sway * 1.2 + bow * 7;
  const SL = [404, 806 - lift], SR = [676, 806 - lift];     // his right shoulder is viewer-left
  // wrists: relaxed at the thighs -> anjali at the chest (arc that passes in front of the body)
  const k = ease(pr), ky = k, kx = ease(Math.max(0, (pr - 0.25) / 0.75));
  const WL0 = [392, 1178 - lift * 0.3], WR0 = [688, 1178 - lift * 0.3];
  const WL = [lerp(392, 526, kx), lerp(1178, 892, ky) - lift * 0.3];
  const WR = [lerp(688, 554, kx), lerp(1178, 892, ky) - lift * 0.3];
  // the elbows stay close to the ribs while the forearms swing forward and up (seen from the front they shorten)
  const EL = [lerp(...[ik(SL, WL0, 200, 182, 1)[0], ik(SL, [526, 892], 168, 126, 1)[0]], k), lerp(...[ik(SL, WL0, 200, 182, 1)[1], ik(SL, [526, 892], 168, 126, 1)[1]], k)];
  const ER = [lerp(...[ik(SR, WR0, 200, 182, -1)[0], ik(SR, [554, 892], 168, 126, -1)[0]], k), lerp(...[ik(SR, WR0, 200, 182, -1)[1], ik(SR, [554, 892], 168, 126, -1)[1]], k)];
  const fa = (E, W) => Math.atan2(W[1] - E[1], W[0] - E[0]) * 180 / Math.PI;
  const ka = ease(Math.min(1, pr * 1.5));
  const angL = lerp(90, -82, ka), angR = lerp(90, 262, ka);
  const hsx = lerp(1, 0.62, ka);
  let s = '';

  // ---- quiver on his back, over his right shoulder (viewer-left) ----
  const q0 = [372, 612], q1 = [470, 1010];
  const qang = Math.atan2(q1[1] - q0[1], q1[0] - q0[0]);
  const qn = [-Math.sin(qang), Math.cos(qang)];
  const qw = 46, qd = [q0, q1].flatMap((p, i) => i ? [[p[0] + qn[0] * qw / 2, p[1] + qn[1] * qw / 2], [p[0] - qn[0] * qw / 2, p[1] - qn[1] * qw / 2]] : [[p[0] - qn[0] * qw / 2, p[1] - qn[1] * qw / 2], [p[0] + qn[0] * qw / 2, p[1] + qn[1] * qw / 2]]);
  // arrows (fletching) sticking out of the quiver mouth
  [[-14, 0], [0, -10], [13, -2]].forEach(([o2, up], i) => {
    const bx = q0[0] + qn[0] * o2, by = q0[1] + qn[1] * o2, ax = bx - Math.cos(qang) * (58 - up), ay = by - Math.sin(qang) * (58 - up);
    s += `<path d="M${f(bx)},${f(by)} L${f(ax)},${f(ay)}" stroke="${C.quiverSh}" stroke-width="5"/>`;
    const fx = ax + Math.cos(qang) * 26, fy = ay + Math.sin(qang) * 26;
    s += `<path d="M${f(ax)},${f(ay)} L${f(fx + qn[0] * 11)},${f(fy + qn[1] * 11)} L${f(fx)},${f(fy)} L${f(fx - qn[0] * 11)},${f(fy - qn[1] * 11)} Z" fill="${i === 1 ? C.featherR : C.feather}" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/>`;
  });
  s += cel('M' + qd.map(q => f(q[0]) + ',' + f(q[1])).join(' L') + ' Z', C.quiver, C.quiverSh, 6, 4.5);
  s += `<path d="M${f(qd[0][0])},${f(qd[0][1])} L${f(qd[1][0])},${f(qd[1][1])}" stroke="${C.gold}" stroke-width="8"/>`;

  // ---- hair falling behind the shoulders ----
  s += `<g transform="rotate(${f(hTilt * 0.5)} ${hx} ${hy + 80})"><path d="${smooth([[hx - 70, hy - 50], [hx - 84, hy + 20], [hx - 86, hy + 110], [hx - 64, hy + 150], [hx - 30, hy + 130], [hx + 30, hy + 130], [hx + 64, hy + 150], [hx + 86, hy + 110], [hx + 84, hy + 20], [hx + 70, hy - 50], [hx, hy - 90]])}" fill="${C.hair}" stroke="${INK}" stroke-width="5"/></g>`;

  // ---- legs below the dhoti and feet ----
  const footY = 1712;
  [[495, -1], [585, 1]].forEach(([x, sd]) => {
    s += cel(`M${x - 22},1520 L${x + 22},1520 L${x + 16 + sd * 2},1694 L${x - 16 + sd * 2},1694 Z`, C.skin, C.skinSh, 6);
    const ft = [[x - 20 + sd * 2, 1680], [x + 20 + sd * 2, 1680], [x + 28 + sd * 22, 1700], [x + 18 + sd * 44, footY + 8], [x - 8 + sd * 40, footY + 13], [x - 30 + sd * 10, footY + 9], [x - 28 + sd * 2, 1698]];
    s += cel(smooth(ft), C.skin, C.skinSh, 5);
    s += `<path d="M${x - 18 + sd * 2},1676 Q${x},1684 ${x + 18 + sd * 2},1676" fill="none" stroke="${C.anklet}" stroke-width="7"/><path d="M${x - 18 + sd * 2},1676 Q${x},1684 ${x + 18 + sd * 2},1676" fill="none" stroke="${INK}" stroke-width="2" opacity=".6"/>`;
  });

  // ---- dhoti (pitambar), front pleats with a red-gold border ----
  const dh = smooth([[440, 996], [640, 996], [660, 1090], [656, 1250], [636, 1400], [620, 1532], [562, 1536], [554, 1300], [540, 1240], [526, 1300], [518, 1536], [460, 1532], [444, 1400], [424, 1250], [420, 1090]]);
  s += cel(dh, C.dhoti, C.dhotiSh, 12);
  // folds wrapping each leg (kachha style) and the knee shapes
  s += line([[470, 1110], [500, 1230], [520, 1300]], 3, 0.4) + line([[610, 1110], [580, 1230], [560, 1300]], 3, 0.4);
  s += line([[440, 1300], [470, 1360], [500, 1420]], 3, 0.4) + line([[640, 1300], [610, 1360], [580, 1420]], 3, 0.4);
  s += line([[464, 1526], [490, 1522], [516, 1530]], 6, 1, C.border) + line([[564, 1530], [590, 1522], [616, 1526]], 6, 1, C.border);
  // front pleat panel hanging from the waist knot
  const pl = smooth([[516, 1010], [564, 1010], [576, 1200], [570, 1420], [540, 1446], [510, 1420], [504, 1200]]);
  s += cel(pl, C.dhoti, C.dhotiSh, 6, 4);
  for (let i = -2; i <= 2; i++) s += line([[540 + i * 6, 1020], [540 + i * 10, 1230], [540 + i * 11, 1420]], 2.6, 0.45);
  s += line([[510, 1420], [540, 1446], [570, 1420]], 7, 1, C.border);
  // kamarbandh (waist sash) with a hanging knot end
  s += cel(`M436,986 C500,1000 580,1000 644,986 L648,1022 C580,1034 500,1034 432,1022 Z`, C.border, '#7e1a15', 6, 4.5);
  s += line([[436, 1004], [644, 1004]], 3, 0.8, C.gold);
  s += cel(smooth([[528, 1018], [552, 1018], [560, 1110], [546, 1190], [534, 1190], [524, 1110]]), C.border, '#7e1a15', 5, 4);

  s += '%%UPPER%%';
  // ---- torso (bare chest) ----
  const tr = smooth([[512, 728 - lift], [568, 728 - lift], [660, 748 - lift], [694, 770 - lift], [702, 826 - lift * 0.5], [686, 872], [660, 930], [644, 996], [436, 996], [420, 930], [394, 872], [378, 826 - lift * 0.5], [386, 770 - lift], [420, 748 - lift]]);
  s += cel(tr, C.skin, C.skinSh, 14);
  // light anatomy: collarbones, pecs, navel
  s += line([[456, 768 - lift], [506, 780 - lift], [532, 776 - lift]], 3.6, 0.7) + line([[624, 768 - lift], [574, 780 - lift], [548, 776 - lift]], 3.6, 0.7);
  s += line([[448, 836], [494, 872], [534, 864]], 4, 0.7) + line([[632, 836], [586, 872], [546, 864]], 4, 0.7) + line([[540, 790], [540, 850]], 2.6, 0.45);
  s += line([[392, 790 - lift], [408, 830]], 3, 0.5) + line([[688, 790 - lift], [672, 830]], 3, 0.5) + line([[478, 900], [488, 940]], 2.6, 0.4) + line([[602, 900], [592, 940]], 2.6, 0.4);
  s += `<circle cx="540" cy="958" r="2.6" fill="${INK}" opacity=".55"/>`;
  // neck
  s += cel(`M${hx - 26},660 C${hx - 26},700 ${hx - 30},716 ${hx - 40},${732 - lift} L${hx + 40},${732 - lift} C${hx + 30},716 ${hx + 26},700 ${hx + 26},660 Z`, C.skin, C.skinSh, 7, 4.5);
  // sacred thread (janeu): his left shoulder -> his right hip
  s += line([[646, 758 - lift], [600, 840], [520, 930], [452, 996]], 4, 1, C.thread);
  // quiver strap: his right shoulder -> his left hip
  s += `<path d="${smooth([[424, 752 - lift], [500, 830], [590, 920], [646, 990]], false)}" fill="none" stroke="${INK}" stroke-width="22" stroke-linecap="round"/>`;
  s += `<path d="${smooth([[424, 752 - lift], [500, 830], [590, 920], [646, 990]], false)}" fill="none" stroke="${C.strap}" stroke-width="15" stroke-linecap="round"/>`;
  s += `<circle cx="500" cy="830" r="9" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`;
  // uttariya over his left shoulder (viewer-right), falling down the front
  const ut = smooth([[586, 734 - lift], [660, 744 - lift], [708, 772 - lift], [700, 808 - lift], [672, 800 - lift], [648, 850], [640, 930], [650, 1010], [668, 1076], [636, 1092], [616, 1010], [612, 920], [618, 836], [604, 778]]);
  s += cel(ut, C.utt, C.uttSh, 8);
  s += line([[628, 790], [624, 900], [632, 1010]], 3, 0.45) + line([[650, 770], [664, 778], [690, 786]], 3, 0.45) + line([[642, 870], [636, 960], [648, 1060]], 2.6, 0.35);
  s += line([[620, 1080], [636, 1092], [668, 1076]], 6, 1, C.border);
  // necklaces
  s += `<path d="M${hx - 42},${738 - lift} Q${hx},${812 - lift} ${hx + 42},${738 - lift}" fill="none" stroke="${INK}" stroke-width="10"/><path d="M${hx - 42},${738 - lift} Q${hx},${812 - lift} ${hx + 42},${738 - lift}" fill="none" stroke="${C.gold}" stroke-width="6"/>`;
  s += `<path d="M${hx - 12},${772 - lift} L${hx},${796 - lift} L${hx + 12},${772 - lift} Z" fill="${C.border}" stroke="${INK}" stroke-width="3"/>`;

  // ---- arms (continuous tapered limbs), armlets, bangles, hands ----
  const arm = (S, E, W) => {
    let o = cel(limb(S, E, W, 62, 44, 30), C.skin, C.skinSh, 8);
    const a1 = [lerp(S[0], E[0], 0.45), lerp(S[1], E[1], 0.45)], ua2 = Math.atan2(E[1] - S[1], E[0] - S[0]);
    const nx = -Math.sin(ua2), ny = Math.cos(ua2);
    o += `<path d="M${f(a1[0] - nx * 25)},${f(a1[1] - ny * 25)} L${f(a1[0] + nx * 25)},${f(a1[1] + ny * 25)}" stroke="${INK}" stroke-width="15" stroke-linecap="round"/><path d="M${f(a1[0] - nx * 24)},${f(a1[1] - ny * 24)} L${f(a1[0] + nx * 24)},${f(a1[1] + ny * 24)}" stroke="${C.gold}" stroke-width="9" stroke-linecap="round"/>`;
    const fa2 = Math.atan2(W[1] - E[1], W[0] - E[0]), b1 = [W[0] - Math.cos(fa2) * 4, W[1] - Math.sin(fa2) * 4], mx = -Math.sin(fa2), my = Math.cos(fa2);
    o += `<path d="M${f(b1[0] - mx * 17)},${f(b1[1] - my * 17)} L${f(b1[0] + mx * 17)},${f(b1[1] + my * 17)}" stroke="${INK}" stroke-width="12" stroke-linecap="round"/><path d="M${f(b1[0] - mx * 16)},${f(b1[1] - my * 16)} L${f(b1[0] + mx * 16)},${f(b1[1] + my * 16)}" stroke="${C.gold}" stroke-width="6" stroke-linecap="round"/>`;
    o += line([[E[0] - 5, E[1] - 3], [E[0] + 5, E[1] + 5]], 2.4, 0.4);
    return o;
  };
  const hsy = 1 - 0.45 * Math.sin(Math.PI * ka);
  const handL = hand(WL, angL, hsx, false, hsy), handR = hand(WR, angR, hsx, true, hsy);
  ARMS_FRONT = arm(SL, EL, WL) + arm(SR, ER, WR) + handL + handR;
  UPPER = '';

  // ---- head ----
  let h = '';
  // ears and kundal earrings
  [[-1], [1]].forEach(([sd]) => {
    h += cel(smooth([[hx + sd * 60, hy - 18], [hx + sd * 78, hy - 22], [hx + sd * 80, hy + 8], [hx + sd * 70, hy + 30], [hx + sd * 58, hy + 26]]), C.skin, C.skinSh, 4, 4);
    h += `<circle cx="${hx + sd * 72}" cy="${hy + 48}" r="13" fill="${C.gold}" stroke="${INK}" stroke-width="4"/><circle cx="${hx + sd * 72}" cy="${hy + 48}" r="5" fill="${C.border}"/>`;
    h += `<path d="M${hx + sd * 72},${hy + 30} L${hx + sd * 72},${hy + 36}" stroke="${C.gold}" stroke-width="4"/>`;
  });
  const face = smooth([[hx - 64, hy - 40], [hx - 62, hy + 10], [hx - 50, hy + 50], [hx - 26, hy + 76], [hx, hy + 82], [hx + 26, hy + 76], [hx + 50, hy + 50], [hx + 62, hy + 10], [hx + 64, hy - 40], [hx + 40, hy - 78], [hx, hy - 86], [hx - 40, hy - 78]]);
  h += cel(face, C.skin, C.skinSh, 10);
  // hair: front hairline with a soft wave, and the topknot with a gold band
  h += `<path d="${smooth([[hx - 68, hy - 30], [hx - 60, hy - 70], [hx - 30, hy - 92], [hx + 30, hy - 92], [hx + 60, hy - 70], [hx + 68, hy - 30], [hx + 52, hy - 52], [hx + 24, hy - 62], [hx, hy - 56], [hx - 24, hy - 62], [hx - 52, hy - 52]])}" fill="${C.hair}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>`;
  h += line([[hx - 40, hy - 78], [hx - 18, hy - 66]], 3, 0.6, C.hairLt) + line([[hx + 40, hy - 78], [hx + 18, hy - 66]], 3, 0.6, C.hairLt);
  h += `<ellipse cx="${hx}" cy="${hy - 120}" rx="40" ry="34" fill="${C.hair}" stroke="${INK}" stroke-width="5"/>`;
  h += line([[hx - 24, hy - 132], [hx, hy - 146], [hx + 22, hy - 134]], 3, 0.6, C.hairLt);
  h += `<path d="M${hx - 36},${hy - 98} Q${hx},${hy - 84} ${hx + 36},${hy - 98} L${hx + 34},${hy - 86} Q${hx},${hy - 72} ${hx - 34},${hy - 86} Z" fill="${C.gold}" stroke="${INK}" stroke-width="3.5"/>`;
  // tilak: white U (urdhva pundra) with a red centre line
  h += `<path d="M${hx - 9},${hy - 54} L${hx - 7},${hy - 26} Q${hx},${hy - 18} ${hx + 7},${hy - 26} L${hx + 9},${hy - 54}" fill="none" stroke="${C.tilakW}" stroke-width="4.5" stroke-linecap="round"/>`;
  h += `<path d="M${hx},${hy - 52} L${hx},${hy - 28}" stroke="${C.tilakR}" stroke-width="4" stroke-linecap="round"/>`;
  // brows (calm, slightly arched)
  h += line([[hx - 50, hy - 20], [hx - 34, hy - 30], [hx - 15, hy - 26]], 3.8, 0.9) + line([[hx + 50, hy - 20], [hx + 34, hy - 30], [hx + 15, hy - 26]], 3.8, 0.9);
  // lotus eyes: almond shape, upper lid line thick, lower lid soft; eyelids close with `eye`
  [[-1], [1]].forEach(([sd]) => {
    const ex = hx + sd * 30, ey = hy - 2, w = 22, hgt = 14 * eye + 0.5;
    const al = `M${ex - w},${ey} Q${ex - 6},${ey - hgt * 1.25} ${ex + w},${ey - 3} Q${ex + 4},${ey + hgt * 0.9} ${ex - w},${ey} Z`;
    const id = 'ey' + sd + (UID++);
    if (eye > 0.08) {
      h += `<clipPath id="${id}"><path d="${al}"/></clipPath><path d="${al}" fill="${C.eyeW}"/><g clip-path="url(#${id})"><circle cx="${ex + lookX * 6}" cy="${ey}" r="9.5" fill="${C.iris}"/><circle cx="${ex + lookX * 6 + 3}" cy="${ey - 3}" r="2.6" fill="#fff"/></g>`;
    }
    if (eye <= 0.08) h += `<path d="M${ex - w},${ey - 1} Q${ex},${ey + 9} ${ex + w},${ey - 1}" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`;
    else h += `<path d="M${ex - w - 3},${ey + 1} Q${ex - 6},${ey - hgt * 1.25 - 1} ${ex + w + 4},${ey - 4}" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`;
    if (eye > 0.08) h += `<path d="M${ex - w + 4},${ey + 2} Q${ex + 4},${ey + hgt * 0.9 + 1} ${ex + w},${ey - 2}" fill="none" stroke="${INK}" stroke-width="2.4" opacity=".6"/>`;
    // long outer lid line (lotus-eye tail)
    h += line([[ex + sd * (w - 2) + (sd < 0 ? -2 : 2), ey - 2 - (sd < 0 ? 0 : 1)], [ex + sd * (w + 8), ey - 6]], 3, 0.8);
  });
  // nose and calm mouth
  h += line([[hx + 2, hy + 4], [hx - 2, hy + 26], [hx - 8, hy + 34]], 3, 0.6) + `<path d="M${hx - 9},${hy + 36} q9,5 18,0" fill="none" stroke="${INK}" stroke-width="2.6" opacity=".6"/>`;
  h += `<path d="M${hx - 16},${hy + 50} Q${hx},${hy + 58} ${hx + 16},${hy + 50}" fill="none" stroke="${INK}" stroke-width="3.6" stroke-linecap="round"/>`;
  h += `<path d="M${hx - 9},${hy + 58} Q${hx},${hy + 64} ${hx + 9},${hy + 58}" fill="none" stroke="${C.lip}" stroke-width="3" stroke-linecap="round" opacity=".9"/>`;
  s += `<g transform="rotate(${f(hTilt)} ${hx} ${hy + 70})">${h}</g>` + ARMS_FRONT;
  // in anjali the joined hands sit in front of everything: draw them last
  return s.replace('%%UPPER%%', UPPER);
}
module.exports = { build, C, ease };
