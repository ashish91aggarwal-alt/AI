// Hand-drawn actors for the "stuck since July" cards (owner 1 Dec 2026, 12:13 IST: a different character per card,
// perfect attire, background and card set). Waist-up figures, natural proportions, Indian comic-ink line like the approved
// Shani dev and Hanuman ji: one blended silhouette with a single outer outline, varying-weight ink on the inner forms
// (arms, collars, folds), real forearms out of the sleeves and fingered hands that grip the props.
// v2 (art review 6/10): worry that reads on a phone (raised, pinched inner brows, mouth corners down), women's hair with
// hairline, parting and bun or braid, collared shirts, hands with fingers and thumbs.
// actor(spec, o) draws around (0,0) = middle of the shoulder line; head above, waist about y 330.
const E = require('./engine');
const { catmull, mirror, ink, inkLoop, fill, clipped } = E;
const INK = E.INK;
const cm = (p, n = 8) => catmull(p, n, true);
const L = (pts, w, col = INK) => ink(pts, w, { color: col, taper: [0.25, 0.3], amp: 0.35 });
const S = (pts, col, shc, dx = -16, dy = -10) => fill(pts, shc) + clipped(pts, fill(pts.map(([x, y]) => [x + dx, y + dy]), col));
const SO = (pts, col, shc, w = 3.6, dx, dy) => S(pts, col, shc, dx, dy) + inkLoop(pts, w);
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16); const f = (v) => Math.max(0, Math.min(255, Math.round(v * k))); return '#' + [n >> 16, (n >> 8) & 255, n & 255].map(f).map(v => v.toString(16).padStart(2, '0')).join(''); };
function tube(pts, r0, r1) { // limb mass along joint points; returns polygon and both side lines
  const c = catmull(pts, 8, false), a = [], b = [];
  for (let i = 0; i < c.length; i++) { const p = c[Math.max(0, i - 1)], q = c[Math.min(c.length - 1, i + 1)], dx = q[0] - p[0], dy = q[1] - p[1], n = Math.hypot(dx, dy) || 1, r = r0 + (r1 - r0) * i / (c.length - 1);
    a.push([c[i][0] - dy / n * r, c[i][1] + dx / n * r]); b.push([c[i][0] + dy / n * r, c[i][1] - dx / n * r]); }
  return { poly: a.concat(b.slice().reverse()), a, b };
}
const rot = (c, ang) => q => [c[0] + Math.cos(ang) * q[0] - Math.sin(ang) * q[1], c[1] + Math.sin(ang) * q[0] + Math.cos(ang) * q[1]];

