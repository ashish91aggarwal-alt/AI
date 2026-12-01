// Ordinary Indian person for the Shani margi reel (owner 1 Dec 2026: viewer is the hero, stuck since July).
// Three looks for the owner to pick: A young man in a work shirt, B young woman in a kurta and dupatta, C middle-aged
// shopkeeper in a kurta with glasses. Natural proportions, Indian comic-ink style, one blended silhouette with a single
// outer outline (no cut-out limbs). Pose k: 0 = head in hands on the desk, 1 = looking up, hands on the desk.
const E = require('./engine');
const { catmull, mirror, ink, fill, clipped, lerp } = E;
const INK = E.INK;
const cm = (p, n = 8) => catmull(p, n, true);
const L = (pts, w, col = INK) => ink(pts, w, { color: col, taper: [0.25, 0.3], amp: 0.2 });
const S = (pts, col, shc, dx = -18, dy = -12) => fill(pts, shc) + clipped(pts, fill(pts.map(([x, y]) => [x + dx, y + dy]), col));
const T = (x0, y0, r = 0, cx = 0, cy = 0) => ([x, y]) => { const a = r * Math.PI / 180, X = x - cx, Y = y - cy; return [x0 + cx + X * Math.cos(a) - Y * Math.sin(a), y0 + cy + X * Math.sin(a) + Y * Math.cos(a)]; };
const tubeMass = (pts, r0, r1) => {
  const c = catmull(pts, 8, false), Lp = [], Rp = [];
  for (let i = 0; i < c.length; i++) { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1, r = r0 + (r1 - r0) * i / (c.length - 1);
    Lp.push([c[i][0] - dy / n * r, c[i][1] + dx / n * r]); Rp.push([c[i][0] + dy / n * r, c[i][1] - dx / n * r]); }
  return Lp.concat(Rp.reverse());
};
const LOOKS = {
  A: { skin: '#c98a5e', skinSh: '#a06842', hair: '#17110d', cloth: '#d9e4f2', clothSh: '#a9b8cc', trim: '#7d8ea6', style: 'man' },
  B: { skin: '#d49a6c', skinSh: '#aa7148', hair: '#120c09', cloth: '#b8325a', clothSh: '#86213f', trim: '#e8b53c', duppata: '#f0c24a', style: 'woman' },
  C: { skin: '#b97a50', skinSh: '#8f5a36', hair: '#2a2420', grey: '#9a9a9a', cloth: '#efe7d2', clothSh: '#c4b896', trim: '#8a7a52', style: 'elder' },
};

function face(P, o) { // head drawn around (0,0); returns { mass, detail }
  const st = P.style, eyeOpen = o.eye ?? 1, look = o.look || 0;
  const faceP = cm(mirror([[0, -118], [62, -108], [84, -50], [82, 10], [70, 62], [44, 100], [0, 116]]), 8);
  let mass = fill(faceP, '#000') + fill(cm([[-26, 90], [26, 90], [32, 170], [-32, 170]], 4), '#000');
  let d = S(cm([[-26, 90], [26, 90], [32, 170], [-32, 170]], 4), P.skin, P.skinSh, -8, -4) + S(faceP, P.skin, P.skinSh, -12, -6);
  for (const s of [-1, 1]) { const ear = cm([[s * 78, -10], [s * 98, -18], [s * 100, 22], [s * 80, 32]], 6); mass += fill(ear, '#000'); d += fill(ear, P.skinSh); }
  // hair
  let hairP;
  if (st === 'woman') hairP = cm(mirror([[0, -138], [72, -126], [100, -60], [104, 30], [112, 120], [80, 140], [86, 40], [74, -60], [0, -84]]), 8);
  else if (st === 'elder') hairP = cm(mirror([[0, -124], [66, -116], [92, -60], [90, -20], [76, -50], [40, -88], [0, -92]]), 8);
  else hairP = cm(mirror([[0, -142], [70, -128], [94, -64], [90, -24], [76, -60], [40, -96], [0, -100]]), 8);
  mass += fill(hairP, '#000'); d += fill(hairP, P.hair);
  if (st === 'elder') for (const s of [-1, 1]) d += fill(cm([[s * 80, -70], [s * 92, -40], [s * 88, -18], [s * 76, -48]], 4), P.grey);
  if (st === 'woman') d += `<circle cx="0" cy="-44" r="5" fill="#b3122a"/>` + L([[0, -136], [0, -92]], 2.5, '#5a1010'); // bindi, sindoor-free parting line kept dark
  // eyes with both lids and brows; lids close with eyeOpen
  for (const s of [-1, 1]) {
    const ex = s * 34, ey = -12, w = 19;
    const al = cm([[ex - w, ey + 2], [ex - w * 0.4, ey - 9], [ex + w * 0.5, ey - 8], [ex + w, ey + 1], [ex + w * 0.4, ey + 8], [ex - w * 0.4, ey + 8]], 6);
    const lidY = ey - 10 + 18 * (1 - eyeOpen);
    d += fill(al, '#f1ebe0') + clipped(al, `<circle cx="${ex + look}" cy="${ey + 1}" r="8" fill="#3a2414"/><circle cx="${ex + look}" cy="${ey + 1}" r="3.6" fill="#0c0603"/><circle cx="${ex + look + 3}" cy="${ey - 2}" r="1.6" fill="#fff"/><rect x="${ex - w - 4}" y="${ey - 24}" width="${2 * w + 8}" height="${lidY - ey + 24}" fill="${P.skinSh}"/>`);
    d += L([[ex - w - 2, ey + 2], [ex - w * 0.3, lidY - 1], [ex + w * 0.4, lidY - 1], [ex + w + 2, ey + 1]], 4, INK);
    const worry = o.worry ?? 0.6; // inner brow lifts with worry
    d += L([[ex - s * 22, ey - 26 + s * 0], [ex + s * 2, ey - 30 - 6 * worry * (s < 0 ? 0 : 0)], [ex + s * 26, ey - 24]].map(([x, y]) => [x, y - (Math.sign(x) !== Math.sign(s) || Math.abs(x) < 20 ? 7 * worry : 0)]), st === 'woman' ? 5 : 7, P.hair);
    if (st === 'elder') d += `<ellipse cx="${ex}" cy="${ey}" rx="26" ry="20" fill="none" stroke="#222" stroke-width="4"/>`;
  }
  if (st === 'elder') d += L([[-8, -12], [8, -12]], 4, '#222');
  d += L([[0, -2], [-8, 38], [6, 44]], 3, P.skinSh);
  if (st === 'man' || st === 'elder') d += L([[-30, 62], [-12, 58], [0, 60], [12, 58], [30, 62]], st === 'elder' ? 6 : 4.5, st === 'elder' ? P.grey : P.hair); // moustache
  const sm = o.smile || 0;
  d += L([[-20, 80 - 4 * sm], [0, 82 + 6 * sm - 4 * (1 - sm)], [20, 80 - 4 * sm]], 3.6, '#5a2416');
  return { mass, d };
}

