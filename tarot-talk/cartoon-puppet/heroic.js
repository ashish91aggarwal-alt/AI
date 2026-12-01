// Heroic cinematic cast for the event reels, owner-picked style A "Indian comic ink" (1 Dec 2026, 01:06 IST).
// Adult proportions (head about 1/7.5 of height), real joint breaks (shoulder, elbow, wrist, hip, knee, ankle),
// steady forward gaze with heavy upper lids, hands that grip their props, shade from the light (upper left).
// shani: scripture look - blue-black like kajal (Navagraha stotra "nilanjana samabhasam"), crown, trishul, crow vahana, dark robes.
// hanuman: Chalisa - sindoor/golden colour, kundal, curly hair, gada in hand, moonj janeu; firm vanara muzzle.
const E = require('./engine');
const { catmull, mirror, ink, inkLoop, fill, clipped, tube } = E;
const INK = E.INK, LW = 4.2; // comic outline weight

const PAL = {
  shani: { skin: '#2f4f92', skinSh: '#1c3164', line: '#0d1630', cloth: '#1a1a24', clothSh: '#0b0b12', fold: '#30303f', trim: '#e3b13a', trimSh: '#9e6f10', gem: '#2f6bff', hair: '#0c0c13', hairHi: '#2a2c44' },
  hanuman: { skin: '#d6552b', skinSh: '#9a3214', line: '#3e1204', cloth: '#f0ad28', clothSh: '#b8780e', fold: '#c98d1a', trim: '#e9b934', trimSh: '#a8780f', gem: '#d22f48', hair: '#7e2c0f', hairHi: '#b4502a', muzzle: '#e7a676', muzzleSh: '#b9734a' },
};
// shade falls on the lower-right of every shape (light from the upper left)
const sh = (pts, col, shc, dx = -22, dy = -16) => fill(pts, shc) + clipped(pts, fill(pts.map(([x, y]) => [x + dx, y + dy]), col)) + inkLoop(pts, LW);
const line = (pts, w, col = INK) => ink(pts, w, { color: col, taper: [0.25, 0.3], amp: 0.25 });
const T = (hx, hy) => ([x, y]) => [hx + x, hy + y];