// ---------- hands (all with fingers; ang turns the hand, s mirrors it) ----------
function hand(kind, c, s, skin, ang = 0) {
  const sh = shade(skin, 0.8), M = q => [q[0] * s, q[1]], R = (q) => rot(c, ang)(M(q));
  const P = (pts, n = 5) => cm(pts.map(R), n);
  let back = '', front = '', mass = '';
  if (kind === 'edge') { // holds a sheet by its side edge: hand beside the edge, fingers behind the sheet, thumb pressed on the front
    const palm = P([[-6, -34], [26, -38], [44, -10], [40, 30], [14, 40], [-8, 20]]);
    mass += fill(palm, '#000'); back += SO(palm, skin, sh, 3.4, -5, -3);
    for (let k = 0; k < 3; k++) back += L([R([30, -22 + k * 16]), R([42, -20 + k * 16])], 2, sh);
    const th = P([[-2, -34], [-30, -40], [-56, -32], [-60, -20], [-32, -18], [-2, -20]]);
    for (let k = 0; k < 3; k++) front += SO(P([[-2, -16 + k * 15], [-16, -18 + k * 15], [-20, -10 + k * 15], [-14, -3 + k * 15], [-2, -4 + k * 15]], 4), skin, sh, 2, -2, -1); // fingertips curl round the edge onto the front
    front += SO(th, skin, sh, 3.2, -3, -2) + `<ellipse cx="${R([-50, -27])[0]}" cy="${R([-50, -27])[1]}" rx="7" ry="5" fill="${shade(skin, 1.15)}" stroke="${INK}" stroke-width="1.4"/>`;
  }
  if (kind === 'flat') { // resting palm-down on the desk, fingers pointing inward, thumb tucked toward the body
    const palm = P([[-34, -26], [18, -30], [30, 12], [-30, 18]]); mass += fill(palm, '#000'); back += SO(palm, skin, sh, 3.4, -5, -3);
    for (let k = 0; k < 4; k++) { const y = -24 + k * 12; const f = P([[24, y], [62 - k * 4, y - 1], [68 - k * 4, y + 5], [62 - k * 4, y + 11], [24, y + 10]], 4); mass += fill(f, '#000'); back += SO(f, skin, sh, 2.4, -3, -2); }
    const th = P([[-6, 14], [24, 22], [40, 32], [34, 40], [6, 32]], 4); mass += fill(th, '#000'); back += SO(th, skin, sh, 2.4, -3, -2);
  }
  if (kind === 'fist') { // fist: knuckles toward the viewer (chin rest, clasped)
    const palm = P([[-34, -30], [34, -32], [40, 26], [-30, 30]]); mass += fill(palm, '#000'); back += SO(palm, skin, sh, 3.4, -5, -3);
    for (let k = 0; k < 4; k++) { const x = -26 + k * 17; const f = P([[x - 8, -40], [x + 8, -40], [x + 9, -14], [x - 8, -14]], 4); back += SO(f, skin, sh, 2.4, -2, -2); }
    const th = P([[-36, -6], [-12, -18], [16, -14], [14, -4], [-28, 8]], 4); back += SO(th, skin, sh, 2.6, -2, -2);
  }
  if (kind === 'hang') { // relaxed hanging hand: fingers grouped and gently curled, thumb forward
    const palm = P([[-26, -6], [26, -6], [30, 40], [-28, 40]]); mass += fill(palm, '#000'); back += SO(palm, skin, sh, 3.2, -5, -3);
    for (let k = 0; k < 4; k++) { const x = -20 + k * 13, len = [34, 40, 38, 30][k]; const f = P([[x - 6, 36], [x + 6, 36], [x + 7, 36 + len * 0.7], [x + 2, 36 + len], [x - 5, 36 + len - 2], [x - 7, 36 + len * 0.6]], 4); back += SO(f, skin, sh, 2.2, -2, -2); }
    const th = P([[-24, 4], [-40, 22], [-42, 44], [-32, 48], [-24, 28]], 4); back += SO(th, skin, sh, 2.4, -2, -2);
  }
  if (kind === 'phone') { // holds a phone from below: fingers wrap the far edge, thumb on the near edge (phone drawn between)
    for (let k = 0; k < 3; k++) { const y = -10 + k * 18; front += SO(P([[70, y], [84, y - 2], [88, y + 7], [82, y + 14], [70, y + 14]], 4), skin, sh, 2.4, -2, -2); }
    front += SO(P([[-62, 16], [-80, -4], [-84, -24], [-74, -28], [-64, -8]], 4), skin, sh, 2.6, -2, -2);
    const pb = P([[-66, 8], [76, 8], [80, 60], [-60, 64]]); mass += fill(pb, '#000'); back += SO(pb, skin, sh, 3.4, -5, -3);
  }
  return { back, front, mass };
}

