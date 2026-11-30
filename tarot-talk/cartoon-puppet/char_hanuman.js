// Hanuman ji (Gate 2 options, v2 after the art review). Own heroic body, sharing only the approved Shani head
// construction (eyes, lids, brows) so both read as one cast. Never comic, eyes open and steady, never into the lens.
// Iconography: Hanuman Chalisa "Kanchan baran biraj subesa, kanan kundal kunchit kesa" (golden/sindoor colour,
// fine dress, kundal earrings, curly hair) and "Haath bajra aur dhvaja biraje, kandhe moonj janeu saaje"
// (gada in hand, moonj janeu on the shoulder). Sindoor-coated form: popular temple tradition.
const E = require('./engine'), S = require('./char_shani');
const { WT, catmull, mirror, ink, inkLoop, fill, part, tube, arm, clipped } = E;

const LOOKS = {
  sindoor: { label: 'A · Sindoori, gada on shoulder', skin: '#e0592b', skinSh: '#b03c18', skinLine: '#5e1c08', fur: '#9c3412', furHi: '#c85a2e',
    muzzle: '#f4c9a0', muzzleSh: '#dc9c70', dhoti: '#f3b324', dhotiSh: '#c98314', border: '#d22f48', crown: '#f3c33a', crownSh: '#c98a17', gem: '#2f9e6b', pose: 'shoulder' },
  kanchan: { label: 'B · Kanchan baran, red dhoti', skin: '#e8a640', skinSh: '#b8741f', skinLine: '#5e360a', fur: '#8a4e16', furHi: '#b8762e',
    muzzle: '#fbe6c4', muzzleSh: '#e2bd88', dhoti: '#c8281c', dhotiSh: '#8e1a10', border: '#f3c33a', crown: '#f3c33a', crownSh: '#c98a17', gem: '#d22f48', pose: 'shoulder' },
  bhakt: { label: 'C · Sindoori, Ram-bhakt (folded hands)', skin: '#e0592b', skinSh: '#b03c18', skinLine: '#5e1c08', fur: '#9c3412', furHi: '#c85a2e',
    muzzle: '#f4c9a0', muzzleSh: '#dc9c70', dhoti: '#f07d1a', dhotiSh: '#c05a0c', border: '#f3c33a', crown: '#f3c33a', crownSh: '#c98a17', gem: '#d22f48', pose: 'namaste' },
};