function limb(pts, radii, P, capStart = false) { return tube(pts, radii, { col: P.skin, sh: P.skinSh, w: LW, capStart }); }
function fist(c, ang, P, s = 1) { // fist round a shaft: knuckle row, thumb wrapped over, kada
  const R = q => [c[0] + (Math.cos(ang) * q[0] - Math.sin(ang) * q[1]) * s, c[1] + (Math.sin(ang) * q[0] + Math.cos(ang) * q[1]) * s];
  let o = sh(catmull([[-34, -30], [20, -36], [40, -18], [42, 18], [22, 34], [-34, 30]].map(R), 6, true), P.skin, P.skinSh);
  for (const y of [-18, -4, 10, 24]) o += line([R([22, y - 6]), R([38, y])], 3, P.line);
  o += sh(catmull([[-26, -34], [6, -44], [22, -34], [8, -22], [-22, -20]].map(R), 5, true), P.skin, P.skinSh, -8, -6);
  return o + sh(catmull([[-46, -32], [-30, -32], [-30, 32], [-46, 32]].map(R), 3, true), P.trim, P.trimSh, -6, -4);
}
function openHand(w, ang, P, k = 1.28) { // relaxed hanging hand: palm as wide as the cuff, four separate curled fingers, thumb forward
  const R = q => [w[0] + (Math.cos(ang) * q[0] - Math.sin(ang) * q[1]) * k, w[1] + (Math.sin(ang) * q[0] + Math.cos(ang) * q[1]) * k];
  let o = '';
  for (const [k, dy, len] of [[0, -15, 38], [1, -5, 44], [2, 5, 42], [3, 15, 34]]) { // fuller fingers, grouped, tips curling in
    const f = catmull([[30, dy - 8], [30 + len * 0.6, dy - 8], [30 + len, dy - 2], [30 + len - 2, dy + 9], [30 + len * 0.6, dy + 9], [30, dy + 8]].map(R), 5, true);
    o += sh(f, P.skin, P.skinSh, -4, -3);
  }
  o += sh(catmull([[-4, -26], [36, -24], [44, 0], [36, 24], [-4, 24]].map(R), 6, true), P.skin, P.skinSh, -8, -6);
  o += sh(catmull([[14, -22], [36, -38], [50, -36], [42, -24], [26, -14]].map(R), 5, true), P.skin, P.skinSh, -5, -4);
  return o + sh(catmull([[-16, -28], [2, -28], [2, 26], [-16, 26]].map(R), 3, true), P.trim, P.trimSh, -6, -4);
}
function eyes(P, hx, hy, look = 0, lid = 0.42, H = false) {
  let o = '';
  for (const s of [-1, 1]) {
    const ex = hx + s * 34, ey = hy - 4, w = 25;
    const almond = catmull([[ex - w, ey + 2], [ex - w * 0.4, ey - 12], [ex + w * 0.5, ey - 11], [ex + w, ey + 1], [ex + w * 0.4, ey + 9], [ex - w * 0.4, ey + 9]], 6, true);
    const lidY = ey - 12 + 22 * lid;
    o += fill(almond, '#f3eee2') + clipped(almond, `<circle cx="${ex + look}" cy="${ey + 1}" r="9.5" fill="#3a1c08"/><circle cx="${ex + look}" cy="${ey + 1}" r="4.5" fill="#0a0503"/><circle cx="${ex + look + 3}" cy="${ey - 2}" r="2" fill="#fff"/>` +
      `<rect x="${ex - w - 4}" y="${ey - 30}" width="${2 * w + 8}" height="${lidY - ey + 30}" fill="${P.skin}"/>`);
    o += line([[ex - w - 2, ey + 2], [ex - w * 0.3, lidY - 1], [ex + w * 0.4, lidY - 1], [ex + w + 2, ey + 1]], 5.5, P.line);
    o += line([[ex - w * 0.6, ey + 9], [ex + w * 0.6, ey + 9]], 2, P.line);
    o += line([[ex - s * 30, ey - 26], [ex + s * 4, ey - 31], [ex + s * 30, ey - 27]], 8, H ? '#2a0e04' : '#07070d');
  }
  return o;
}
function shaniHead(P, hx = 540, hy = 380, o = {}) {
  const t = T(hx, hy);
  let g = sh(catmull(mirror([[0, -130], [100, -104], [118, 10], [126, 130], [140, 220], [70, 206]]).map(t), 8, true), P.hair, P.hair);
  for (const s of [-1, 1]) g += line([[s * 104, 40], [s * 118, 140], [s * 128, 200]].map(t), 3, P.hairHi);
  g += sh(catmull([[-30, 92], [30, 92], [34, 176], [-34, 176]].map(t), 4, true), P.skin, P.skinSh);
  g += sh(catmull(mirror([[0, -112], [62, -102], [86, -42], [84, 28], [64, 84], [30, 108], [0, 114]]).map(t), 10, true), P.skin, P.skinSh, -14, -10);
  g += eyes(P, hx, hy, o.look || 0, o.lid ?? 0.32);
  g += line([[0, -2], [-8, 38], [4, 44]].map(t), 3.2, P.line);
  g += line([[-40, 60], [-18, 56], [0, 59]].map(t), 4.5, '#09090f') + line([[0, 59], [18, 56], [40, 60]].map(t), 4.5, '#09090f');
  g += line([[-22, 80], [0, 80], [22, 80]].map(t), 3.4, P.line);
  for (const y of [-70, -62, -54]) g += line([[-28, y], [0, y - 2], [28, y]].map(t), 3, '#d9d4c8');
  for (const s of [-1, 1]) g += `<circle cx="${hx + s * 88}" cy="${hy + 58}" r="12" fill="none" stroke="${P.trim}" stroke-width="7"/><circle cx="${hx + s * 88}" cy="${hy + 58}" r="12" fill="none" stroke="${INK}" stroke-width="2"/>`;
  const cr = catmull(mirror([[0, -200], [52, -200], [56, -182], [96, -180], [100, -156], [134, -150], [138, -124], [150, -114], [126, -84], [0, -96]]).map(t), 2, true); // wide flat-stepped mukut
  g += sh(cr, P.trim, P.trimSh, -16, -10) + line([[-136, -124], [136, -124]].map(t), 3, P.trimSh) + line([[-100, -156], [100, -156]].map(t), 3, P.trimSh) + line([[-56, -182], [56, -182]].map(t), 3, P.trimSh);
  g += `<path d="M${hx - 10} ${hy - 200} L${hx} ${hy - 228} L${hx + 10} ${hy - 200}Z" fill="${P.trim}" stroke="${INK}" stroke-width="3"/>`;
  return g + `<circle cx="${hx}" cy="${hy - 136}" r="15" fill="${P.gem}" stroke="${INK}" stroke-width="3"/><circle cx="${hx - 4}" cy="${hy - 144}" r="4" fill="#fff" opacity="0.8"/>`;
}
function hanumanHead(P, hx = 540, hy = 380, o = {}) {
  const t = T(hx, hy);
  let g = sh(catmull([[-32, 92], [32, 92], [38, 176], [-38, 176]].map(t), 4, true), P.skin, P.skinSh);
  for (const s of [-1, 1]) for (const [x, y, r] of [[82, -70, 22], [96, -26, 21], [100, 18, 20], [92, 60, 19]])
    g += `<circle cx="${hx + s * x}" cy="${hy + y}" r="${r}" fill="${P.hair}" stroke="${INK}" stroke-width="3"/>` + line([[s * (x - 8), y + 4], [s * x, y - 8], [s * (x + 8), y + 2]].map(t), 2.4, P.hairHi);
  for (const s of [-1, 1]) g += sh(catmull([[s * 84, -34], [s * 128, -52], [s * 144, 2], [s * 124, 50], [s * 86, 44]].map(t), 8, true), P.skin, P.skinSh) + fill(catmull([[s * 96, -20], [s * 122, -30], [s * 130, 4], [s * 116, 32], [s * 96, 30]].map(t), 6, true), P.muzzle);
  g += sh(catmull(mirror([[0, -112], [64, -100], [86, -40], [84, 20], [70, 70], [36, 100], [0, 106]]).map(t), 10, true), P.skin, P.skinSh, -14, -10);
  g += eyes(P, hx, hy - 6, o.look || 0, o.lid ?? 0.28, true);
  g += sh(catmull(mirror([[0, 8], [36, 10], [62, 30], [78, 72], [78, 110], [52, 132], [0, 138]]).map(t), 10, true), P.muzzle, P.muzzleSh, -10, -8);
  g += sh(catmull([[-14, 34], [14, 34], [10, 48], [0, 52], [-10, 48]].map(t), 6, true), '#6a2a12', '#6a2a12', 0, 0) + line([[-12, 50], [-4, 54]].map(t), 2, P.line) + line([[12, 50], [4, 54]].map(t), 2, P.line);
  g += line([[-70, -36], [0, -44], [70, -36]].map(t), 4, P.skinSh); // brow ridge
  g += line([[0, 54], [0, 78]].map(t), 3, P.line) + line([[-46, 84], [0, 90], [46, 84]].map(t), 4.4, P.line);
  g += line([[-30, 112], [0, 118], [30, 112]].map(t), 2.4, P.muzzleSh);
  g += line([[-12, -72], [-8, -44], [0, -40], [8, -44], [12, -72]].map(t), 6, '#ffe3a8') + line([[0, -68], [0, -46]].map(t), 5, '#e0281a');
  for (const s of [-1, 1]) g += `<circle cx="${hx + s * 132}" cy="${hy + 70}" r="16" fill="none" stroke="${P.trim}" stroke-width="8"/><circle cx="${hx + s * 132}" cy="${hy + 70}" r="16" fill="none" stroke="${INK}" stroke-width="2"/>`;
  const cr = catmull(mirror([[0, -250], [58, -238], [92, -202], [104, -152], [102, -100], [0, -104]]).map(t), 8, true); // rounded dome kireeta
  g += sh(cr, P.trim, P.trimSh, -14, -10);
  for (const [w2, y] of [[92, -132], [76, -178], [44, -214]]) g += line([[-w2, y + 10], [0, y], [w2, y + 10]].map(t), 2.8, P.trimSh);
  g += sh(catmull(mirror([[0, -186], [84, -170], [88, -150], [0, -164]]).map(t), 4, true), P.trimSh, P.trimSh, 0, 0); // decorated tier band
  for (const x of [-60, -30, 30, 60]) g += `<circle cx="${hx + x}" cy="${hy - 165 + Math.abs(x) * 0.12}" r="6" fill="#fff3c4" stroke="${INK}" stroke-width="2"/>`;
  g += `<path d="M${hx - 9} ${hy - 248} L${hx} ${hy - 276} L${hx + 9} ${hy - 248}Z" fill="${P.trim}" stroke="${INK}" stroke-width="3"/>`;
  g += sh(catmull(mirror([[0, -110], [90, -96], [92, -80], [0, -92]]).map(t), 4, true), P.trimSh, P.trimSh, 0, 0);
  return g + `<circle cx="${hx}" cy="${hy - 150}" r="14" fill="${P.gem}" stroke="${INK}" stroke-width="3"/><circle cx="${hx - 4}" cy="${hy - 154}" r="4" fill="#fff" opacity="0.8"/>`;
}
function trishul(x, base, topY) {
  let o = sh([[x - 8, topY + 140], [x + 8, topY + 140], [x + 8, base], [x - 8, base]], '#7a5222', '#4e3214', -4, -2);
  const head = catmull([[x - 74, topY + 34], [x - 66, topY + 118], [x - 12, topY + 150], [x, topY], [x + 12, topY + 150], [x + 66, topY + 118], [x + 74, topY + 34], [x + 42, topY + 108], [x, topY + 128], [x - 42, topY + 108]], 4, true);
  return o + sh(head, '#d6d9e2', '#9aa0b0', -10, -6) + sh(catmull([[x - 26, topY + 138], [x + 26, topY + 138], [x + 26, topY + 156], [x - 26, topY + 156]], 2, true), '#e3b13a', '#9e6f10', -4, -3);
}
function gada(base, tip) {
  const a = Math.atan2(tip[1] - base[1], tip[0] - base[0]), len = Math.hypot(tip[0] - base[0], tip[1] - base[1]);
  const P = q => [base[0] + Math.cos(a) * q[0] - Math.sin(a) * q[1], base[1] + Math.sin(a) * q[0] + Math.cos(a) * q[1]];
  const c = P([len, 0]), r = 70;
  let o = sh([P([-40, -18]), P([len - 50, -16]), P([len - 50, 16]), P([-40, 18])], '#c4891a', '#8a5c0c', -4, -3);
  { const pm = P([-52, 0]); o += `<circle cx="${pm[0]}" cy="${pm[1]}" r="24" fill="#e9b934" stroke="${INK}" stroke-width="${LW}"/><circle cx="${pm[0] - 7}" cy="${pm[1] - 7}" r="5" fill="#fff4c0"/>`; }
  const hd = []; for (let k = 0; k < 24; k++) { const th = 2 * Math.PI * k / 24; hd.push([c[0] + Math.cos(th) * r, c[1] + Math.sin(th) * r]); }
  o += sh(hd, '#e9b934', '#a8780f', -18, -14);
  for (const k of [-0.45, 0, 0.45]) { const q = P([len + k * r, 0]); o += `<ellipse cx="${q[0]}" cy="${q[1]}" rx="${r * Math.sqrt(1 - k * k) * 0.22}" ry="${r * Math.sqrt(1 - k * k)}" transform="rotate(${a * 180 / Math.PI} ${q[0]} ${q[1]})" fill="none" stroke="#7a4f0c" stroke-width="3"/>`; }
  const tp = P([len + r + 14, 0]); o += `<circle cx="${tp[0]}" cy="${tp[1]}" r="12" fill="#e9b934" stroke="${INK}" stroke-width="3"/>`;
  return o + `<circle cx="${c[0] - r * 0.38}" cy="${c[1] - r * 0.42}" r="${r * 0.14}" fill="#fff4c0" opacity="0.85"/>`;
}
function crow(x, y, s = 1.7) {
  const R = ([a, b]) => [x + a * s, y + b * s];
  let o = sh(catmull([[-40, 0], [-12, -26], [28, -24], [48, -8], [22, 14], [-30, 12]].map(R), 6, true), '#1b1a22', '#0c0b10', -6, -4);
  o += sh(catmull([[22, -28], [38, -44], [58, -40], [60, -24], [40, -16]].map(R), 6, true), '#1b1a22', '#0c0b10', -4, -3);
  o += `<path d="${E.poly([R([56, -36]), R([84, -30]), R([56, -25])])}Z" fill="#45454f" stroke="${INK}" stroke-width="2"/>`;
  o += `<circle cx="${R([46, -34])[0]}" cy="${R([46, -34])[1]}" r="3.5" fill="#e04a2a"/>`;
  o += sh(catmull([[-38, 2], [-80, 18], [-72, 28], [-32, 12]].map(R), 4, true), '#1b1a22', '#0c0b10', -3, -2);
  return o + line([R([-4, 12]), R([-6, 26])], 3, '#3a3a44') + line([R([10, 12]), R([12, 26])], 3, '#3a3a44') + line([R([-20, -6]), R([20, -10])], 2, '#3b3b48');
}
function shani(o = {}) {
  const P = PAL.shani;
  let g = '';
  for (const [x, k] of [[490, -1], [596, 1]]) g += sh(catmull([[x - k * 30, 1702], [x + k * 24, 1690], [x + k * 76, 1712], [x + k * 86, 1738], [x - k * 30, 1740]], 6, true), P.skin, P.skinSh, -8, -6);
  g += sh(catmull([[400, 880], [540, 870], [680, 880], [724, 1150], [772, 1460], [749, 1706], [609, 1716], [540, 1690], [471, 1716], [331, 1706], [308, 1460], [356, 1150]], 8, true), P.cloth, P.clothSh, -30, -10);
  for (const f of [[[470, 900], [440, 1300], [410, 1690]], [[540, 900], [548, 1300], [540, 1680]], [[612, 900], [650, 1300], [680, 1700]], [[600, 1180], [612, 1350], [600, 1470]]]) g += line(catmull(f, 6, false), 3, P.fold);
  g += sh(catmull([[390, 866], [540, 852], [690, 866], [690, 900], [540, 888], [390, 900]], 6, true), P.trim, P.trimSh, -6, -4);
  g += sh(catmull([[360, 1690], [540, 1676], [720, 1690], [720, 1704], [540, 1692], [360, 1704]], 6, true), P.trim, P.trimSh, -4, -3);
  g += limb([[347, 610], [324, 700], [315, 800], [333, 930]], [40, 38, 32, 26], P) + openHand([333, 936], Math.PI / 2 - 0.12, P);
  g += sh(catmull([[540, 548], [655, 556], [742, 600], [742, 664], [692, 760], [669, 870], [411, 870], [388, 760], [338, 664], [338, 600], [425, 556]], 10, true), P.skin, P.skinSh, -28, -14);
  g += line(catmull([[470, 680], [540, 704], [610, 680]], 6, false), 2.6, P.line) + line(catmull([[540, 720], [540, 840]], 4, false), 2.4, P.line);
  g += sh(catmull([[655, 560], [724, 590], [436, 868], [379, 856]], 6, true), P.cloth, P.clothSh, -10, -4);
  g += sh(catmull([[462, 560], [510, 616], [540, 626], [570, 616], [618, 560], [598, 552], [540, 600], [482, 552]], 6, true), P.trim, P.trimSh, -6, -4);
  g += `<circle cx="540" cy="636" r="11" fill="${P.gem}" stroke="${INK}" stroke-width="2.5"/>`;
  const br = o.breath || 0; // shoulders rise with the breath; the head turns on the neck joint
  g += `<g transform="translate(0 ${-br}) rotate(${o.headRot || 0} 540 470)">` + shaniHead(P, 540, 380, { look: o.look || 0, lid: o.lid }) + '</g>';
  g += `<g transform="translate(0 ${-br})">` + crow(654, 560, 1.6) + '</g>';
  g += trishul(826, 1700, 150);
  g += limb([[733, 610], [779, 700], [816, 790], [828, 836]], [40, 38, 32, 26], P) + fist([828, 862], Math.PI / 2, P, 1.05);
  return g;
}
function hanuman(o = {}) {
  const P = PAL.hanuman;
  let g = '';
  const tp = catmull([[470, 980], [350, 1130], [264, 1090], [232, 940], [250, 800], [292, 730], [334, 742], [330, 790], [302, 784]], 6, false).filter((_, i) => i % 2 === 0);
  g += tube(tp, tp.map((_, i, a) => 26 - 18 * i / (a.length - 1)), { col: P.skin, sh: P.skinSh, w: LW });
  for (const [x, k] of [[478, -1], [602, 1]]) {
    g += limb([[x, 1120], [x + k * 10, 1260], [x + k * 16, 1390], [x + k * 2, 1440], [x + k * 8, 1520], [x + k * 8, 1610], [x + k * 4, 1680]], [58, 54, 40, 44, 50, 36, 24], P);
    g += line(catmull([[x - k * 22, 1392], [x + k * 2, 1404], [x + k * 30, 1396]], 4, false), 3, P.line); // knee
    g += sh(catmull([[x - k * 26, 1684], [x + k * 18, 1674], [x + k * 60, 1694], [x + k * 96, 1712], [x + k * 100, 1732], [x + k * 70, 1742], [x - k * 32, 1742]], 6, true), P.skin, P.skinSh, -8, -6);
    for (const [d, y] of [[74, 1716], [84, 1720], [93, 1724]]) g += line([[x + k * d, y], [x + k * (d + 3), 1740]], 2.4, P.line);
    g += `<circle cx="${x + k * 4}" cy="1676" r="6" fill="${P.skinSh}"/>`; // ankle bone
  }
  g += sh(catmull([[410, 880], [540, 870], [670, 880], [700, 1040], [690, 1190], [570, 1200], [540, 1130], [510, 1200], [390, 1190], [380, 1040]], 8, true), P.cloth, P.clothSh, -24, -10);
  g += sh(catmull([[516, 892], [564, 892], [560, 1120], [540, 1142], [520, 1120]], 6, true), P.cloth, P.clothSh, -6, -4);
  for (const x of [528, 540, 552]) g += line([[x, 900], [x, 1120]], 2.2, P.fold);
  g += line(catmull([[400, 1186], [500, 1194]], 4, false), 7, '#d22f48') + line(catmull([[580, 1194], [688, 1186]], 4, false), 7, '#d22f48');
  g += sh(catmull([[404, 864], [540, 850], [676, 864], [676, 902], [540, 888], [404, 902]], 6, true), P.trim, P.trimSh, -6, -4);
  g += limb([[342, 612], [312, 700], [300, 800], [320, 930]], [50, 48, 40, 32], P) + openHand([320, 936], Math.PI / 2 - 0.1, P);
  g += sh(catmull([[540, 548], [650, 556], [722, 604], [726, 672], [696, 760], [672, 870], [408, 870], [380, 760], [328, 668], [336, 594], [430, 552]], 10, true), P.skin, P.skinSh, -30, -14);
  for (const s of [-1, 1]) g += line(catmull([[540, 640], [540 + s * 80, 700], [540 + s * 160, 676]], 6, false), 3, P.line);
  g += line([[540, 716], [540, 846]], 2.6, P.line); for (const y of [770, 816]) g += line(catmull([[500, y], [540, y + 5], [580, y]], 4, false), 2.2, P.line);
  const jn = catmull([[650, 560], [600, 660], [500, 780], [430, 866]], 8, false); g += line(jn, 10) + ink(jn, 5.5, { color: '#f6e7b8', taper: [0.05, 0.05], amp: 0.1 });
  g += sh(catmull([[462, 560], [510, 616], [540, 626], [570, 616], [618, 560], [598, 552], [540, 600], [482, 552]], 6, true), P.trim, P.trimSh, -6, -4);
  for (let i = 0; i <= 14; i++) { const a = Math.PI * (0.16 + 0.68 * i / 14), x = 540 - Math.cos(a) * 120, y = 590 + Math.sin(a) * 120; g += `<circle cx="${x}" cy="${y}" r="13" fill="${i % 2 ? '#f39a2b' : '#f7c531'}" stroke="${INK}" stroke-width="2.4"/>`; }
  g += hanumanHead(P, 540, 380, { look: o.look || 0, lid: o.lid });
  g += gada([684, 1000], [800, 440]);
  g += limb([[700, 640], [764, 716], [796, 804], [762, 862], [716, 886]], [56, 48, 40, 36, 32], P, true) + fist([702, 890], -1.37, P, 1.15);
  return g;
}

