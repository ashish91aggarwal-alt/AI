// Hanuman ji, mature heroic design (owner 1 Dec 2026, 03:45 IST: "looks kiddish - more mature, blended limbs,
// muscular, super vaanar build, better detailed crown, natural anatomy, natural grip").
// Build: one blended skin silhouette (all body masses drawn as one shape, a single ink outline around the union),
// heavy trapezius, broad deltoids, V-taper, long powerful arms (fingertips to mid-thigh), heavy calves.
// Face: mature vanara - broad face, heavy brow ridge, deep-set steady eyes, long muzzle with a strong jaw,
// fur ruff framing the face, small ears. Crown: tiered kireeta with gem band, filigree, side flares, crest, pearl strings.
// Grip: the gada handle runs through the fist; fingers wrap in front of the shaft, thumb locks over the index finger.
// Iconography: Hanuman Chalisa "Kanchan baran biraj subesa, kanan kundal kunchit kesa", "Haath bajra aur dhvaja biraje,
// kandhe moonj janeu saaje", "Mahabir bikram bajrangi" (mighty, body like a thunderbolt). Sindoor colour: temple tradition.
const E = require('./engine');
const { catmull, mirror, ink, inkLoop, fill, clipped } = E;
const INK = E.INK, LW = 4.5;
const C = { skin: '#d4532a', skinSh: '#a03816', skinDk: '#7a2610', line: '#4a1606', fur: '#a8431a', furDk: '#6e2a0e',
  muzzle: '#e2a06e', muzzleSh: '#b86f44', cloth: '#f0ab26', clothSh: '#b8780e', fold: '#c48616', border: '#c8281c',
  gold: '#e9b934', goldSh: '#a8780f', goldDk: '#7a520a', gem: '#d22f48', gem2: '#2f9e6b', pearl: '#f6f0dc' };
const L = (pts, w, col = INK) => ink(pts, w, { color: col, taper: [0.25, 0.3], amp: 0.25 });
const S = (pts, col, shc, dx = -24, dy = -16) => fill(pts, shc) + clipped(pts, fill(pts.map(([x, y]) => [x + dx, y + dy]), col)); // fill + form shade, no outline
const SO = (pts, col, shc, dx, dy) => S(pts, col, shc, dx, dy) + inkLoop(pts, LW);                                        // with outline
const cm = (p, n = 8) => catmull(p, n, true);
const T = (hx, hy) => ([x, y]) => [hx + x, hy + y];

// ---------- the blended body: masses as polygons (front view, weight even, chest high) ----------
function masses(pose) {
  const M = {};
  M.tail = null;
  M.neck = cm([[470, 400], [610, 400], [636, 530], [444, 530]], 4);
  M.traps = cm([[452, 470], [628, 470], [706, 548], [374, 548]], 6);
  M.torso = cm([[388, 536], [692, 536], [758, 566], [772, 632], [726, 706], [704, 800], [664, 900], [416, 900], [376, 800], [354, 706], [308, 632], [322, 566]], 10);
  M.deltL = cm([[290, 580], [340, 552], [392, 572], [398, 650], [360, 700], [292, 690], [278, 636]], 8);
  M.deltR = cm([[688, 572], [740, 552], [790, 580], [802, 636], [788, 690], [720, 700], [682, 650]], 8);
  // hanging arm (his right, viewer left): biceps bulge, elbow, forearm taper, wrist
  M.uarmL = cm([[282, 640], [380, 652], [378, 740], [352, 830], [270, 832], [256, 740]], 8);
  M.farmL = cm([[262, 812], [350, 818], [358, 880], [340, 990], [298, 1004], [268, 900]], 8);
  // gada arm (his left, viewer right): upper arm down-out to the elbow, forearm folds up to the shoulder
  M.uarmR = cm([[700, 640], [796, 630], [842, 718], [852, 812], [806, 852], [758, 790], [726, 720]], 8);
  M.farmR = cm([[786, 862], [850, 820], [812, 748], [744, 696], [700, 714], [726, 770], [756, 820]], 8);
  // calves below the dhoti: knee, calf bulge (gastrocnemius), ankle
  M.legL = cm([[412, 1196], [524, 1196], [532, 1246], [522, 1286], [546, 1344], [530, 1424], [502, 1530], [488, 1636], [460, 1636], [446, 1530], [414, 1420], [400, 1340], [414, 1286], [404, 1246]], 8);
  M.legR = M.legL.map(([x, y]) => [1080 - x, y]);
  M.footL = cm([[456, 1626], [494, 1626], [504, 1684], [482, 1722], [440, 1738], [392, 1744], [380, 1726], [404, 1706], [440, 1686]], 6);
  M.footR = M.footL.map(([x, y]) => [1080 - x, y]);
  return M;
}
function tailPath() { // thick root behind the left hip, sweeping out and up in a controlled S, tip curling inward
  const c = catmull([[430, 960], [300, 1120], [214, 1060], [196, 880], [226, 720], [272, 640], [320, 628], [334, 668], [306, 690]], 10, false);
  const L1 = [], R1 = [];
  for (let i = 0; i < c.length; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1;
    const r = 30 - 20 * (i / (c.length - 1));
    L1.push([c[i][0] - dy / n * r, c[i][1] + dx / n * r]); R1.push([c[i][0] + dy / n * r, c[i][1] - dx / n * r]);
  }
  return L1.concat(R1.reverse());
}

