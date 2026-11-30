// Heroic (non-chibi) cinematic cast for the event reels: adult proportions (head about 1/7.5 of the height),
// broad shoulders, steady eyes. One geometry, three render styles for the Gate 2 look options:
//   ink   - Indian comic ink (clean outlines, flat fill, one hard shade)
//   flat  - silkscreen poster (no outlines, two flat tones, matches the poster plates)
//   rim   - cinematic rim-lit (dark figure, warm rim light, face softly lit)
// Characters: shani (scripture: blue-black like kajal, crown, trishul, crow vahana, black robes) and
// hanuman (Chalisa: sindoor/golden colour, kundal, curly hair, gada, moonj janeu; vanara face).
const E = require('./engine');
const { WT, catmull, mirror, ink, fill, clipped, part, tube } = E;

const PAL = {
  shani: { skin: '#2c4a8a', skinSh: '#1b2f5e', line: '#0f1a38', cloth: '#16161e', clothSh: '#0a0a10', trim: '#e9b934', trimSh: '#a8780f', gem: '#2f6bff', hair: '#0d0d14' },
  hanuman: { skin: '#d9542a', skinSh: '#9e3414', line: '#4a1606', cloth: '#f2b12a', clothSh: '#c07f10', trim: '#e9b934', trimSh: '#a8780f', gem: '#2f9e6b', hair: '#7a2a0e', muzzle: '#f1c49a', muzzleSh: '#d39468' },
};