// Seated Shani (tapasya / dhyana), same construction as the standing figure. Hands move through shoulder-elbow-wrist
// between the lap (dhyana mudra, k=0) and anjali at the chest (k=1). o.lid 1 = eyes closed. o.chains draws wrist chains to the wall.
function shaniSeated(o = {}) {
  const P = PAL.shani, k = o.k || 0, br = o.breath || 0, L = (a, b) => a + (b - a) * k;
  let g = '';
  // crossed legs under the robe: a wide grounded mound with knees at the sides, feet tucked
  g += sh(catmull([[392, 1000], [688, 1000], [818, 1150], [930, 1300], [910, 1370], [540, 1390], [170, 1370], [150, 1300], [262, 1150]], 8, true), P.cloth, P.clothSh, -40, -14);
  for (const f of [[[300, 1180], [220, 1330]], [[780, 1180], [860, 1330]], [[430, 1120], [380, 1360]], [[650, 1120], [700, 1360]], [[540, 1150], [540, 1380]]]) g += line(catmull(f, 4, false), 3, P.fold);
  for (const sgn of [-1, 1]) g += sh(catmull([[540 + sgn * 330, 1310], [540 + sgn * 400, 1300], [540 + sgn * 410, 1352], [540 + sgn * 330, 1360]], 6, true), P.cloth, P.clothSh, -10, -6); // knees
  g += sh(catmull([[380, 1370], [700, 1370], [700, 1386], [380, 1386]], 4, true), P.trim, P.trimSh, -4, -3); // hem band on the ground
  g += sh(catmull([[397, 866], [540, 852], [683, 866], [683, 900], [540, 888], [397, 900]], 6, true), P.trim, P.trimSh, -6, -4);
  g += sh(catmull([[392, 880], [688, 880], [700, 1010], [380, 1010]], 6, true), P.cloth, P.clothSh, -20, -8); // waist wrap
  const up = `translate(0 ${-br})`;
  let upper = sh(catmull([[540, 548], [655, 556], [742, 600], [742, 664], [692, 760], [669, 870], [411, 870], [388, 760], [338, 664], [338, 600], [425, 556]], 10, true), P.skin, P.skinSh, -28, -14);
  upper += line(catmull([[467, 680], [540, 704], [613, 680]], 6, false), 2.6, P.line) + line(catmull([[540, 720], [540, 840]], 4, false), 2.4, P.line);
  upper += sh(catmull([[656, 560], [725, 590], [442, 868], [385, 856]], 6, true), P.cloth, P.clothSh, -10, -4);
  upper += sh(catmull([[462, 560], [510, 616], [540, 626], [570, 616], [618, 560], [598, 552], [540, 600], [482, 552]], 6, true), P.trim, P.trimSh, -6, -4);
  upper += `<circle cx="540" cy="636" r="11" fill="${P.gem}" stroke="${INK}" stroke-width="2.5"/>`;
  // arms through the joints: lap (dhyana) -> anjali
  const Ls = [347, 610], Rs = [733, 610];
  const Le = [L(300, 352), L(830, 850)], Re = [L(780, 728), L(830, 850)];
  const Lw = [L(470, 516), L(1040, 800)], Rw = [L(610, 564), L(1040, 800)];
  let arms = limb([Ls, [L(318, 330), 700], Le, Lw], [40, 38, 32, 26], P) + limb([Rs, [L(762, 750), 700], Re, Rw], [40, 38, 32, 26], P);
  // hands: cupped one over the other in the lap, or pressed palms with fingers up (anjali)
  if (k < 0.5) {
    arms += sh(catmull([[470, 1030], [610, 1030], [630, 1062], [540, 1084], [450, 1062]], 6, true), P.skin, P.skinSh, -8, -6) + line(catmull([[476, 1046], [540, 1060], [604, 1046]], 4, false), 2.4, P.line);
    if (o.bahi) arms += o.bahi(540, 1010);
  } else {
    arms += sh(catmull([[540, 690], [566, 712], [574, 800], [540, 818], [506, 800], [514, 712]], 6, true), P.skin, P.skinSh, -6, -4) + line([[540, 700], [540, 812]], 2.4, P.line);
  }
  if (o.chains) for (const w of [Lw, Rw]) { // iron cuffs with chains running to the wall behind
    arms += `<ellipse cx="${w[0]}" cy="${w[1] - 18}" rx="34" ry="14" fill="#3b3f4a" stroke="${INK}" stroke-width="3"/>`;
    const dir = w[0] < 540 ? -1 : 1; let x = w[0], y = w[1] - 18;
    for (let i = 0; i < 9; i++) { x += dir * 34; y -= 10 + i * 2; arms += `<ellipse cx="${x}" cy="${y}" rx="18" ry="10" transform="rotate(${dir * -20} ${x} ${y})" fill="none" stroke="#596070" stroke-width="7"/><ellipse cx="${x}" cy="${y}" rx="18" ry="10" transform="rotate(${dir * -20} ${x} ${y})" fill="none" stroke="${INK}" stroke-width="2"/>`; }
  }
  const head = `<g transform="rotate(${o.headRot || 0} 540 470)">` + shaniHead(P, 540, 380, { look: 0, lid: o.lid ?? 1 }) + '</g>';
  return g + `<g transform="${up}">${upper}${head}${arms}</g>`;
}

module.exports = { shani, shaniSeated, hanuman, PAL, trishul, crow, line, sh };