// ---------- head ----------
function head(hx, hy, o = {}) {
  const t = T(hx, hy); let g = '';
  // fur ruff framing the face (mature vanara), tufted edge
  const ruff = []; for (let i = 0; i < 26; i++) { const a = Math.PI * (0.02 + 0.96 * i / 25), r = (i % 2 ? 148 : 162); ruff.push([Math.cos(Math.PI - a) * r * 0.92, -10 + Math.sin(a) * r * 0.86]); }
  for (const s2 of [-1, 1]) g += SO(cm([[s2 * 92, -60], [s2 * 124, -40], [s2 * 132, 10], [s2 * 122, 64], [s2 * 100, 104], [s2 * 84, 60], [s2 * 90, 0]], 6).map(t), C.fur, C.furDk, -6, -4); // side fur at the cheeks
  // small ears tucked into the ruff
  for (const s of [-1, 1]) g += SO(cm([[s * 98, -34], [s * 132, -48], [s * 144, -6], [s * 128, 28], [s * 100, 22]], 6).map(t), C.skin, C.skinSh, -6, -4) + fill(cm([[s * 108, -24], [s * 128, -32], [s * 134, -4], [s * 122, 16], [s * 108, 14]], 5).map(t), C.muzzleSh);
  // broad face with cheekbones
  g += SO(cm(mirror([[0, -110], [70, -102], [100, -56], [108, 4], [100, 56], [74, 92], [0, 104]]), 10).map(t), C.skin, C.skinSh, -14, -8);
  // heavy brow ridge shading the eyes
  g += fill(cm(mirror([[0, -44], [52, -48], [92, -38], [94, -18], [52, -26], [0, -22]]), 6).map(t), C.skinSh);
  // deep-set, steady eyes (level gaze, calm heavy lids)
  for (const s of [-1, 1]) {
    const ex = s * 40, ey = -8, w = 23;
    const al = cm([[ex - w, ey + 2], [ex - w * 0.4, ey - 9], [ex + w * 0.5, ey - 8], [ex + w, ey + 1], [ex + w * 0.4, ey + 8], [ex - w * 0.4, ey + 8]], 6).map(t);
    const lidY = ey - 5, lk = o.look || 0;
    g += fill(al, '#efe6d2') + clipped(al, `<circle cx="${hx + ex + lk}" cy="${hy + ey + 1}" r="9" fill="#5a2a08"/><circle cx="${hx + ex + lk}" cy="${hy + ey + 1}" r="4.2" fill="#0b0503"/><circle cx="${hx + ex + lk + 3}" cy="${hy + ey - 2}" r="2" fill="#fff"/><rect x="${hx + ex - w - 4}" y="${hy + ey - 24}" width="${2 * w + 8}" height="${lidY - ey + 24}" fill="${C.skinSh}"/>`);
    g += L([[ex - w - 2, ey + 2], [ex - w * 0.3, lidY - 1], [ex + w * 0.4, lidY - 1], [ex + w + 2, ey + 1]].map(t), 5, C.line);
    g += L([[ex - s * 28, ey - 28], [ex + s * 4, ey - 34], [ex + s * 32, ey - 28]].map(t), 9, '#2a0c02'); // strong level brows
    g += L([[ex - s * 18, ey + 14], [ex + s * 14, ey + 18]].map(t), 2.4, C.skinDk);                    // under-eye fold (maturity)
  }
  // long muzzle with a strong jaw and chin
  for (const s2 of [-1, 1]) g += fill(cm([[s2 * 64, 10], [s2 * 98, 24], [s2 * 92, 74], [s2 * 70, 90]], 6).map(t), C.skinSh); // cheek planes
  g += SO(cm(mirror([[0, 14], [34, 16], [58, 38], [68, 82], [60, 120], [36, 144], [0, 150]]), 10).map(t), C.muzzle, C.muzzleSh, -12, -8);
  g += fill(cm(mirror([[0, 6], [16, 8], [22, 44], [0, 48]]), 6).map(t), C.muzzleSh) + L([[-14, 10], [-18, 42]].map(t), 2.2, C.line) + L([[14, 10], [18, 42]].map(t), 2.2, C.line); // nose bridge
  g += fill(cm(mirror([[0, 64], [30, 68], [46, 92], [0, 96]]), 6).map(t), '#cd8a5c'); // softly shaded upper lip
  g += fill(cm(mirror([[0, 112], [28, 114], [34, 136], [0, 146]]), 6).map(t), C.muzzleSh) + L(catmull([[-28, 112], [0, 106], [28, 112]].map(t), 4, false), 2.4, C.line); // chin
  g += fill(cm([[-15, 46], [15, 46], [18, 58], [0, 63], [-18, 58]], 6).map(t), '#6a2a12');               // broad flat nose
  g += `<ellipse cx="${hx - 8}" cy="${hy + 57}" rx="4.5" ry="3" fill="#200a03"/><ellipse cx="${hx + 8}" cy="${hy + 57}" rx="4.5" ry="3" fill="#200a03"/>`;
  g += L([[0, 66], [0, 92]].map(t), 3, C.line) + L([[-44, 96], [-20, 100], [0, 98], [20, 100], [44, 96]].map(t), 4.4, C.line); // philtrum, long closed mouth
  g += L([[-34, 128], [0, 136], [34, 128]].map(t), 2.6, C.muzzleSh) + L([[-56, 70], [-46, 112]].map(t), 2.4, C.muzzleSh) + L([[56, 70], [46, 112]].map(t), 2.4, C.muzzleSh);
  // jaw fur tufts
  for (const s of [-1, 1]) for (const [x, y] of [[96, 80], [84, 112], [64, 140]]) g += L([[s * x, y], [s * (x + 16), y + 14]].map(t), 4, C.furDk);
  // sindoor tilak
  g += L([[-12, -86], [-8, -58], [0, -54], [8, -58], [12, -86]].map(t), 6, '#ffe3a8') + L([[0, -82], [0, -60]].map(t), 5, '#e0281a');
  // kundal (heavy gold rings with a gem drop)
  for (const s of [-1, 1]) g += `<circle cx="${hx + s * 138}" cy="${hy + 44}" r="19" fill="none" stroke="${C.gold}" stroke-width="9"/><circle cx="${hx + s * 138}" cy="${hy + 44}" r="19" fill="none" stroke="${INK}" stroke-width="2"/><circle cx="${hx + s * 138}" cy="${hy + 72}" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="2"/>`;
  g += crown(hx, hy);
  return g;
}
function crown(hx, hy) { // tiered kireeta: base band with gems, three filigree tiers, side flares, crest, pearl strings
  const t = T(hx, hy); let g = '';
  for (const s of [-1, 1]) { // side flares (makara-style curls)
    g += SO(cm([[s * 104, -112], [s * 122, -112], [s * 124, -58], [s * 113, -42], [s * 102, -58]], 6).map(t), C.gold, C.goldSh, -4, -3); // straight hanging drop by the temple
    g += `<circle cx="${hx + s * 113}" cy="${hy - 84}" r="6" fill="${C.gem2}" stroke="${INK}" stroke-width="2"/><circle cx="${hx + s * 113}" cy="${hy - 32}" r="7" fill="${C.pearl}" stroke="${INK}" stroke-width="2"/>`;
    for (let k = 0; k < 0; k++) g += `<circle cx="${hx + s * (152 + k * 2)}" cy="${hy - 10 + k * 16}" r="5" fill="${C.pearl}" stroke="${INK}" stroke-width="1.6"/>`; // pearl string
  }
  const tiers = [[96, -100, -142], [82, -142, -190], [64, -190, -240], [42, -240, -286]];
  for (const [w, y0, y1] of tiers) {
    const tp = cm([[-w, y0], [-w * 0.92, y1 + 6], [-w * 0.7, y1], [w * 0.7, y1], [w * 0.92, y1 + 6], [w, y0]], 4).map(t);
    g += SO(tp, C.gold, C.goldSh, -12, -6);
    for (let k = -2; k <= 2; k++) { const x = k * w * 0.36; g += L(catmull([[x - w * 0.14, y0 - 6], [x, y1 + 12], [x + w * 0.14, y0 - 6]].map(t), 6, false), 2.2, C.goldDk); } // filigree arches
    g += L([[-w * 0.95, y0 - 4], [w * 0.95, y0 - 4]].map(t), 3, C.goldDk);
  }
  g += SO(cm([[-12, -284], [12, -284], [18, -318], [0, -350], [-18, -318]], 6).map(t), C.gold, C.goldSh, -6, -4); // crest
  g += `<circle cx="${hx}" cy="${hy - 314}" r="8" fill="${C.gem}" stroke="${INK}" stroke-width="2"/>`;
  // base band with a gem row
  g += SO(cm([[-104, -92], [0, -110], [104, -92], [104, -116], [0, -132], [-104, -116]], 4).map(t), C.goldSh, C.goldDk, -6, -4);
  for (const x of [-80, -48, -16, 16, 48, 80]) g += `<circle cx="${hx + x}" cy="${hy - 112 + Math.abs(x) * 0.05}" r="${x === -16 || x === 16 ? 0 : 6}" fill="${C.pearl}" stroke="${INK}" stroke-width="1.6"/>`;
  g += `<path d="M${hx} ${hy - 150} l18 22 l-18 22 l-18 -22z" fill="${C.gem}" stroke="${INK}" stroke-width="3"/><circle cx="${hx - 5}" cy="${hy - 134}" r="4" fill="#fff" opacity="0.8"/>`;
  return g;
}