// ---------- geometry: returns a list of parts {pts, col, sh, shPts} plus face feature strings ----------
function body(who, o = {}) {
  const P = PAL[who], H = who === 'hanuman', parts = [], top = [], back = [];
  const sw = H ? 205 : 178, ww = H ? 118 : 112; // shoulder and waist half widths
  const add = (pts, col, sh, shPts, layer = parts) => layer.push({ pts, col, sh, shPts });
  // tail (behind)
  if (H) { const tp = catmull([[470, 1000], [340, 1180], [250, 1120], [222, 960], [250, 820], [300, 760], [338, 790], [318, 830]], 6, false).filter((_, i) => i % 2 === 0);
    back.push({ tube: tp, radii: tp.map((_, i, a) => 22 - 14 * i / (a.length - 1)), col: P.skin, sh: P.skinSh }); }
  // legs and feet (three-quarter, turned outward)
  for (const s of [-1, 1]) {
    const x = 540 + s * (H ? 70 : 60);
    if (H) back.push({ tube: [[x, 1180], [x + s * 18, 1330], [x + s * 10, 1500], [x + s * 4, 1700]], radii: [60, 60, 46, 30], col: P.skin, sh: P.skinSh });
    const ft = catmull([[x - s * 26, 1700], [x + s * 20, 1690], [x + s * 70, 1712], [x + s * 84, 1736], [x - s * 30, 1738]], 6, true);
    add(ft, P.skin, P.skinSh, [[x, 1722], [x + s * 100, 1722], [x + s * 100, 1742], [x, 1742]]);
  }
  // lower garment
  if (H) {
    add(catmull([[540 - ww - 10, 880], [540, 870], [540 + ww + 10, 880], [540 + ww + 40, 1060], [540 + ww + 20, 1200], [570, 1210], [540, 1120], [510, 1210], [540 - ww - 20, 1200], [540 - ww - 40, 1060]], 8, true), P.cloth, P.clothSh, [[560, 870], [720, 870], [720, 1220], [560, 1220]]);
    add(catmull([[514, 892], [566, 892], [562, 1110], [540, 1134], [518, 1110]], 6, true), P.cloth, P.clothSh, [[540, 890], [570, 890], [570, 1140], [540, 1140]]);
  } else {
    add(catmull([[540 - ww - 10, 880], [540, 870], [540 + ww + 10, 880], [540 + ww + 70, 1300], [540 + ww + 96, 1690], [540, 1700], [540 - ww - 96, 1690], [540 - ww - 70, 1300]], 8, true), P.cloth, P.clothSh, [[570, 870], [800, 870], [800, 1710], [570, 1710]]);
  }
  add(catmull([[540 - ww - 12, 868], [540, 856], [540 + ww + 12, 868], [540 + ww + 12, 900], [540, 888], [540 - ww - 12, 900]], 6, true), P.trim, P.trimSh, [[540, 850], [700, 850], [700, 910], [540, 910]]);
  // torso: broad shoulders tapering to the waist
  const torso = catmull([[540, 548], [540 + sw * 0.55, 556], [540 + sw, 600], [540 + sw - 10, 660], [540 + ww + 30, 760], [540 + ww, 870], [540 - ww, 870], [540 - ww - 30, 760], [540 - sw + 10, 660], [540 - sw, 600], [540 - sw * 0.55, 556]], 10, true);
  add(torso, P.skin, P.skinSh, [[600, 540], [800, 560], [800, 880], [600, 880]]);
  // neck
  add(catmull([[514, 470], [566, 470], [572, 560], [508, 560]], 4, true), P.skin, P.skinSh, [[548, 470], [580, 470], [580, 560], [548, 560]]);
  if (!H) { // Shani: black uttariya across the chest
    add(catmull([[540 + sw * 0.6, 560], [540 + sw * 0.9, 590], [540 - ww, 860], [540 - ww - 40, 840]], 6, true), P.cloth, P.clothSh, [[540, 560], [740, 560], [540, 860], [500, 860]]);
  }
  add(catmull([[460, 560], [510, 616], [540, 626], [570, 616], [620, 560], [600, 552], [540, 600], [480, 552]], 6, true), P.trim, P.trimSh, [[540, 580], [640, 550], [640, 640], [540, 640]]); // collar
  // arms (front): tubes via engine
  const arms = [];
  const AL = o.armL || { S: [540 - sw + 22, 610], E: [540 - sw - 22, 790], W: [540 - sw + 4, 950] };
  const AR = o.armR || { S: [540 + sw - 22, 610], E: [540 + sw + 22, 790], W: [540 + sw - 4, 950] };
  for (const [A, s] of [[AL, -1], [AR, 1]]) {
    arms.push({ tube: [A.S, A.E, A.W], radii: H ? [46, 38, 28] : [40, 33, 25], col: P.skin, sh: P.skinSh });
    const [wx, wy] = A.W, a = Math.atan2(A.W[1] - A.E[1], A.W[0] - A.E[0]);
    const R = q => [wx + Math.cos(a) * q[0] - Math.sin(a) * q[1], wy + Math.sin(a) * q[0] + Math.cos(a) * q[1]];
    const hand = A.fist ? catmull([[-6, -30], [40, -34], [62, -10], [62, 20], [36, 34], [-6, 30]].map(R), 6, true)
      : catmull([[-6, -26], [56, -24], [84, -10], [86, 10], [56, 24], [-6, 26]].map(R), 6, true); // flat cartoon hand, fingers together
    arms.push({ pts: hand, col: P.skin, sh: P.skinSh, shPts: [[0, 0], [90, 0], [90, 30], [0, 30]].map(R) });
    arms.push({ pts: catmull([[-14, -30], [6, -30], [6, 30], [-14, 30]].map(R), 3, true), col: P.trim, sh: P.trimSh, shPts: [[-4, -30], [6, -30], [6, 30], [-4, 30]].map(R) }); // kada
    if (A.fist) arms.push({ line: [R([30, -26]), R([30, 28])], col: P.line }, { line: [R([46, -22]), R([46, 26])], col: P.line });
  }
  // head
  const hx = 540, hy = 380;
  const face = catmull(mirror([[0, -110], [62, -100], [86, -40], [84, 30], [62, 88], [26, 112], [0, 116]]).map(([x, y]) => [hx + x, hy + y]), 10, true);
  if (!H) top.push({ pts: catmull(mirror([[0, -140], [104, -110], [124, 0], [132, 110], [150, 200], [80, 190]]).map(([x, y]) => [hx + x, hy + y]), 8, true), col: P.hair, sh: P.hair, shPts: [], back: 1 }); // long hair behind
  if (H) for (const s of [-1, 1]) top.push({ pts: catmull([[s * 78, -40], [s * 124, -60], [s * 138, 0], [s * 118, 52], [s * 80, 46]].map(([x, y]) => [hx + x, hy + y]), 8, true), col: P.skin, sh: P.skinSh, shPts: [[s * 110, -60], [s * 140, -60], [s * 140, 60], [s * 110, 60]].map(([x, y]) => [hx + x, hy + y]), back: 1 }); // ears
  top.push({ pts: face, col: P.skin, sh: P.skinSh, shPts: [[30, -120], [100, -120], [100, 120], [20, 120]].map(([x, y]) => [hx + x, hy + y]) });
  if (H) top.push({ pts: catmull(mirror([[0, 14], [40, 16], [70, 40], [72, 80], [46, 110], [0, 120]]).map(([x, y]) => [hx + x, hy + y]), 8, true), col: P.muzzle, sh: P.muzzleSh, shPts: [[20, 60], [80, 60], [80, 120], [20, 120]].map(([x, y]) => [hx + x, hy + y]) });
  // crown (kireeta), tall and slender
  const cr = catmull(mirror([[0, -260], [16, -236], [26, -190], [60, -170], [78, -130], [96, -100], [90, -78], [0, -92]]).map(([x, y]) => [hx + x, hy + y]), 6, true);
  top.push({ pts: cr, col: P.trim, sh: P.trimSh, shPts: [[20, -270], [110, -150], [110, -70], [30, -90]].map(([x, y]) => [hx + x, hy + y]) });
  top.push({ pts: catmull(mirror([[0, -96], [92, -80], [94, -62], [0, -76]]).map(([x, y]) => [hx + x, hy + y]), 4, true), col: P.trimSh, sh: P.trimSh, shPts: [] });
  // face features (always inked, scaled small and steady)
  const F = [], L = (pts, w, col = P.line) => F.push(ink(pts.map(([x, y]) => [hx + x, hy + y]), w, { color: col, taper: [0.25, 0.3], amp: 0.3 }));
  const look = o.lookX ?? 6;
  for (const s of [-1, 1]) {
    const ex = s * 34, ey = -6;
    F.push(`<path d="M${hx + ex - 24} ${hy + ey} Q${hx + ex} ${hy + ey - 17} ${hx + ex + 24} ${hy + ey} Q${hx + ex} ${hy + ey + 11} ${hx + ex - 24} ${hy + ey}Z" fill="#f4efe4"/>`);
    F.push(`<circle cx="${hx + ex + look}" cy="${hy + ey - 1}" r="9" fill="#2a1406"/><circle cx="${hx + ex + look + 2}" cy="${hy + ey - 3}" r="2" fill="#fff"/>`);
    L([[ex - 26, ey - 1], [ex, ey - 15], [ex + 26, ey - 2]], 6); // upper lid line
    L([[ex - s * 24, ey - 26], [ex + s * 2, ey - 30], [ex + s * 24, ey - 25]], 7, H ? '#2a0e04' : '#0a0a12'); // level brows
  }
  if (H) { L([[-14, 32], [0, 40], [14, 32]], 6); L([[-34, 76], [0, 82], [34, 76]], 4.5); }
  else { L([[0, -2], [-6, 36], [4, 42]], 3.5); F.push(ink([[-40, 60], [-14, 58], [0, 62], [14, 58], [40, 60]].map(([x, y]) => [hx + x, hy + y]), 9, { color: '#0a0a12', taper: [0.4, 0.4], amp: 0.2 })); L([[-16, 80], [0, 82], [16, 80]], 3.5); }
  // tilak
  if (H) F.push(ink([[-12, -70], [-8, -42], [0, -38], [8, -42], [12, -70]].map(([x, y]) => [hx + x, hy + y]), 6, { color: '#ffe3a8', taper: [0.05, 0.05], prof: () => 0.9 }) + ink([[0, -66], [0, -44]].map(([x, y]) => [hx + x, hy + y]), 5, { color: '#e0281a', taper: [0.05, 0.1], prof: () => 0.9 }));
  else for (const y of [-64, -56, -48]) F.push(ink([[-26, y], [0, y - 2], [26, y]].map(([x, y2]) => [hx + x, hy + y2]), 3.5, { color: '#d9d4c8', taper: [0.3, 0.3], amp: 0.2 }));
  // jewellery: kundal, janeu (Hanuman), pendant
  const J = [];
  for (const s of [-1, 1]) J.push(`<circle cx="${hx + s * (H ? 122 : 88)}" cy="${hy + 64}" r="${H ? 16 : 11}" fill="none" stroke="${P.trim}" stroke-width="6"/>`);
  if (H) { const jn = catmull([[640, 572], [590, 660], [500, 780], [440, 868]], 8, false); J.push(ink(jn, 9, { color: E.INK, taper: [0.02, 0.02], amp: 0.1 }) + ink(jn, 5, { color: '#f6e7b8', taper: [0.02, 0.02], amp: 0.1 })); }
  J.push(`<circle cx="540" cy="${hy + 250}" r="12" fill="${P.gem}" stroke="${E.INK}" stroke-width="2.5"/><circle cx="540" cy="${hy - 132}" r="11" fill="${P.gem}" stroke="${E.INK}" stroke-width="2.5"/>`);
  return { back, parts, arms, top, F, J, P };
}

