// Hand-drawn actors for the "stuck since July" cards (owner 1 Dec 2026, 12:13 IST: a different character per card,
// perfect attire, background and card set). Waist-up figures, natural proportions, Indian comic-ink line: one blended
// silhouette with a single outer outline (no cut-out limbs), form shade from the upper left, tapered ink detail lines.
// actor(spec, o) draws around (0,0) = middle of the shoulder line; head above, waist about y 330.
const E = require('./engine');
const { catmull, mirror, ink, fill, clipped, lerp } = E;
const INK = E.INK;
const cm = (p, n = 8) => catmull(p, n, true);
const L = (pts, w, col = INK) => ink(pts, w, { color: col, taper: [0.25, 0.3], amp: 0.35 });
const S = (pts, col, shc, dx = -16, dy = -10) => fill(pts, shc) + clipped(pts, fill(pts.map(([x, y]) => [x + dx, y + dy]), col));
const tube = (pts, r0, r1) => {
  const c = catmull(pts, 8, false), Lp = [], Rp = [];
  for (let i = 0; i < c.length; i++) { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1, r = r0 + (r1 - r0) * i / (c.length - 1);
    Lp.push([c[i][0] - dy / n * r, c[i][1] + dx / n * r]); Rp.push([c[i][0] + dy / n * r, c[i][1] - dx / n * r]); }
  return Lp.concat(Rp.reverse());
};
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16); const f = (v) => Math.max(0, Math.min(255, Math.round(v * k))); return '#' + [n >> 16, (n >> 8) & 255, n & 255].map(f).map(v => v.toString(16).padStart(2, '0')).join(''); };