// ---------- gada and the gripping hand ----------
function gada(base, tip) {
  const a = Math.atan2(tip[1] - base[1], tip[0] - base[0]), len = Math.hypot(tip[0] - base[0], tip[1] - base[1]);
  const P = q => [base[0] + Math.cos(a) * q[0] - Math.sin(a) * q[1], base[1] + Math.sin(a) * q[0] + Math.cos(a) * q[1]];
  const c = P([len, 0]), r = 76; let o = '';
  o += SO([P([0, -17]), P([len - 60, -15]), P([len - 60, 15]), P([0, 17])], '#c4891a', '#8a5c0c', -4, -3);
  for (const q of [0.25, 0.5, 0.75]) o += L([P([(len - 60) * q, -17]), P([(len - 60) * q, 17])], 3, '#6a440a');
  { const pm = P([-14, 0]); o += `<circle cx="${pm[0]}" cy="${pm[1]}" r="26" fill="${C.gold}" stroke="${INK}" stroke-width="${LW}"/><circle cx="${pm[0] - 8}" cy="${pm[1] - 8}" r="5" fill="#fff4c0"/>`; }
  const hd = []; for (let k = 0; k < 28; k++) { const th = 2 * Math.PI * k / 28; hd.push([c[0] + Math.cos(th) * r, c[1] + Math.sin(th) * r]); }
  o += SO(hd, C.gold, C.goldSh, -20, -16);
  for (const k of [-0.5, 0, 0.5]) { const q = P([len + k * r, 0]); o += `<ellipse cx="${q[0]}" cy="${q[1]}" rx="${r * Math.sqrt(1 - k * k) * 0.24}" ry="${r * Math.sqrt(1 - k * k)}" transform="rotate(${a * 180 / Math.PI} ${q[0]} ${q[1]})" fill="none" stroke="${C.goldDk}" stroke-width="3.4"/>`; }
  const tp = P([len + r + 16, 0]); o += `<circle cx="${tp[0]}" cy="${tp[1]}" r="13" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`;
  return o + `<circle cx="${c[0] - r * 0.4}" cy="${c[1] - r * 0.42}" r="${r * 0.13}" fill="#fff4c0" opacity="0.85"/>`;
}
function grip(c, ang) { // fist round a shaft along `ang`: palm behind, four fingers wrapped in front, thumb over the index
  const R = q => [c[0] + Math.cos(ang) * q[0] - Math.sin(ang) * q[1], c[1] + Math.sin(ang) * q[0] + Math.cos(ang) * q[1]];
  let o = SO(cm([[-44, -40], [44, -40], [52, -8], [48, 40], [-40, 44], [-52, 8]].map(R), 6), C.skin, C.skinSh, -8, -6); // palm mass behind
  for (let k = 0; k < 4; k++) { const y0 = -34 + k * 19; o += SO(cm([[-30, y0], [36, y0 - 2], [48, y0 + 8], [40, y0 + 17], [-30, y0 + 17]].map(R), 5), C.skin, C.skinSh, -4, -3); } // fingers over the shaft
  for (let k = 0; k < 4; k++) o += L([R([30, -30 + k * 19]), R([34, -18 + k * 19])], 2.6, C.line); // knuckle creases
  o += SO(cm([[-30, -46], [16, -52], [44, -40], [52, -24], [36, -16], [6, -26], [-26, -28]].map(R), 6), '#de6a3c', C.skinSh, -5, -4) + L([R([40, -36]), R([48, -24])], 2.4, C.line) + `<ellipse cx="${R([42, -32])[0]}" cy="${R([42, -32])[1]}" rx="7" ry="5" fill="#f2b08a" stroke="${C.line}" stroke-width="1.6"/>` + L([R([8, -44]), R([12, -26])], 2.8, C.line); // thumb locked over the index, nail toward the viewer
  for (let k = 0; k < 4; k++) { const q = R([42, -26 + k * 19]); o += `<circle cx="${q[0]}" cy="${q[1]}" r="5" fill="#e77a4a" opacity="0.9"/>`; } // knuckle highlights
  { const k = R([-58, 0]); o = `<ellipse cx="${k[0]}" cy="${k[1]}" rx="13" ry="40" transform="rotate(${ang * 180 / Math.PI} ${k[0]} ${k[1]})" fill="${C.gold}" stroke="${INK}" stroke-width="3.2"/>` + o; } // kada wraps the wrist, behind the fist
  return o;
}
function hangingHand(w) { // relaxed open hand: heavy palm, four fingers grouped and gently curled, thumb along the front
  const R = q => [w[0] + q[0], w[1] + q[1]];
  let o = SO(cm([[-36, -4], [36, -4], [42, 46], [-40, 46]].map(R), 6), C.skin, C.skinSh, -8, -6);
  for (const [k, x, len] of [[0, -30, 44], [1, -12, 52], [2, 6, 50], [3, 24, 40]]) o += SO(cm([[x - 9, 40], [x + 9, 40], [x + 10, 40 + len * 0.7], [x + 4, 40 + len], [x - 6, 40 + len - 2], [x - 10, 40 + len * 0.6]].map(R), 5), C.skin, C.skinSh, -4, -3);
  o += SO(cm([[30, 6], [50, 22], [56, 50], [46, 62], [34, 40]].map(R), 5), C.skin, C.skinSh, -4, -3);
  return o + SO(cm([[-40, -22], [40, -22], [40, -2], [-40, -2]].map(R), 2), C.gold, C.goldSh, -6, -4);
}