// ---------- head ----------
function head(sp, o) {
  const skin = sp.skin, skSh = shade(skin, 0.78), hairC = sp.hairC || '#15100c', hl = shade(hairC, 3.2);
  const w = sp.female ? 0.94 : 1, jaw = sp.age === 'mid' ? 1.05 : 1;
  const faceP = cm(mirror([[0, -116], [60 * w, -106], [82 * w, -48], [80 * w, 10], [70 * w * jaw, 60], [44 * w * jaw, 98], [0, 114]]), 8);
  const neck = cm([[-24, 86], [24, 86], [30, 150], [-30, 150]], 4);
  let mass = fill(faceP, '#000') + fill(neck, '#000'), d = S(neck, skin, skSh, -8, -4) + L([[-22, 100], [-26, 146]], 2.4, skSh);
  if (sp.hair === 'bun') { mass += `<circle cx="0" cy="-128" r="42" fill="#000"/>`; d += `<circle cx="0" cy="-128" r="40" fill="${hairC}"/>` + L(catmull([[-26, -140], [0, -152], [26, -140]], 6, false), 2.4, hl); }
  if (sp.hair === 'braid') { // plait falls over the left shoulder
    for (let k = 0; k < 6; k++) { const p = [-96 - k * 4, 40 + k * 34]; const seg = cm([[p[0] - 18, p[1] - 18], [p[0] + 18, p[1] - 14], [p[0] + 14, p[1] + 18], [p[0] - 16, p[1] + 16]], 5); mass += fill(seg, '#000'); d += SO(seg, hairC, shade(hairC, 0.7), 2.6, -3, -2); }
  }
  d += S(faceP, skin, skSh, -12, -6) + inkLoop(faceP, 3.6);
  for (const s of [-1, 1]) { const ear = cm([[s * 78, -12], [s * 96, -20], [s * 98, 20], [s * 80, 30]], 6); mass += fill(ear, '#000'); d += SO(ear, skin, skSh, 2.6, -3, -2) + L([[s * 86, -8], [s * 90, 14]], 1.8, skSh); }
  if (sp.female) for (const s of [-1, 1]) d += `<circle cx="${s * 92}" cy="${36}" r="6" fill="#e3b13a" stroke="${INK}" stroke-width="2"/>`;
  // hair front: women get a middle parting with the hairline visible, pulled back to a bun or braid
  let hf;
  if (sp.female) hf = cm([[0, -124], [-20, -128], [-62, -112], [-90, -62], [-92, -10], [-80, -6], [-74, -52], [-50, -86], [-8, -104], [0, -96], [8, -104], [50, -86], [74, -52], [80, -6], [92, -10], [90, -62], [62, -112], [20, -128]], 8);
  else if (sp.hair === 'side') hf = cm([[0, -146], [76, -126], [94, -60], [88, -20], [74, -64], [20, -90], [-40, -92], [-74, -64], [-88, -20], [-94, -70], [-64, -126]], 8);
  else hf = cm(mirror([[0, -142], [70, -128], [92, -64], [88, -26], [74, -60], [36, -92], [0, -96]]), 8);
  mass += fill(hf, '#000'); d += fill(hf, hairC) + inkLoop(hf, 3);
  d += sp.female ? L(catmull([[-10, -120], [-44, -104], [-70, -70]], 6, false), 2.4, hl) + L(catmull([[10, -120], [44, -104], [70, -70]], 6, false), 2.4, hl)
    : L(catmull([[-40, -118], [10, -128], [56, -110]], 6, false), 2.6, hl) + L(catmull([[-50, -100], [-10, -112], [30, -106]], 6, false), 1.8, hl);
  if (sp.grey) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) d += L(catmull([[s * (70 + k * 6), -84 + k * 10], [s * (82 + k * 4), -54 + k * 10], [s * (84 + k * 2), -26 + k * 6]], 5, false), 3, '#b9b9b9'); // grey streaks at the temples, inside the hairline
  if (sp.bindi) d += `<circle cx="0" cy="-48" r="5.5" fill="#b3122a"/>`;
  // eyes: both lids; brows with raised, pinched inner ends for worry
  const open = o.eye ?? 0.8, worry = o.worry ?? 0.8, look = o.look || 0, lookY = o.lookY || 0;
  for (const s of [-1, 1]) {
    const ex = s * 33, ey = -12, ew = sp.female ? 20 : 18;
    const al = cm([[ex - ew, ey + 2], [ex - ew * 0.4, ey - 9], [ex + ew * 0.5, ey - 8], [ex + ew, ey + 1], [ex + ew * 0.4, ey + 8], [ex - ew * 0.4, ey + 8]], 6);
    const lidY = ey - 10 + 18 * (1 - open);
    d += fill(al, '#f3ede2') + clipped(al, `<circle cx="${ex + look}" cy="${ey + 2 + lookY}" r="7.8" fill="#3a2414"/><circle cx="${ex + look}" cy="${ey + 2 + lookY}" r="3.5" fill="#0c0603"/><circle cx="${ex + look + 3}" cy="${ey - 1 + lookY}" r="1.7" fill="#fff"/><path d="M${ex - ew - 4} ${ey - 24} L${ex + ew + 4} ${ey - 24} L${ex + ew + 4} ${lidY + (s > 0 ? -3 : 3) * worry} L${ex - ew - 4} ${lidY - (s > 0 ? -3 : 3) * worry}Z" fill="${skSh}"/>`);
    d += L([[ex - ew - 2, ey + 2], [ex - ew * 0.3, lidY - 1], [ex + ew * 0.4, lidY - 1], [ex + ew + 2, ey + 1]], sp.female ? 4.8 : 4, INK);
    if (sp.female) d += L([[ex + s * ew, ey], [ex + s * (ew + 8), ey - 5]], 2.6, INK);
    // brow: outer end level, inner end lifted and pulled toward the nose
    d += L([[ex + s * 26, ey - 22], [ex + s * 6, ey - 28 - 6 * worry], [ex - s * 16, ey - 30 - 16 * worry]], sp.female ? 5 : 7, hairC);
    d += L([[ex - ew * 0.6, ey + 13], [ex + ew * 0.5, ey + 13]], 1.6, skSh);
    if (sp.glasses) d += `<ellipse cx="${ex}" cy="${ey}" rx="25" ry="20" fill="#ffffff" fill-opacity="0.08" stroke="#1e1e1e" stroke-width="4"/>`;
  }
  if (worry > 0.5) d += L([[-6, -46], [-4, -34]], 2, skSh) + L([[6, -46], [4, -34]], 2, skSh); // crease between the brows
  if (sp.glasses) d += L([[-8, -12], [8, -12]], 4, '#1e1e1e') + L([[-58, -14], [-84, -18]], 3, '#1e1e1e') + L([[58, -14], [84, -18]], 3, '#1e1e1e');
  d += L([[2, -4], [-8, 38], [6, 44]], 3.2, skSh) + L([[-10, 46], [-4, 48]], 2, INK) + L([[10, 46], [4, 48]], 2, INK);
  if (sp.moustache) d += fill(cm([[-32, 64], [-14, 56], [0, 59], [14, 56], [32, 64], [16, 64], [0, 66], [-16, 64]], 5), sp.grey ? '#8a8a8a' : hairC);
  if (sp.beard) { const bd = cm([[-80, 10], [-70, 64], [-40, 102], [0, 118], [40, 102], [70, 64], [80, 10], [66, 50], [30, 74], [0, 70], [-30, 74], [-66, 50]], 7); d += `<path d="${'M' + bd.map(p => p.join(' ')).join(' L') + 'Z'}" fill="${hairC}" opacity="0.72"/>` + fill(cm([[-30, 60], [-12, 56], [0, 58], [12, 56], [30, 60], [14, 64], [0, 66], [-14, 64]], 5), hairC); }
  // mouth: corners turned down for worry
  const sm = o.smile || 0, dn = 7 * worry - 16 * sm;
  if (sm > 0.5) { // a real smile: open curve, teeth line, cheeks lifted, eye crinkles
    d += `<path d="M-26 ${80 - 6 * sm} Q0 ${98 + 8 * sm} 26 ${80 - 6 * sm} Q0 ${88 + 2 * sm} -26 ${80 - 6 * sm}Z" fill="#7a2418" stroke="${INK}" stroke-width="3"/><path d="M-18 ${82 - 3 * sm} Q0 ${88} 18 ${82 - 3 * sm}" fill="#fff" />`;
    for (const s2 of [-1, 1]) d += L(catmull([[s2 * 40, 58], [s2 * 46, 72], [s2 * 40, 84]], 4, false), 2.4, skSh) + L([[s2 * 52, -6], [s2 * 60, -2]], 2, skSh) + L([[s2 * 52, 2], [s2 * 58, 6]], 2, skSh);
  } else d += L([[-22, 84 + dn], [-10, 80], [0, 79], [10, 80], [22, 84 + dn]], 3.6, sp.female ? '#8a2e2e' : '#4a1e12') + L([[-8, 92], [8, 92]], 1.8, skSh);
  return { mass, d };
}