// ---------- head ----------
function head(sp, o) {
  const skin = sp.skin, skSh = shade(skin, 0.78), hairC = sp.hairC || '#15100c';
  const w = sp.female ? 0.94 : 1, jaw = sp.age === 'mid' ? 1.04 : 1;
  const faceP = cm(mirror([[0, -116], [60 * w, -106], [82 * w, -48], [80 * w, 10], [70 * w * jaw, 60], [44 * w * jaw, 98], [0, 114]]), 8);
  const neck = cm([[-24, 86], [24, 86], [30, 150], [-30, 150]], 4);
  let mass = fill(faceP, '#000') + fill(neck, '#000'), d = S(neck, skin, skSh, -8, -4);
  // hair behind (long hair, bun)
  if (sp.hair === 'long') { const hb = cm(mirror([[0, -130], [92, -96], [104, 20], [110, 150], [86, 190], [0, 170]]), 8); mass += fill(hb, '#000'); d += fill(hb, hairC); }
  if (sp.hair === 'bun') { mass += `<circle cx="0" cy="-128" r="40" fill="#000"/>`; d += `<circle cx="0" cy="-128" r="38" fill="${hairC}"/>`; }
  d += S(faceP, skin, skSh, -12, -6);
  for (const s of [-1, 1]) { const ear = cm([[s * 78, -12], [s * 96, -20], [s * 98, 20], [s * 80, 30]], 6); mass += fill(ear, '#000'); d += fill(ear, skSh); }
  if (sp.female) for (const s of [-1, 1]) d += `<circle cx="${s * 92}" cy="${36}" r="6" fill="#e3b13a" stroke="${INK}" stroke-width="2"/>`;
  // hair front
  const HF = {
    short: [[0, -142], [70, -128], [92, -64], [88, -26], [74, -60], [36, -92], [0, -96]],
    side: [[0, -146], [76, -126], [94, -60], [88, -20], [72, -66], [-10, -84], [-60, -92]],
    long: [[0, -134], [72, -120], [96, -50], [92, 10], [78, -40], [40, -88], [0, -92]],
    bun: [[0, -134], [72, -118], [94, -52], [90, -10], [76, -46], [40, -86], [0, -90]],
    elder: [[0, -122], [66, -114], [92, -60], [90, -20], [76, -50], [40, -86], [0, -88]],
  }[sp.hair || 'short'];
  const hf = sp.hair === 'side' ? cm(HF.concat([[-88, -40], [-92, -86], [-60, -126]]), 8) : cm(mirror(HF), 8);
  mass += fill(hf, '#000'); d += fill(hf, hairC) + L(catmull([[-30, -120], [10, -128], [50, -112]], 6, false), 2.4, shade(hairC, 2.4));
  if (sp.hair === 'elder' || sp.grey) for (const s of [-1, 1]) d += fill(cm([[s * 80, -66], [s * 92, -36], [s * 88, -14], [s * 76, -44]], 4), '#a8a8a8');
  if (sp.bindi) d += `<circle cx="0" cy="-46" r="5" fill="#b3122a"/>`;
  // eyes, both lids, brows
  const open = o.eye ?? 1, worry = o.worry ?? 0.6, look = o.look || 0, lookY = o.lookY || 0;
  for (const s of [-1, 1]) {
    const ex = s * 33, ey = -12, ew = sp.female ? 20 : 18;
    const al = cm([[ex - ew, ey + 2], [ex - ew * 0.4, ey - 9], [ex + ew * 0.5, ey - 8], [ex + ew, ey + 1], [ex + ew * 0.4, ey + 8], [ex - ew * 0.4, ey + 8]], 6);
    const lidY = ey - 10 + 18 * (1 - open);
    d += fill(al, '#f3ede2') + clipped(al, `<circle cx="${ex + look}" cy="${ey + 1 + lookY}" r="7.6" fill="#3a2414"/><circle cx="${ex + look}" cy="${ey + 1 + lookY}" r="3.4" fill="#0c0603"/><circle cx="${ex + look + 3}" cy="${ey - 2 + lookY}" r="1.6" fill="#fff"/><rect x="${ex - ew - 4}" y="${ey - 24}" width="${2 * ew + 8}" height="${lidY - ey + 24}" fill="${skSh}"/>`);
    d += L([[ex - ew - 2, ey + 2], [ex - ew * 0.3, lidY - 1], [ex + ew * 0.4, lidY - 1], [ex + ew + 2, ey + 1]], sp.female ? 4.6 : 3.8, INK);
    d += L(ink && [[ex + s * 24, ey - 24], [ex + s * 2, ey - 30], [ex - s * 20, ey - 26 - 9 * worry]], sp.female ? 4.5 : 6.5, hairC);
    d += L([[ex - ew * 0.6, ey + 12], [ex + ew * 0.5, ey + 12]], 1.6, skSh); // lower lid / tired line
    if (sp.glasses) d += `<ellipse cx="${ex}" cy="${ey}" rx="25" ry="20" fill="#ffffff" fill-opacity="0.08" stroke="#1e1e1e" stroke-width="4"/>`;
  }
  if (sp.glasses) d += L([[-8, -12], [8, -12]], 4, '#1e1e1e');
  d += L([[0, -2], [-8, 38], [6, 44]], 3, skSh);
  if (sp.moustache) d += L([[-28, 62], [-12, 57], [0, 59], [12, 57], [28, 62]], 5.5, sp.grey ? '#9a9a9a' : hairC);
  if (sp.beard) d += fill(cm([[-70, 40], [-40, 96], [0, 116], [40, 96], [70, 40], [56, 80], [0, 100], [-56, 80]], 6), shade(hairC, 1.6)) ;
  const sm = o.smile || 0;
  d += L([[-18, 80 - 4 * sm], [0, 82 + 6 * sm - 3 * (1 - sm)], [18, 80 - 4 * sm]], 3.4, sp.female ? '#9a3a3a' : '#5a2416');
  return { mass, d };
}