// ---------- full figure ----------
function draw(o = {}) {
  const M = masses();
  const order = ['neck', 'traps', 'torso', 'deltL', 'deltR', 'uarmL', 'farmL', 'uarmR', 'legL', 'legR', 'footL', 'footR'];
  const tl = tailPath();
  // single outline around the union: all skin masses, dilated, in ink, behind
  const union = [tl, ...order.map(k => M[k])].map(p => `<path d="${E.poly(p)}Z"/>`).join('');
  let g = `<g fill="${INK}" filter="url(#hmOutline)">${union}</g>`;
  g += S(tl, C.skin, C.skinSh, -14, -8) + L(catmull([[300, 1110], [220, 1040], [212, 880], [246, 730]], 8, false), 2.4, C.skinDk);
  for (const k of order) g += S(M[k], C.skin, C.skinSh, k.startsWith('leg') ? -26 : -30, -14);
  // musculature (ink + shade), light from upper left
  for (const s of [-1, 1]) {
    g += L(catmull([[540, 600], [540 + s * 90, 664], [540 + s * 178, 650]], 8, false), 3.4, C.line);                       // pec lower edge
    g += fill(cm([[540 + s * 20, 656], [540 + s * 150, 664], [540 + s * 120, 690], [540 + s * 30, 684]].map(([x, y]) => [x, y]), 4), C.skinSh);
    g += L(catmull([[540 + s * 104, 712], [540 + s * 128, 760], [540 + s * 118, 800]], 6, false), 2.4, C.line);             // serratus
  }
  g += L([[540, 596], [540, 880]], 2.8, C.line);
  for (const y of [730, 778, 826]) for (const s of [-1, 1]) g += L(catmull([[540 + s * 8, y], [540 + s * 44, y - 6], [540 + s * 70, y + 2]], 4, false), 2.2, C.line); // abs
  g += L(catmull([[436, 500], [470, 470], [540, 460]], 6, false), 2.6, C.skinDk) + L(catmull([[644, 500], [610, 470], [540, 460]], 6, false), 2.6, C.skinDk); // trapezius
  g += L(catmull([[300, 700], [330, 760], [326, 820]], 6, false), 2.4, C.line) + L(catmull([[340, 836], [324, 900], [314, 960]], 5, false), 2.4, C.line) + L(catmull([[276, 860], [284, 930]], 4, false), 2.2, C.line); // biceps, forearm
  g += L(catmull([[300, 640], [340, 690], [390, 660]], 6, false), 2.4, C.line) + L(catmull([[700, 660], [740, 690], [780, 640]], 6, false), 2.4, C.line); // deltoid caps
  g += L(catmull([[770, 740], [800, 790], [830, 820]], 6, false), 2.4, C.line);
  for (const s of [-1, 1]) { const x = s < 0 ? 470 : 610; g += `<ellipse cx="${x}" cy="1262" rx="30" ry="22" fill="${C.skinSh}" opacity="0.55"/>` + L(catmull([[x - 30, 1250], [x, 1286], [x + 30, 1250]], 6, false), 2.8, C.line) + L(catmull([[x - s * 40, 1320], [x - s * 52, 1380], [x - s * 40, 1440]], 5, false), 2.4, C.line) + L(catmull([[x + s * 10, 1300], [x + s * 30, 1360], [x + s * 22, 1440]], 6, false), 2.6, C.line) + L(catmull([[x - s * 22, 1330], [x - s * 30, 1400]], 4, false), 2.2, C.line); } // knee, calf heads
  for (const s of [-1, 1]) for (const [k, dx, y] of [[0, 0, 1726], [1, 16, 1722], [2, 30, 1716], [3, 42, 1708]]) { const x0 = s < 0 ? 398 + dx : 682 - dx; g += `<ellipse cx="${x0}" cy="${y + 10}" rx="${k ? 7 : 10}" ry="${k ? 8 : 9}" fill="${C.skin}" stroke="${C.line}" stroke-width="2.2"/>`; } // toes
  // dhoti: knee length, kachha front fall, red border, folded waistband with knot
  g += SO(cm([[408, 884], [672, 884], [726, 1000], [736, 1190], [636, 1236], [562, 1180], [540, 1110], [518, 1180], [444, 1236], [344, 1190], [354, 1000]], 8), C.cloth, C.clothSh, -28, -10);
  g += SO(cm([[514, 900], [566, 900], [562, 1120], [540, 1148], [518, 1120]], 6), C.cloth, C.clothSh, -6, -4);
  for (const x of [526, 540, 554]) g += L([[x, 910], [x, 1124]], 2.2, C.fold);
  for (const f of [[[430, 920], [392, 1150]], [[650, 920], [690, 1150]], [[600, 960], [612, 1120]], [[480, 960], [468, 1120]]]) g += L(catmull(f, 4, false), 2.4, C.fold);
  g += L(catmull([[350, 1186], [444, 1230]], 4, false), 8, C.border) + L(catmull([[636, 1230], [732, 1186]], 4, false), 8, C.border);
  g += SO(cm([[402, 866], [540, 852], [678, 866], [678, 908], [540, 894], [402, 908]], 6), C.border, '#8e1a10', -6, -4);
  g += SO(cm([[610, 896], [652, 890], [660, 956], [630, 990], [612, 952]], 6), C.border, '#8e1a10', -4, -3); // sash knot tail
  // moonj janeu: his left shoulder to his right hip
  const jn = catmull([[652, 530], [606, 640], [500, 780], [420, 880]], 8, false); g += L(jn, 11) + ink(jn, 6, { color: '#f6e7b8', taper: [0.05, 0.05], amp: 0.1 });
  // necklace: gold torque + marigold mala
  g += SO(cm([[452, 520], [540, 566], [628, 520], [618, 506], [540, 546], [462, 506]], 6), C.gold, C.goldSh, -6, -4);
  for (let i = 0; i <= 16; i++) { const a = Math.PI * (0.16 + 0.68 * i / 16), x = 540 - Math.cos(a) * 136, y = 548 + Math.sin(a) * 120; g += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="13" fill="${i % 2 ? '#f39a2b' : '#f7c531'}" stroke="${INK}" stroke-width="2.4"/>`; }
  // armlets (bajuband)
  g += clipped(M.uarmL, fill(cm([[240, 722], [400, 732], [400, 756], [240, 748]], 4), C.gold) + L(catmull([[240, 722], [320, 730], [400, 732]], 4, false), 2.6) + L(catmull([[240, 748], [320, 756], [400, 756]], 4, false), 2.6));
  g += clipped(M.uarmR, fill(cm([[700, 724], [880, 704], [884, 728], [704, 750]], 4), C.gold) + L(catmull([[700, 724], [790, 712], [880, 704]], 4, false), 2.6) + L(catmull([[704, 750], [794, 738], [884, 728]], 4, false), 2.6)); // bajuband wraps the arm
  // hanging hand
  g += hangingHand([318, 1010]);
  // head
  g += L(catmull([[500, 440], [512, 500]], 4, false), 2.4, C.skinDk) + L(catmull([[580, 440], [568, 500]], 4, false), 2.4, C.skinDk); // neck cords
  g += `<g transform="translate(0 ${-(o.breath || 0)}) rotate(${o.headRot || 0} 540 470)">` + head(540, 330, o) + '</g>';
  // gada over the shoulder: handle through the fist at the shoulder, head behind and above the shoulder
  const H = [704, 716], TOP = [800, 360], a = Math.atan2(TOP[1] - H[1], TOP[0] - H[0]);
  const base = [H[0] - Math.cos(a) * 56, H[1] - Math.sin(a) * 56];
  g += S(M.farmR, C.skin, C.skinSh, -20, -12) + inkLoop(M.farmR, LW) + L(catmull([[800, 820], [770, 770], [740, 740]], 4, false), 2.2, C.line);
  g += gada(base, TOP);  // shaft runs from the fist up across the trapezius; head rests behind the shoulder
  g += grip(H, a - Math.PI / 2);
  return g;
}
const DEFS = `<filter id="hmOutline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="4.5" result="d"/><feFlood flood-color="${INK}"/><feComposite in2="d" operator="in"/></filter>`;
module.exports = { draw, DEFS, C, grip };