// ---------- body and attire ----------
function body(sp) {
  const A = sp.attire, c1 = sp.c1, c2 = sp.c2 || '#ffffff', c1s = shade(c1, 0.8);
  const torso = cm([[-160, 6], [-120, -32], [-50, -42], [50, -42], [120, -32], [160, 6], [170, 90], [150, 250], [148, 360], [-148, 360], [-150, 250], [-170, 90]], 6); // slight waist taper
  let mass = fill(torso, '#000'), d = S(torso, c1, c1s, -28, -10);
  d += L(catmull([[-150, 120], [-158, 240], [-150, 350]], 6, false), 2.6, shade(c1, 0.6)) + L(catmull([[150, 120], [158, 240], [150, 350]], 6, false), 3.4, shade(c1, 0.55)); // side folds
  const collarPts = (s) => cm([[s * 4, -40], [s * 56, -48], [s * 70, -34], [s * 36, 18], [s * 8, 8]], 4);
  if (A === 'shirt') {
    d += L([[0, 10], [0, 360]], 2.8, shade(c1, 0.6)) + L([[10, 10], [10, 360]], 1.6, shade(c1, 0.7)); for (const y of [70, 140, 210, 280]) d += `<circle cx="5" cy="${y}" r="4.4" fill="${shade(c1, 0.72)}" stroke="${INK}" stroke-width="1"/>`;
    if (sp.tie) d += SO(cm([[-13, -24], [13, -24], [22, 220], [0, 252], [-22, 220]], 4), sp.tie, shade(sp.tie, 0.7), 3, -6, -4) + SO(cm([[-15, -40], [15, -40], [12, -20], [-12, -20]], 3), sp.tie, shade(sp.tie, 0.7), 3, -3, -2);
    for (const s of [-1, 1]) d += SO(collarPts(s), shade(c1, 1.06), c1s, 3, -4, -3); // pointed collar
    d += L(catmull([[-100, 150], [-70, 180], [-40, 200]], 5, false), 2.2, shade(c1, 0.7)) + L(catmull([[100, 170], [70, 196], [40, 214]], 5, false), 2.2, shade(c1, 0.7));
  }
  if (A === 'blazer') {
    d += S(cm([[-50, -42], [50, -42], [36, 40], [0, 160], [-36, 40]], 4), c2, shade(c2, 0.85), -6, -4);
    if (sp.tie) d += SO(cm([[-10, -30], [10, -30], [16, 120], [0, 146], [-16, 120]], 4), sp.tie, shade(sp.tie, 0.7), 3, -4, -3);
    for (const s of [-1, 1]) d += SO(cm([[s * 50, -42], [s * 30, 60], [s * 4, 170], [s * 60, 70], [s * 100, -22]], 4), shade(c1, 1.14), shade(c1, 0.85), 3.6, -6, -4);
    d += `<circle cx="0" cy="214" r="7" fill="${shade(c1, 0.55)}" stroke="${INK}" stroke-width="1.6"/>` + L([[-130, 230], [-60, 236]], 3, INK) + L([[60, 236], [130, 230]], 3, INK); // pockets
  }
  if (A === 'hoodie') {
    d += SO(cm([[-120, -34], [0, 36], [120, -34], [96, -64], [0, -6], [-96, -64]], 6), shade(c1, 0.92), shade(c1, 0.7), 3.4, -6, -4);
    d += L([[-24, 16], [-28, 130]], 3.4, '#eee') + L([[24, 16], [28, 130]], 3.4, '#eee') + L(catmull([[-110, 250], [0, 240], [110, 250]], 5, false), 3, shade(c1, 0.6)); // drawstrings, pouch pocket
  }
  if (A === 'kurta' || A === 'nehru') {
    d += SO(cm([[-30, -44], [30, -44], [28, -28], [-28, -28]], 3), shade(c1, 1.05), c1s, 2.6, -3, -2) + L([[0, -28], [0, 160]], 3, shade(c1, 0.6));
    for (const y of [4, 54, 104]) d += `<circle cx="7" cy="${y}" r="4.6" fill="${sp.trim || shade(c1, 0.6)}" stroke="${INK}" stroke-width="1.2"/>`;
    if (A === 'nehru') for (const s of [-1, 1]) { const v = cm([[s * 32, -42], [s * 130, -24], [s * 160, 8], [s * 164, 360], [s * 8, 360], [s * 10, 20]], 4); mass += fill(v, '#000'); d += SO(v, c2, shade(c2, 0.75), 3.6, -10, -6); if (s < 0) for (const y of [70, 150, 230]) d += `<circle cx="-22" cy="${y}" r="5" fill="#e3b13a" stroke="${INK}" stroke-width="1.4"/>`; }
  }
  if (A === 'salwar') { // kameez with a dupatta draped over both shoulders, falling in a soft U across the chest
    d += L([[-36, -40], [0, 26], [36, -40]], 4, sp.trim || shade(c1, 0.6));
    const dp = cm([[-170, -6], [-120, -40], [-90, 30], [0, 120], [90, 30], [120, -40], [170, -6], [176, 60], [150, 200], [110, 210], [116, 90], [0, 170], [-116, 90], [-110, 210], [-150, 200], [-176, 60]], 7);
    mass += fill(dp, '#000'); d += SO(dp, c2, shade(c2, 0.78), 3.4, -8, -6) + L(catmull([[-100, 60], [0, 146], [100, 60]], 6, false), 2.2, shade(c2, 0.6));
  }
  if (A === 'saree') { // blouse and a pleated pallu over the left shoulder
    d += L([[-36, -40], [0, 10], [36, -40]], 4, sp.trim || '#e3b13a');
    const pl = cm([[40, -44], [130, -32], [168, 10], [174, 360], [70, 360], [-40, 210], [-60, 120], [-10, 40]], 6); mass += fill(pl, '#000');
    d += SO(pl, c2, shade(c2, 0.78), 3.6, -12, -6) + L(catmull([[40, -44], [-10, 40], [-60, 120], [-40, 210], [70, 360]], 8, false), 8, sp.trim || '#e3b13a');
    for (const k of [0, 1, 2]) d += L(catmull([[80 + k * 26, -20], [60 + k * 30, 120], [90 + k * 26, 340]], 6, false), 2, shade(c2, 0.6));
  }
  if (sp.lanyard) d += L(catmull([[-56, -40], [-20, 90], [0, 140]], 6, false), 4.4, sp.lanyard) + L(catmull([[56, -40], [20, 90], [0, 140]], 6, false), 4.4, sp.lanyard) + `<rect x="-28" y="140" width="56" height="74" rx="6" fill="#fff" stroke="${INK}" stroke-width="3"/><rect x="-18" y="152" width="36" height="28" fill="#9bb3d8"/><rect x="-18" y="188" width="36" height="5" fill="#666"/><rect x="-18" y="198" width="24" height="4" fill="#999"/>`;
  return { mass, d };
}