// ---------- props ----------
function trishul(x = 790, base = 1720, topY = 180) {
  let o = `<rect x="${x - 7}" y="${topY + 140}" width="14" height="${base - topY - 140}" fill="#6e4a1e" stroke="${E.INK}" stroke-width="2.5"/>`;
  const head = catmull([[x - 70, topY + 40], [x - 64, topY + 120], [x - 10, topY + 150], [x, topY], [x + 10, topY + 150], [x + 64, topY + 120], [x + 70, topY + 40], [x + 40, topY + 110], [x, topY + 130], [x - 40, topY + 110]], 4, true);
  return o + `<path d="${E.poly(head)}Z" fill="#c9ccd6" stroke="${E.INK}" stroke-width="3"/>` + `<rect x="${x - 26}" y="${topY + 140}" width="52" height="16" rx="6" fill="#e9b934" stroke="${E.INK}" stroke-width="2.5"/>`;
}
function gada(base, tip) {
  const a = Math.atan2(tip[1] - base[1], tip[0] - base[0]), len = Math.hypot(tip[0] - base[0], tip[1] - base[1]);
  const P = q => [base[0] + Math.cos(a) * q[0] - Math.sin(a) * q[1], base[1] + Math.sin(a) * q[0] + Math.cos(a) * q[1]];
  const c = P([len, 0]), r = 64;
  return `<path d="${E.poly([P([-20, -10]), P([len - 40, -9]), P([len - 40, 9]), P([-20, 10])])}Z" fill="#b98318" stroke="${E.INK}" stroke-width="2.5"/>` +
    `<circle cx="${c[0]}" cy="${c[1]}" r="${r}" fill="#e9b934" stroke="${E.INK}" stroke-width="4"/>` +
    [-0.45, 0, 0.45].map(k => { const q = P([len + k * r, 0]); return `<ellipse cx="${q[0]}" cy="${q[1]}" rx="${r * Math.sqrt(1 - k * k) * 0.22}" ry="${r * Math.sqrt(1 - k * k)}" transform="rotate(${a * 180 / Math.PI} ${q[0]} ${q[1]})" fill="none" stroke="#7a4f0c" stroke-width="3"/>`; }).join('') +
    `<circle cx="${c[0] - r * 0.35}" cy="${c[1] - r * 0.4}" r="${r * 0.16}" fill="#fff4c0" opacity="0.8"/>`;
}
function crow(x, y) { // perched on the shoulder, side view
  const b = catmull([[x - 40, y], [x - 10, y - 26], [x + 30, y - 22], [x + 48, y - 6], [x + 20, y + 14], [x - 30, y + 12]], 6, true);
  const h = catmull([[x + 24, y - 30], [x + 40, y - 44], [x + 58, y - 38], [x + 58, y - 24], [x + 40, y - 18]], 6, true);
  return `<path d="${E.poly(b)}Z" fill="#141318"/><path d="${E.poly(h)}Z" fill="#141318"/><path d="M${x + 56} ${y - 36} L${x + 80} ${y - 30} L${x + 56} ${y - 27}Z" fill="#3a3a44"/><circle cx="${x + 46}" cy="${y - 34}" r="3.5" fill="#d33"/><path d="M${x - 40} ${y + 2} L${x - 78} ${y + 18} L${x - 70} ${y + 26} L${x - 34} ${y + 10}Z" fill="#141318"/>`;
}