// ---------- body and attire ----------
function body(sp) {
  const A = sp.attire, c1 = sp.c1, c2 = sp.c2 || '#ffffff';
  const torso = cm([[-160, 6], [-120, -32], [-50, -42], [50, -42], [120, -32], [160, 6], [172, 90], [164, 360], [-164, 360], [-172, 90]], 6);
  let mass = fill(torso, '#000'), d = '';
  if (A === 'shirt' || A === 'blazer' || A === 'hoodie') d += S(torso, A === 'blazer' ? c1 : A === 'hoodie' ? c1 : c1, shade(c1, 0.8), -28, -10);
  if (A === 'shirt') { d += L([[-46, -40], [0, 20], [46, -40]], 4, shade(c1, 0.6)) + L([[0, 20], [0, 360]], 2.5, shade(c1, 0.65)); for (const y of [60, 130, 200, 270]) d += `<circle cx="6" cy="${y}" r="4" fill="${shade(c1, 0.7)}"/>`;
    if (sp.tie) d += S(cm([[-12, -26], [12, -26], [20, 220], [0, 250], [-20, 220]], 4), sp.tie, shade(sp.tie, 0.7), -6, -4) + L([[-12, -26], [0, -10], [12, -26]], 3, INK); }
  if (A === 'blazer') { const sh = cm([[-50, -42], [50, -42], [36, 40], [0, 150], [-36, 40]], 4); d += S(sh, c2, shade(c2, 0.85), -6, -4);
    if (sp.tie) d += S(cm([[-10, -30], [10, -30], [16, 120], [0, 146], [-16, 120]], 4), sp.tie, shade(sp.tie, 0.7), -4, -3);
    for (const s of [-1, 1]) d += S(cm([[s * 50, -42], [s * 30, 60], [s * 4, 160], [s * 60, 60], [s * 96, -20]], 4), shade(c1, 1.12), shade(c1, 0.85), -6, -4) + L([[s * 50, -42], [s * 30, 60], [s * 4, 160]], 3.5, INK);
    d += `<circle cx="0" cy="200" r="6" fill="${shade(c1, 0.6)}"/>`; }
  if (A === 'hoodie') { d += S(cm([[-110, -36], [0, 30], [110, -36], [90, -60], [0, -10], [-90, -60]], 6), shade(c1, 0.9), shade(c1, 0.7), -6, -4);
    d += L([[-24, 10], [-28, 120]], 3, '#eee') + L([[24, 10], [28, 120]], 3, '#eee'); }
  if (A === 'kurta' || A === 'nehru') { d += S(torso, c1, shade(c1, 0.82), -28, -10) + L([[-26, -42], [0, -30], [26, -42]], 4, shade(c1, 0.6)) + L([[0, -30], [0, 150]], 3, shade(c1, 0.6));
    for (const y of [10, 60, 110]) d += `<circle cx="6" cy="${y}" r="4" fill="${sp.trim || shade(c1, 0.6)}"/>`;
    if (A === 'nehru') for (const s of [-1, 1]) { const v = cm([[s * 40, -40], [s * 130, -24], [s * 160, 8], [s * 164, 360], [s * 10, 360], [s * 12, 20]], 4); mass += fill(v, '#000'); d += S(v, c2, shade(c2, 0.75), -10, -6) + L([[s * 30, -38], [s * 10, 30], [s * 10, 360]], 3, INK) + `<circle cx="${s * 22}" cy="${s < 0 ? 90 : 9999}" r="5" fill="#e3b13a"/>`; } }
  if (A === 'salwar') { d += S(torso, c1, shade(c1, 0.8), -28, -10) + L([[-36, -40], [0, 24], [36, -40]], 4, sp.trim || shade(c1, 0.6));
    const dp = cm([[-150, -24], [-90, 40], [40, 120], [170, 60], [166, 110], [40, 170], [-110, 90], [-168, 30]], 6); d += S(dp, c2, shade(c2, 0.8), -8, -6) + L(catmull([[-150, -24], [-90, 40], [40, 120], [170, 60]], 8, false), 3, shade(c2, 0.6)); }
  if (A === 'saree') { d += S(torso, c1, shade(c1, 0.82), -28, -10) + L([[-36, -40], [0, 10], [36, -40]], 4, sp.trim || '#e3b13a');
    const pl = cm([[60, -40], [130, -32], [168, 10], [174, 360], [60, 360], [-60, 180], [-30, 60]], 6); mass += fill(pl, '#000'); d += S(pl, c2, shade(c2, 0.8), -12, -6) + L(catmull([[60, -40], [-30, 60], [-60, 180], [60, 360]], 8, false), 7, sp.trim || '#e3b13a'); }
  if (sp.lanyard) d += L(catmull([[-56, -40], [-20, 90], [0, 140]], 6, false), 4, sp.lanyard) + L(catmull([[56, -40], [20, 90], [0, 140]], 6, false), 4, sp.lanyard) + `<rect x="-26" y="140" width="52" height="70" rx="6" fill="#fff" stroke="${INK}" stroke-width="3"/><rect x="-16" y="152" width="32" height="26" fill="#9bb3d8"/><rect x="-16" y="186" width="32" height="5" fill="#666"/>`;
  return { mass, d };
}