// ---------- arms: sleeve upper arm, forearm out of the cuff, fingered hand ----------
// poses: desk (both hands flat on a desk at y 300), hold (both hands grip a sheet's side edges, o.pt, o.hw),
// phone (left flat, right holds phone at chest), chin (left flat, right fist under the chin), side (arms hang),
// clasp (fists together low), deskHold (left flat on desk, right grips an object at o.pt)
function arms(sp, pose, o) {
  const sleeve = sp.sleeve || sp.c1, slSh = shade(sleeve, 0.8), skin = sp.skin, skSh = shade(skin, 0.78), long = sp.longSleeve;
  let mass = '', d = '', front = '';
  const one = (s, el, wr, kind) => {
    // one continuous limb inside the body silhouette: the shoulder starts inside the torso, the upper arm hangs along the
    // torso side to the elbow at the waist, a round elbow joint, then the sleeved forearm bends toward the hand.
    const sh = [s * 118, 22], mid = [s * (Math.max(Math.abs(el[0]), 150) + 8), (sh[1] + el[1]) / 2];
    const up = tube([sh, mid, el], 40, 34);
    const cuffK = long ? 0.84 : 0.45, cuff = [el[0] + (wr[0] - el[0]) * cuffK, el[1] + (wr[1] - el[1]) * cuffK];
    const fo = tube([el, [(el[0] + wr[0]) / 2, (el[1] + wr[1]) / 2 + 4], wr], 27, 21), sl = tube([el, cuff], 33, long ? 29 : 31);
    const inner = (t) => s > 0 ? t.a : t.b, outer = (t) => s > 0 ? t.b : t.a;
    mass += fill(up.poly, '#000') + `<circle cx="${el[0]}" cy="${el[1]}" r="34" fill="#000"/>` + fill(fo.poly, '#000');
    d += S(up.poly, sleeve, slSh, -10, -6) + `<circle cx="${el[0]}" cy="${el[1]}" r="33" fill="${slSh}"/>`;
    const n = up.a.length; d += L(inner(up).slice(Math.floor(n * 0.42)), 3, shade(sleeve, 0.45)); // crease where the arm meets the body, fading toward the shoulder
    d += S(fo.poly, skin, skSh, -6, -4) + L(fo.a, 2.6) + L(fo.b, 2.4);
    d += S(sl.poly, sleeve, slSh, -6, -4) + L(inner(sl), 3, shade(sleeve, 0.45)) + L(outer(sl).slice(2), 2.4, shade(sleeve, 0.5)) + L([sl.a[sl.a.length - 1], sl.b[sl.b.length - 1]], 3.2, INK);
    d += L(catmull([[el[0] - s * 20, el[1] - 14], [el[0], el[1] + 6], [el[0] + s * 18, el[1] - 4]], 5, false), 2.2, shade(sleeve, 0.5)); // elbow fold
    const dir = Math.atan2(wr[1] - el[1], wr[0] - el[0]);
    const H = hand(kind, wr, s, skin, kind === 'hang' ? dir - Math.PI / 2 : 0);
    mass += H.mass; d += H.back; front += H.front;
  };
  if (pose === 'desk') { one(-1, [-178, 286], [-92, 306], 'flat'); one(1, [178, 286], [92, 306], 'flat'); }
  if (pose === 'hold') { const p = o.pt || [0, 200], hw = o.hw || 110; one(-1, [p[0] - 172, 270], [p[0] - hw - 18, p[1] + 20], 'edge'); one(1, [p[0] + 172, 270], [p[0] + hw + 18, p[1] + 20], 'edge'); }
  if (pose === 'phone') { one(-1, [-178, 286], [-92, 306], 'flat'); one(1, [172, 262], [70, 206], 'phone'); }
  if (pose === 'chin') { one(-1, [-178, 286], [-92, 306], 'flat'); one(1, [120, 176], [44, -6], 'fist'); }
  if (pose === 'side') { one(-1, [-170, 240], [-150, 380], 'hang'); one(1, [170, 240], [150, 380], 'hang'); }
  if (pose === 'clasp') { one(-1, [-170, 262], [-26, 300], 'fist'); one(1, [170, 262], [26, 300], 'fist'); }
  if (pose === 'head') { one(-1, [-176, 286], [-92, -150], 'fist'); one(1, [176, 286], [92, -150], 'fist'); } // elbows on the desk, fists at the temples
  if (pose === 'deskHold') { const p = o.pt || [170, 200]; one(-1, [-178, 286], [-92, 306], 'flat'); one(1, [184, 262], [p[0] + 56, p[1] + 10], 'edge'); }
  return { mass, d, front };
}

function actor(sp, o = {}) {
  const H = head(sp, o), B = body(sp), A = arms(sp, o.pose || 'desk', o);
  const hr = o.headRot || 0, hy = -150 + (o.headDrop || 0);
  const hg = (x) => `<g transform="translate(0 ${hy}) rotate(${hr} 0 120)">${x}</g>`;
  const sil = `<g filter="url(#acOutline)">${B.mass}${hg(H.mass)}${A.mass}</g>`;
  return sil + B.d + hg(H.d) + A.d + (o.prop || '') + A.front + (o.over || '');
}
const DEFS = `<filter id="acOutline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="4.5" result="d"/><feFlood flood-color="${INK}"/><feComposite in2="d" operator="in"/></filter>`;
module.exports = { actor, hand, DEFS, shade, L, S, SO, cm };