// ---------- renderers ----------
function render(who, style, o = {}) {
  const g = body(who, o), P = g.P;
  const DARK = '#120d18';
  const shape = (pt) => {
    if (pt.tube) return tube(pt.tube, pt.radii, { col: style === 'rim' ? DARK : pt.col, sh: style === 'rim' ? DARK : pt.sh, w: style === 'ink' ? WT.sil * 0.6 : 0.01 });
    if (pt.line) return style === 'rim' ? '' : ink(pt.line, 3, { color: pt.col, taper: [0.2, 0.2] });
    if (style === 'ink') return part(pt.pts, pt.col, { sh: pt.sh, shPts: pt.shPts && pt.shPts.length ? pt.shPts : undefined, w: WT.mid * 1.2 });
    if (style === 'flat') return fill(pt.pts, pt.col) + (pt.shPts && pt.shPts.length ? clipped(pt.pts, fill(pt.shPts, pt.sh)) : '');
    return fill(pt.pts, pt.col === P.trim ? '#3a2a10' : DARK);
  };
  const backHair = g.top.filter(p => p.back), front = g.top.filter(p => !p.back);
  const propsBack = who === 'shani' ? trishul() : '';
  const propsFront = who === 'hanuman' ? gada([o.armR ? o.armR.W[0] - 10 : 700, o.armR ? o.armR.W[1] + 30 : 960], [800, 560]) : crow(375, 566);
  let fig = backHair.map(shape).join('') + g.back.map(shape).join('') + g.parts.map(shape).join('') + front.map(shape).join('') + g.J.join('');
  fig += (who === 'hanuman' ? propsFront + g.arms.map(shape).join('') : g.arms.map(shape).join('') + propsFront);
  const faceLayer = g.F.join('');
  if (style !== 'rim') return propsBack + fig + faceLayer;
  // rim: dark figure with a warm rim (dilated alpha minus alpha, shifted toward the light), face lit at 70%
  const id = 'rim' + who;
  return `<defs><filter id="${id}" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius="5" result="d"/><feOffset in="d" dx="8" dy="-6" result="o"/><feComposite in="o" in2="SourceAlpha" operator="out" result="rimA"/><feFlood flood-color="#ffb347"/><feComposite in2="rimA" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="1.5" result="rb"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="rb"/></feMerge></filter></defs>` +
    `<g filter="url(#${id})">${propsBack}${fig}</g><g opacity="0.75">${faceLayer}</g>`;
}
module.exports = { render, PAL };