function draw(look = 'A', o = {}) {
  const P = LOOKS[look], k = o.k ?? 0, br = o.breath || 0;
  const cx = 540, sy = 1000 + br * 4;               // shoulder line
  const hx = cx + lerp(0, 0, k), hy = lerp(880, 792, k) + br * 6, hr = lerp(14, 0, k) + (o.headRot || 0);
  let mass = '', fills = '';
  // torso
  const torso = cm([[-172, sy + 4], [-130, sy - 34], [-56, sy - 46], [56, sy - 46], [130, sy - 34], [172, sy + 4], [186, sy + 90], [176, 1330], [-176, 1330], [-186, sy + 90]], 6).map(([x, y]) => [cx + x, y]);
  mass += fill(torso, '#000'); fills += S(torso, P.cloth, P.clothSh, -30, -10);
  // arms: shoulder -> elbow on desk -> hand (k=0 hands at temples, k=1 hands on desk)
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = [cx + s * 150, sy + 6], el = [cx + s * lerp(176, 214, k), 1296], hand = [cx + s * lerp(96, 60, k), lerp(hy - 10, 1292, k)];
    const up = tubeMass([sh, [cx + s * lerp(196, 214, k), 1150], el], 46, 38), fo = tubeMass([el, [(el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2 + lerp(0, 0, k)], hand], 38, 26);
    arms.push({ s, up, fo, hand, el });
  }
  // desk behind the forearms
  const desk = `<rect x="${cx - 520}" y="1300" width="1040" height="260" fill="#5a3a22"/><rect x="${cx - 520}" y="1300" width="1040" height="22" fill="#7a5232"/>`;
  // head
  const F = face(P, { eye: o.eye ?? lerp(0.35, 1, k), worry: o.worry ?? lerp(0.9, 0.5, k), smile: o.smile || 0, look: o.look || 0 });
  const headG = (inner) => `<g transform="translate(${hx} ${hy}) rotate(${hr} 0 120) scale(1.32)">${inner}</g>`;
  if (P.style === 'woman') { const dp = cm([[-170, sy - 10], [0, sy + 60], [170, sy - 10], [180, sy + 50], [0, sy + 130], [-180, sy + 50]], 6).map(([x, y]) => [cx + x, y]); fills += S(dp, P.duppata, '#c99a24', -10, -6); }
  // hands
  const handP = (h, s) => cm([[-30, -20], [30, -24], [36, 16], [10, 34], [-26, 26]].map(([x, y]) => [h[0] + s * x, h[1] + y]), 6);
  let am = '', af = '';
  for (const a of arms) { am += fill(a.up, '#000') + fill(a.fo, '#000') + fill(handP(a.hand, a.s), '#000'); af += S(a.up, P.cloth, P.clothSh, -14, -6) + S(a.fo, P.style === 'man' ? P.cloth : P.skin, P.style === 'man' ? P.clothSh : P.skinSh, -10, -6) + S(handP(a.hand, a.s), P.skin, P.skinSh, -8, -4); }
  if (P.style === 'man') for (const a of arms) af += L([[a.el[0] - a.s * 30, a.el[1] - 30], [a.el[0] + a.s * 10, a.el[1] - 50]], 3, P.trim); // rolled sleeve crease
  const collar = P.style === 'man' ? L([[cx - 50, sy - 36], [cx, sy + 30], [cx + 50, sy - 36]], 5, P.trim) + L([[cx, sy + 30], [cx, 1300]], 3, P.trim) : L([[cx - 30, sy - 34], [cx, sy + 40], [cx + 30, sy - 34]], 4, P.trim);
  const sil = `<g filter="url(#psOutline)">${mass}${headG(F.mass)}${am}</g>`;
  return desk + sil + fills + collar + headG(F.d) + af;
}
const DEFS = `<filter id="psOutline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="4" result="d"/><feFlood flood-color="${INK}"/><feComposite in2="d" operator="in"/></filter>`;
module.exports = { draw, DEFS, LOOKS };