// arms: pose 'desk' (forearms on a desk at y 300), 'hold' (both hands hold an object at chest, pt), 'phone' (right hand
// holds phone at chest, left on desk), 'sideL'/'sideR' arms hanging (for couples), 'clasp' (hands together low)
function arms(sp, pose, o) {
  const sleeve = sp.sleeve || sp.c1, slSh = shade(sleeve, 0.8), skin = sp.skin, skSh = shade(skin, 0.78);
  const bare = sp.bareForearm; let mass = '', d = '', front = '';
  const one = (s, el, hand, handShape = 'fist') => {
    const sh = [s * 140, 8];
    const up = tube([sh, [(sh[0] + el[0]) / 2 + s * 14, (sh[1] + el[1]) / 2], el], 40, 32), fo = tube([el, [(el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2 + 6], hand], 31, 24);
    const hp = handShape === 'flat' ? cm([[-30, -14], [26, -16], [34, 6], [24, 18], [-28, 16]].map(([x, y]) => [hand[0] + s * x * -1, hand[1] + y]), 6)
      : cm([[-24, -20], [22, -22], [30, 8], [10, 28], [-22, 22]].map(([x, y]) => [hand[0] + x, hand[1] + y]), 6);
    mass += fill(up, '#000') + fill(fo, '#000') + fill(hp, '#000');
    d += S(up, sleeve, slSh, -10, -6) + S(fo, bare ? skin : sleeve, bare ? skSh : slSh, -8, -4);
    if (!bare) d += L([[el[0] + (hand[0] - el[0]) * 0.72 - 20, el[1] + (hand[1] - el[1]) * 0.72 - 18], [el[0] + (hand[0] - el[0]) * 0.72 + 20, el[1] + (hand[1] - el[1]) * 0.72 + 18]], 3, INK); // cuff
    front += S(hp, skin, skSh, -6, -4) + L([[hand[0] - 10, hand[1] - 4], [hand[0] + 10, hand[1] - 6]], 1.8, skSh);
  };
  if (pose === 'desk') { one(-1, [-190, 300], [-60, 300], 'flat'); one(1, [190, 300], [60, 300], 'flat'); }
  if (pose === 'hold') { const p = o.pt || [0, 170], hw = o.hw || 112; one(-1, [-176, 250], [p[0] - hw, p[1] + 40]); one(1, [176, 250], [p[0] + hw, p[1] + 40]); }
  if (pose === 'phone') { one(-1, [-190, 300], [-60, 300], 'flat'); one(1, [150, 270], [40, 230]); }
  if (pose === 'chin') { one(-1, [-190, 300], [-60, 300], 'flat'); one(1, [130, 300], [36, -40]); }
  if (pose === 'side') { one(-1, [-176, 220], [-170, 380]); one(1, [176, 220], [170, 380]); }
  if (pose === 'clasp') { one(-1, [-170, 240], [-14, 300]); one(1, [170, 240], [14, 300]); }
  return { mass, d, front };
}

function actor(sp, o = {}) {
  const H = head(sp, o), B = body(sp), A = arms(sp, o.pose || 'desk', o);
  const hr = o.headRot || 0, hy = -150 + (o.headDrop || 0);
  const hg = (x) => `<g transform="translate(0 ${hy}) rotate(${hr} 0 120)">${x}</g>`;
  const sil = `<g filter="url(#acOutline)">${B.mass}${hg(H.mass)}${A.mass}</g>`;
  return sil + B.d + hg(H.d) + A.d + (o.prop || '') + A.front;
}
const DEFS = `<filter id="acOutline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="4" result="d"/><feFlood flood-color="${INK}"/><feComposite in2="d" operator="in"/></filter>`;
module.exports = { actor, DEFS, shade, L, S, cm };