function tail(L, t = 0) { // from behind the left hip, behind his own leg, rising in a soft upward curl
  const sw = Math.sin(t * 1.2) * 10;
  const P = [[470, 1330], [330, 1470], [236, 1420], [204, 1270], [214, 1120], [250, 1010 + sw * 0.4], [304, 970 + sw], [336, 1000 + sw], [318, 1036 + sw], [292, 1020 + sw]];
  const pts = catmull(P, 6, false).filter((_, i) => i % 2 === 0);
  return tube(pts, pts.map((_, i, a) => 30 - 22 * i / (a.length - 1)), { col: L.skin, sh: L.skinSh });
}
function legs(L) { // strong calves below a knee-length dhoti; feet turned outward (three-quarter)
  let o = '';
  for (const s of [-1, 1]) {
    const x = 540 + s * 110;
    o += tube([[x, 1440], [x + s * 14, 1540], [x + s * 6, 1620], [x + s * 2, 1690]], [50, 60, 42, 34], { col: L.skin, sh: L.skinSh });
    const ft = catmull([[x - s * 34, 1694], [x + s * 26, 1680], [x + s * 70, 1700], [x + s * 104, 1718], [x + s * 106, 1738], [x - s * 40, 1738]], 6, true);
    o += part(ft, L.skin, { sh: L.skinSh, shPts: [[x, 1724], [x + s * 120, 1724], [x + s * 120, 1744], [x, 1744]], w: WT.mid });
    for (const k of [0, 1, 2]) o += ink([[x + s * (76 + k * 10), 1716 + k * 3], [x + s * (78 + k * 10), 1734]], 3, { color: L.skinLine, taper: [0.2, 0.2] });
    o += `<ellipse cx="${x}" cy="1640" rx="44" ry="10" fill="${L.crown}" stroke="${E.INK}" stroke-width="3"/>`;
  }
  return `<ellipse cx="540" cy="1740" rx="300" ry="30" fill="#000" opacity="0.35"/>` + o;
}
function dhoti(L) { // knee length with a kachha tuck between the legs and a border
  const D = catmull([[330, 1190], [540, 1178], [750, 1190], [772, 1340], [756, 1460], [600, 1476], [540, 1420], [480, 1476], [324, 1460], [308, 1340]], 8, true);
  let o = part(D, L.dhoti, { sh: L.dhotiSh, shPts: [[560, 1190], [820, 1190], [820, 1490], [560, 1490]], w: WT.sil });
  o += ink(catmull([[318, 1456], [480, 1470]], 4, false), 9, { color: L.border, taper: [0.05, 0.05] }) + ink(catmull([[600, 1470], [770, 1456]], 4, false), 9, { color: L.border, taper: [0.05, 0.05] });
  for (const f of [[[460, 1200], [420, 1440]], [[620, 1200], [660, 1440]]]) o += ink(catmull(f, 4, false), WT.fine * 1.6, { color: L.dhotiSh, taper: [0.3, 0.3] });
  const kach = catmull([[510, 1206], [570, 1206], [566, 1400], [540, 1426], [514, 1400]], 6, true); // kachha tuck: pleated front fall
  o += part(kach, L.dhoti, { sh: L.dhotiSh, shPts: [[540, 1200], [580, 1200], [580, 1430], [540, 1430]], w: WT.mid });
  for (const x of [526, 540, 554]) o += ink([[x, 1214], [x, 1400]], 3, { color: L.dhotiSh, taper: [0.2, 0.2] });
  const wb = catmull([[326, 1172], [540, 1156], [754, 1172], [754, 1214], [540, 1198], [326, 1214]], 6, true);
  o += ink(catmull([[330, 1196], [540, 1180], [750, 1196]], 6, false), 4, { color: L.border, taper: [0.05, 0.05] });
  return o + part(wb, L.crown, { sh: L.crownSh, shPts: [[540, 1160], [780, 1160], [780, 1220], [540, 1220]], w: WT.mid });
}
function torso(L) { // broad heroic chest, big deltoids, hard shade for the pecs and abdomen
  const sh = catmull([[470, 880], [360, 890], [290, 930], [262, 1000], [290, 1080], [330, 1150], [340, 1210], [740, 1210], [750, 1150], [790, 1080], [818, 1000], [790, 930], [720, 890], [610, 880]], 10, true);
  let o = fill(sh, L.skin) + clipped(sh, fill(catmull([[690, 960], [830, 960], [830, 1220], [700, 1220]], 6, true), L.skinSh));
  o += inkLoop(sh, WT.sil);
  for (const s of [-1, 1]) o += ink(catmull([[540, 960], [540 + s * 90, 1040], [540 + s * 190, 1010]], 6, false), WT.fine * 1.8, { color: L.skinLine, taper: [0.3, 0.4] });
  o += ink(catmull([[540, 1050], [540, 1170]], 4, false), WT.fine * 1.4, { color: L.skinLine, taper: [0.3, 0.3] });
  for (const y of [1100, 1150]) o += ink(catmull([[490, y], [540, y + 6], [590, y]], 4, false), WT.fine * 1.2, { color: L.skinLine, taper: [0.4, 0.4] });
  const jn = catmull([[690, 896], [590, 1010], [460, 1120], [356, 1200]], 8, false); // moonj janeu
  o += ink(jn, 12, { color: E.INK, taper: [0.02, 0.02], amp: 0.1 }) + ink(jn, 7, { color: '#f6e7b8', taper: [0.02, 0.02], amp: 0.1 });
  const collar = catmull([[440, 892], [500, 960], [540, 972], [580, 960], [640, 892], [616, 884], [540, 940], [464, 884]], 6, true);
  o += part(collar, L.crown, { sh: L.crownSh, shPts: [[540, 920], [660, 880], [660, 980], [540, 980]], w: WT.mid });
  return o;
}
function garland() { let o = ''; for (let i = 0; i <= 18; i++) { const a = Math.PI * (0.14 + 0.72 * i / 18), x = 540 - Math.cos(a) * 170, y = 905 + Math.sin(a) * 200;
  o += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="19" fill="${i % 2 ? '#f39a2b' : '#f7c531'}" stroke="${E.INK}" stroke-width="${WT.fine + 0.6}"/>`; } return o; }
function gada(L, base, top, t = 0, glow = 0) { // smooth round head with bands, short thick handle
  const [bx, by] = base, [tx, ty] = top, a = Math.atan2(ty - by, tx - bx), len = Math.hypot(tx - bx, ty - by);
  const P = q => [bx + Math.cos(a) * q[0] - Math.sin(a) * q[1], by + Math.sin(a) * q[0] + Math.cos(a) * q[1]];
  const hc = P([len, 0]), r = 92;
  let o = glow ? `<circle cx="${hc[0]}" cy="${hc[1]}" r="140" fill="url(#shaniHalo)" opacity="${0.6 * glow}"/>` : '';
  o += part(catmull([[-30, -16], [len - 60, -13], [len - 60, 13], [-30, 16]].map(P), 2, true), L.crownSh, { w: WT.mid });
  o += part(catmull([[-44, -20], [-24, -20], [-24, 20], [-44, 20]].map(P), 2, true), L.crown, { w: WT.mid });
  o += `<circle cx="${hc[0].toFixed(1)}" cy="${hc[1].toFixed(1)}" r="${r}" fill="${L.crown}" stroke="${E.INK}" stroke-width="${WT.sil}"/>`;
  for (const k of [-0.45, 0, 0.45]) { const c = P([len + k * r, 0]); o += `<ellipse cx="${c[0].toFixed(1)}" cy="${c[1].toFixed(1)}" rx="${(r * Math.sqrt(1 - k * k) * 0.22).toFixed(1)}" ry="${(r * Math.sqrt(1 - k * k)).toFixed(1)}" transform="rotate(${(a * 180 / Math.PI).toFixed(1)} ${c[0].toFixed(1)} ${c[1].toFixed(1)})" fill="none" stroke="#7a4f0c" stroke-width="4"/>`; }
  const tip = P([len + r + 18, 0]); o += `<circle cx="${tip[0].toFixed(1)}" cy="${tip[1].toFixed(1)}" r="14" fill="${L.crown}" stroke="${E.INK}" stroke-width="${WT.mid}"/>`;
  o += `<circle cx="${(hc[0] - r * 0.35).toFixed(1)}" cy="${(hc[1] - r * 0.4).toFixed(1)}" r="${r * 0.18}" fill="#fff4c0" opacity="0.8"/>`;
  return o;
}
function faceOver(L, p) { // curly hair, round ears, kundal, firm muzzle, calm mouth, own kireeta crown, sindoor tilak
  const g = [];
  for (const s of [-1, 1]) for (const [x, y, r] of [[200, -150, 34], [224, -90, 32], [236, -26, 30], [232, 36, 28], [214, 92, 26]])
    g.push(`<circle cx="${s * x}" cy="${y}" r="${r}" fill="${L.fur}" stroke="${E.INK}" stroke-width="${WT.mid}"/>` + ink(catmull([[s * (x - r * 0.5), y], [s * x, y - r * 0.4], [s * (x + r * 0.4), y + r * 0.1]], 4, false), 3, { color: L.furHi }));
  for (const s of [-1, 1]) { const ear = catmull([[s * 206, -40], [s * 268, -64], [s * 292, 4], [s * 266, 66], [s * 212, 66]], 8, true);
    g.push(part(ear, L.skin, { sh: L.skinSh, shPts: [[s * 240, -40], [s * 300, -40], [s * 300, 70], [s * 240, 70]], w: WT.mid }) + fill(catmull([[s * 222, -22], [s * 256, -34], [s * 268, 10], [s * 250, 44], [s * 222, 42]], 6, true), L.muzzle));
    g.push(`<circle cx="${s * 262}" cy="118" r="30" fill="none" stroke="${L.crown}" stroke-width="12"/><circle cx="${s * 262}" cy="118" r="30" fill="none" stroke="${E.INK}" stroke-width="2.5"/><circle cx="${s * 262}" cy="148" r="9" fill="${L.gem}" stroke="${E.INK}" stroke-width="2"/>`); }
  const mz = catmull(mirror([[0, 40], [64, 44], [122, 76], [140, 128], [118, 184], [56, 212], [0, 216]]), 10, true);
  g.push(part(mz, L.muzzle, { sh: L.muzzleSh, shPts: [[40, 150], [160, 120], [160, 230], [40, 230]], w: WT.sil * 0.8 }));
  g.push(part(catmull([[-28, 72], [28, 72], [20, 96], [0, 104], [-20, 96]], 6, true), L.skinLine, { w: WT.fine }));
  g.push(ink(catmull([[0, 104], [0, 130]], 3, false), WT.fine * 1.4, { color: L.skinLine }));
  g.push(ink(catmull([[-64, 150], [0, 156], [64, 150]], 6, false), WT.mid, { taper: [0.3, 0.3] }));
  g.push(ink(catmull([[-26, 190], [0, 196], [26, 190]], 5, false), WT.fine * 1.2, { color: L.muzzleSh }));
  const cr = catmull(mirror([[0, -560], [30, -520], [44, -460], [96, -430], [120, -380], [150, -330], [210, -300], [180, -250], [196, -170], [0, -200]]), 6, true);
  g.push(part(cr, L.crown, { sh: L.crownSh, shPts: [[40, -580], [220, -380], [220, -160], [60, -200]], w: WT.sil }));
  g.push(clipped(cr, ink(catmull([[-200, -240], [0, -272], [200, -240]], 6, false), 3.2, { color: '#7a4f0c' }) + ink(catmull([[-130, -330], [0, -360], [130, -330]], 6, false), 3.2, { color: '#7a4f0c' })));
  g.push(part(catmull([[-196, -170], [0, -214], [196, -170], [186, -130], [0, -176], [-186, -130]], 8, true), L.crownSh, { w: WT.mid }));
  g.push(`<circle cx="0" cy="-300" r="26" fill="${L.gem}" stroke="${E.INK}" stroke-width="${WT.mid}"/><circle cx="-8" cy="-308" r="7" fill="#fff" opacity="0.7"/>`);
  g.push(part(catmull([[0, -600], [16, -566], [0, -548], [-16, -566]], 4, true), L.crown, { w: WT.mid }));
  g.push(fill(catmull([[-64, -156], [64, -156], [64, -102], [-64, -102]], 2, true), L.skin));
  g.push(ink(catmull([[-22, -166], [-14, -112], [0, -104], [14, -112], [22, -166]], 6, false), 11, { color: '#ffe3a8', prof: () => 0.9, taper: [0.05, 0.05] }));
  g.push(ink(catmull([[0, -160], [0, -116]], 4, false), 10, { color: '#e0281a', prof: () => 0.95, taper: [0.05, 0.2] }));
  return `<g transform="translate(${p.head[0]} ${p.head[1]}) rotate(${p.tilt || 0})">${g.join('')}</g>`;
}
function draw(p) {
  const L = LOOKS[p.look || 'sindoor'], t = p.t || 0;
  const q = { head: [540, 600], eyeMood: 'calm', lid: p.lid ?? 0.28, lookX: p.lookX ?? 30, lookY: 8, noHair: true, noCrown: true, ...p };
  const sk = { skin: L.skin, skinSh: L.skinSh, gold: L.crown, line: L.skinLine };
  const pose = p.pose || L.pose;
  const save = { skin: S.C.skin, skinSh: S.C.skinSh, skinLine: S.C.skinLine };
  Object.assign(S.C, { skin: L.skin, skinSh: L.skinSh, skinLine: L.skinLine });
  let headSvg; try { headSvg = S.head(q); } finally { Object.assign(S.C, save); }
  const A = (Sp, Ep, Wp, hp, o) => arm(Sp, Ep, Wp, { r: [56, 46, 36], handPose: hp, handAng: 0, hs: 1.0, handScale: 1.0, ...sk, outward: o });
  let armsBack, armsFront, prop;
  if (pose === 'namaste') {
    armsBack = tube([[330, 940], [372, 1124], [504, 1086]], [56, 46, 36], { col: L.skin, sh: L.skinSh, capStart: true });
    const palms = catmull([[540, 930], [574, 990], [580, 1070], [540, 1100], [500, 1070], [506, 990]], 8, true); // anjali: palms pressed together, fingers up
    armsFront = tube([[750, 940], [708, 1124], [576, 1086]], [56, 46, 36], { col: L.skin, sh: L.skinSh, capStart: true }) +
      part(palms, L.skin, { sh: L.skinSh, shPts: [[540, 920], [590, 920], [590, 1110], [540, 1110]], w: WT.mid }) + ink([[540, 944], [540, 1092]], 3, { color: L.skinLine }) +
      `<rect x="${492}" y="1078" width="${96}" height="16" rx="8" fill="${L.crown}" stroke="${E.INK}" stroke-width="3"/>`;
    prop = gada(L, [880, 1500], [880, 1060], t, 1);
  } else {
    armsBack = A([330, 940], [262, 1100], [292, 1250], 'fist', -1);
    prop = gada(L, [720, 1150], [880, 830], t, 0);
    armsFront = arm([750, 940], [850, 1110], [734, 1130], { r: [56, 46, 38], handPose: 'fist', handAng: 0, hs: 1.35, handScale: 1.35, ...sk, outward: 1 });
  }
  return `<circle cx="540" cy="440" r="330" fill="url(#shaniHalo)" opacity="0.5"/><circle cx="540" cy="440" r="300" fill="none" stroke="${L.crown}" stroke-width="12"/>` +
    tail(L, t) + legs(L) + dhoti(L) + armsBack + torso(L) + garland() + headSvg + faceOver(L, q) + prop + armsFront;
}
module.exports = { LOOKS, draw };
