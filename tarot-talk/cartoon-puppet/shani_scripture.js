// Shani dev from the books (owner 1 Dec 2026, 10:09 IST: "create better Shani, dive into ancient scripts").
// Sources and what each sets:
//  Matsya Purana 94.6: "indranila-dyutih shuli varado gridhravahanah bana-banasana-dharah" -> sapphire radiance,
//    trident, boon-giving hand (varada), vulture vahana, arrow and bow.
//  Shani dhyana (Vajrapanjara Kavacham): "nilambaro nilavapuh kiriti gridhrasthitah ... dhanushman chaturbhujah
//    suryasutah prasannah ... varadah prashantah" -> blue garments, blue body, crowned, on a vulture, bow, four arms,
//    gracious and tranquil.
//  Shani stotra: "jvalordhva-makutabhasam nila-gridhra-rathavaham chaturbhujam" -> crown blazing upward like flame.
//  BPHS 3.29: "krisha-dirgha-tanuh ... pinga-drishti ... khara-roma-kacah" -> lean and tall, tawny eyes, rough hair.
// Lameness and large teeth (BPHS) are not shown: the reel keeps him dignified and calm (prashanta).
// Same build method as the mature Hanuman: one blended skin silhouette with a single outline, form shade from upper left.
const E = require('./engine');
const { catmull, mirror, ink, inkLoop, fill, clipped } = E;
const INK = E.INK, LW = 4.5;
const C = { skin: '#24489a', skinSh: '#16306c', skinHi: '#4a74d0', line: '#0a1636', hair: '#0c0f1e', hairHi: '#2c3658',
  cloth: '#1d3a8a', clothSh: '#0f2258', clothHi: '#3456b0', border: '#e3b13a', gold: '#e9b934', goldSh: '#a8780f', goldDk: '#7a520a',
  gem: '#2f6bff', gemDk: '#0f2f9a', iris: '#c9892a', pearl: '#f6f0dc', steel: '#cfd3de', steelSh: '#8a90a2', wood: '#5a3a1a' };
const L = (pts, w, col = INK) => ink(pts, w, { color: col, taper: [0.25, 0.3], amp: 0.25 });
const S = (pts, col, shc, dx = -24, dy = -16) => fill(pts, shc) + clipped(pts, fill(pts.map(([x, y]) => [x + dx, y + dy]), col));
const SO = (pts, col, shc, dx, dy) => S(pts, col, shc, dx, dy) + inkLoop(pts, LW);
const cm = (p, n = 8) => catmull(p, n, true);
const T = (hx, hy) => ([x, y]) => [hx + x, hy + y];
const tubeMass = (pts, r0, r1) => { // limb mass as one polygon along joint points (for the blended union)
  const c = catmull(pts, 8, false), Lp = [], Rp = [];
  for (let i = 0; i < c.length; i++) { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1;
    const k = i / (c.length - 1), r = r0 + (r1 - r0) * k + 5 * Math.sin(Math.PI * Math.min(1, k * 2)) * (k < 0.5 ? 1 : 0); // biceps swell
    Lp.push([c[i][0] - dy / n * r, c[i][1] + dx / n * r]); Rp.push([c[i][0] + dy / n * r, c[i][1] - dx / n * r]); }
  return Lp.concat(Rp.reverse());
};

// ---------- head: lean face, tawny steady eyes, rough long locks, flame crown ----------
function head(hx, hy, o = {}) {
  const t = T(hx, hy); let g = '';
  // rough locks falling behind to the shoulders (khara kacha), drawn in strands
  g += SO(cm(mirror([[0, -120], [92, -100], [118, -20], [126, 90], [148, 170], [132, 196], [140, 232], [112, 222], [104, 250], [86, 212], [74, 170]]), 6).map(t), C.hair, C.hair, 0, 0); // rough, uneven locks
  for (const s of [-1, 1]) for (const k of [0, 1, 2, 3]) g += L(catmull([[s * (96 + k * 8), -10 + k * 20], [s * (112 + k * 6), 90 + k * 24], [s * (118 + k * 4), 190 + k * 10]], 6, false).map(t), 2.2, C.hairHi);
  g += SO(cm([[-26, 86], [26, 86], [34, 186], [-34, 186]], 4).map(t), C.skin, C.skinSh, -10, -6); // neck
  // lean, long face with high cheekbones
  g += SO(cm(mirror([[0, -114], [60, -104], [80, -54], [82, 6], [72, 60], [48, 98], [20, 118], [0, 122]]), 10).map(t), C.skin, C.skinSh, -14, -8);
  for (const s of [-1, 1]) g += fill(cm([[s * 50, 14], [s * 78, 10], [s * 72, 62], [s * 54, 70]], 6).map(t), C.skinSh); // cheek hollows
  g += L(catmull([[-70, -40], [0, -48], [70, -40]], 6, false).map(t), 3, C.skinSh); // brow ridge
  // tawny (pinga) eyes: calm, steady, heavy lids, level gaze
  for (const s of [-1, 1]) {
    const ex = s * 34, ey = -10, w = 22, lk = o.look || 0, lid = o.lid ?? 0.38;
    const al = cm([[ex - w, ey + 2], [ex - w * 0.4, ey - 9], [ex + w * 0.5, ey - 8], [ex + w, ey + 1], [ex + w * 0.4, ey + 8], [ex - w * 0.4, ey + 8]], 6).map(t);
    const lidY = ey - 10 + 20 * lid;
    g += fill(al, '#ece6d6') + clipped(al, `<circle cx="${hx + ex + lk}" cy="${hy + ey + 1}" r="8.5" fill="${C.iris}"/><circle cx="${hx + ex + lk}" cy="${hy + ey + 1}" r="4" fill="#120802"/><circle cx="${hx + ex + lk + 3}" cy="${hy + ey - 2}" r="1.8" fill="#fff"/><rect x="${hx + ex - w - 4}" y="${hy + ey - 24}" width="${2 * w + 8}" height="${lidY - ey + 24}" fill="${C.skinSh}"/>`);
    g += L([[ex - w - 2, ey + 2], [ex - w * 0.3, lidY - 1], [ex + w * 0.4, lidY - 1], [ex + w + 2, ey + 1]].map(t), 5, C.line);
    g += L([[ex - s * 26, ey - 26], [ex + s * 4, ey - 31], [ex + s * 30, ey - 26]].map(t), 8, '#05070f');
  }
  g += L([[0, -4], [-7, 40], [5, 46]].map(t), 3.2, C.line);                                        // long straight nose
  g += L([[-34, 66], [-14, 62], [0, 65], [14, 62], [34, 66]].map(t), 4, '#05070f');             // thin trimmed moustache
  g += L([[-20, 84], [0, 85], [20, 84]].map(t), 3.6, C.line);                                    // calm, closed mouth (prashanta)
  g += L([[-12, 104], [0, 108], [12, 104]].map(t), 2, C.skinSh);
  for (const y of [-74, -66, -58]) g += L([[-28, y], [0, y - 2], [28, y]].map(t), 3, '#d9d4c8'); // tripundra (Shiva bhakt)
  for (const s of [-1, 1]) g += `<circle cx="${hx + s * 86}" cy="${hy + 54}" r="14" fill="none" stroke="${C.gold}" stroke-width="8"/><circle cx="${hx + s * 86}" cy="${hy + 54}" r="14" fill="none" stroke="${INK}" stroke-width="2"/><circle cx="${hx + s * 86}" cy="${hy + 78}" r="7" fill="${C.gem}" stroke="${INK}" stroke-width="2"/>`;
  g += crown(hx, hy);
  return g;
}
function crown(hx, hy) { // jvalordhva makuta: tall crown whose tiers rise in flame-shaped points, sapphire at the centre
  const t = T(hx, hy); let g = '';
  const flame = (x, y, w, h) => cm([[x - w, y], [x - w * 0.6, y - h * 0.5], [x - w * 0.2, y - h * 0.8], [x, y - h], [x + w * 0.25, y - h * 0.7], [x + w * 0.6, y - h * 0.45], [x + w, y]], 6);
  for (const [x, y, w, h] of [[-70, -118, 22, 70], [70, -118, 22, 70], [-40, -160, 24, 90], [40, -160, 24, 90], [0, -210, 28, 120]]) g += SO(flame(x, y, w, h).map(t), C.gold, C.goldSh, -6, -4);
  const body = cm(mirror([[0, -214], [44, -204], [70, -170], [86, -134], [96, -104], [0, -104]]), 6).map(t);
  g += SO(body, C.gold, C.goldSh, -12, -8);
  for (const [w, y] of [[86, -132], [66, -168], [40, -198]]) g += L([[-w, y + 8], [0, y], [w, y + 8]].map(t), 2.8, C.goldDk);
  g += SO(cm([[-102, -94], [0, -110], [102, -94], [102, -118], [0, -132], [-102, -118]], 4).map(t), C.goldSh, C.goldDk, -6, -4);
  for (const x of [-76, -46, 46, 76]) g += `<circle cx="${hx + x}" cy="${hy - 112 + Math.abs(x) * 0.05}" r="6" fill="${C.pearl}" stroke="${INK}" stroke-width="1.6"/>`;
  g += `<path d="M${hx} ${hy - 168} l20 26 l-20 26 l-20 -26z" fill="${C.gem}" stroke="${INK}" stroke-width="3"/><path d="M${hx} ${hy - 160} l8 10 l-8 10 l-8 -10z" fill="#8fb4ff"/>`;
  return g;
}

// ---------- hands and weapons ----------
function fist(c, ang, s = 1) { // fist round a shaft running along local y: palm behind, four fingers wrapped in front, thumb locked over
  const R = q => [c[0] + (Math.cos(ang) * q[0] - Math.sin(ang) * q[1]) * s, c[1] + (Math.sin(ang) * q[0] + Math.cos(ang) * q[1]) * s];
  const k = R([0, 50]);
  let o = `<ellipse cx="${k[0]}" cy="${k[1]}" rx="${36 * s}" ry="12" transform="rotate(${ang * 180 / Math.PI} ${k[0]} ${k[1]})" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`; // kada at the wrist, below the fist
  o += SO(cm([[-40, -44], [40, -44], [48, -10], [44, 40], [-40, 44], [-48, 8]].map(R), 6), C.skin, C.skinSh, -8, -6);
  for (let f = 0; f < 4; f++) { const y0 = -38 + f * 19; o += SO(cm([[-34, y0], [30, y0 - 2], [44, y0 + 8], [36, y0 + 17], [-34, y0 + 17]].map(R), 5), C.skin, C.skinSh, -4, -3); }
  for (let f = 0; f < 4; f++) o += L([R([30, -34 + f * 19]), R([34, -22 + f * 19])], 2.4, C.line);
  o += SO(cm([[-44, -50], [0, -58], [30, -50], [40, -36], [24, -28], [-4, -36], [-40, -36]].map(R), 6), C.skinHi, C.skinSh, -5, -4) + L([R([4, -54]), R([8, -36])], 2.4, C.line);
  return o;
}
function varadaHand(w) { // varada mudra: open palm toward the viewer, fingers pointing down, gently relaxed
  const R = ([x, y]) => [w[0] + x, w[1] + y];
  let o = `<ellipse cx="${w[0]}" cy="${w[1] - 6}" rx="40" ry="13" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`;
  o += SO(cm([[-38, 0], [38, 0], [42, 60], [-42, 60]].map(R), 6), C.skin, C.skinSh, -8, -6);
  for (const [x, len] of [[-30, 50], [-11, 62], [8, 60], [26, 48]]) o += SO(cm([[x - 9, 54], [x + 9, 54], [x + 9, 54 + len], [x, 60 + len], [x - 9, 54 + len]].map(R), 5), C.skin, C.skinSh, -3, -2);
  o += SO(cm([[34, 10], [58, 30], [64, 58], [52, 64], [40, 40]].map(R), 5), C.skin, C.skinSh, -3, -2);
  o += `<circle cx="${w[0] - 2}" cy="${w[1] + 36}" r="7" fill="#e04a2a" opacity="0.85"/>`; // auspicious mark on the palm
  return o + L(catmull([R([-30, 40]), R([0, 46]), R([30, 38])], 4, false), 2, C.line);
}
function trishul(x, base, topY) {
  let o = SO([[x - 8, topY + 150], [x + 8, topY + 150], [x + 8, base], [x - 8, base]], C.wood, '#3a2410', -3, -2);
  const head = cm([[x - 78, topY + 30], [x - 70, topY + 120], [x - 12, topY + 156], [x, topY], [x + 12, topY + 156], [x + 70, topY + 120], [x + 78, topY + 30], [x + 44, topY + 110], [x, topY + 132], [x - 44, topY + 110]], 4);
  o += SO(head, C.steel, C.steelSh, -10, -6);
  return o + SO(cm([[x - 26, topY + 146], [x + 26, topY + 146], [x + 26, topY + 166], [x - 26, topY + 166]], 2), C.gold, C.goldSh, -4, -3) + `<circle cx="${x}" cy="${topY + 194}" r="12" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`;
}
function bow(x, y0, y1) { // dhanush held upright: curved limbs, string, gold grip
  const mid = (y0 + y1) / 2, D = `M${x} ${y0} Q${x - 120} ${mid} ${x} ${y1}`;
  return `<path d="${D}" fill="none" stroke="${INK}" stroke-width="22" stroke-linecap="round"/><path d="${D}" fill="none" stroke="#6a3f18" stroke-width="13" stroke-linecap="round"/>` +
    `<path d="M${x} ${y0} L${x} ${y1}" stroke="#e8e2cc" stroke-width="3"/>` + `<rect x="${x - 72}" y="${mid - 34}" width="20" height="68" rx="6" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`;
}
function arrow(a, b) { // bana: shaft, steel head, feathers
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), P = (d, s2) => [a[0] + Math.cos(ang) * d - Math.sin(ang) * s2, a[1] + Math.sin(ang) * d + Math.cos(ang) * s2], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  let o = `<path d="M${a[0]} ${a[1]} L${b[0]} ${b[1]}" stroke="${INK}" stroke-width="10"/><path d="M${a[0]} ${a[1]} L${b[0]} ${b[1]}" stroke="#a07038" stroke-width="5"/>`;
  o += `<path d="M${P(len, 0).join(' ')} L${P(len - 40, -14).join(' ')} L${P(len - 30, 0).join(' ')} L${P(len - 40, 14).join(' ')}Z" fill="${C.steel}" stroke="${INK}" stroke-width="3"/>`;
  for (const s2 of [-1, 1]) o += `<path d="M${P(10, 0).join(' ')} L${P(-6, s2 * 16).join(' ')} L${P(40, s2 * 16).join(' ')} L${P(52, 0).join(' ')}Z" fill="#2a4a8a" stroke="${INK}" stroke-width="2.4"/>`;
  return o;
}

// ---------- vahanas ----------
function vulture(x, y, s = 1, facing = 1) { // gridhra: upright raptor body, wings folded along the sides down past the tail,
  // white neck ruff, bare grey-pink head in profile, heavy hooked beak, yellow legs with talons gripping the ground
  const R = ([a, b]) => [x + a * s * facing, y + b * s];
  let o = '';
  o += SO(cm([[-20, -40], [-40, 40], [-30, 70], [10, 70], [20, 30]].map(R), 6), '#2a1e16', '#1a120c', -4, -3);                          // tail
  o += SO(cm([[-40, -320], [40, -330], [86, -260], [84, -140], [56, -40], [10, 10], [-40, -10], [-70, -120], [-66, -240]].map(R), 8), '#4a3626', '#2e2018', -14 * facing, -8); // body
  o += SO(cm([[-60, -300], [20, -310], [50, -230], [40, -100], [10, 30], [-10, 66], [-40, 56], [-74, -40], [-80, -200]].map(R), 8), '#3a2a1e', '#22180f', -10 * facing, -6); // folded wing
  for (let row = 0; row < 6; row++) { // overlapping feather rows that follow the folded wing: curved top edge, soft uneven tips, longer lower down
    const y0 = -250 + row * 50, len = 30 + row * 10, wl = -62 + row * 6, wr = 40 - row * 7, n = 5, pts = [];
    pts.push([wl, y0 + 6]);
    for (let k = 0; k < n; k++) { const x0 = wl + (wr - wl) * (k + 0.5) / n, jj = ((row * 7 + k * 3) % 5) * 4; pts.push([x0 - 8, y0 + len * 0.55 + jj * 0.5], [x0 - 2, y0 + len + jj], [x0 + 6, y0 + len * 0.5 + jj * 0.5]); }
    pts.push([wr, y0 + 6], [wr - 6, y0 - 6], [(wl + wr) / 2, y0 - 14], [wl + 6, y0 - 6]);
    o += `<path d="${E.poly(cm(pts, 3).map(R))}Z" fill="${['#7a5636', '#6e4c30', '#62432a', '#563a24', '#4a321f', '#3e2a1a'][row]}" stroke="#1a120c" stroke-width="2" stroke-linejoin="round"/>`;
  }
  for (let k = 0; k < 4; k++) { const pts = [[-34 + k * 14, 40], [-31 + k * 14, 70], [-24 + k * 14, 76], [-19 + k * 14, 40]].map(R); o += `<path d="M${pts.map(q => q.join(' ')).join(' L')}Z" fill="#2a1e16" stroke="#1a120c" stroke-width="2"/>`; } // tail feathers, ending above the ground
  o += SO(cm([[-30, -330], [50, -350], [90, -320], [70, -290], [-10, -290]].map(R), 6), '#efe6d2', '#c8b898', -4, -3);  // white ruff
  o += SO(cm([[30, -340], [36, -390], [54, -420], [76, -424], [84, -404], [66, -390], [60, -340]].map(R), 6), '#b8a0a0', '#8a7070', -3, -2);
  o += SO(cm([[50, -430], [84, -448], [114, -438], [120, -414], [90, -404], [60, -408]].map(R), 6), '#c79a8a', '#8f6656', -3, -2);
  o += SO(cm([[114, -438], [154, -432], [166, -406], [150, -392], [142, -410], [120, -414]].map(R), 5), '#e9d6a0', '#a89060', -2, -2);
  o += `<circle cx="${R([92, -432])[0]}" cy="${R([92, -432])[1]}" r="${4.5 * s}" fill="#1a0a02"/>` + L([R([82, -440]), R([104, -438])], 2.4, '#4a2a1a');
  for (const k of [-1, 1]) { const lx = 6 + k * 24;
    o += SO(cm([[lx - 14, -14], [lx + 14, -14], [lx + 12, 34], [lx - 12, 34]].map(R), 4), '#4a3626', '#2e2018', -3, -2);  // feathered thigh
    o += SO([[lx - 10, 30], [lx + 10, 30], [lx + 9, 86], [lx - 9, 86]].map(R), '#d8b048', '#a8842a', -2, -1);              // scaly yellow leg
    for (const yy of [46, 60, 74]) o += L([R([lx - 9, yy]), R([lx + 9, yy])], 1.8, '#8a6a20');
    for (const d of [-1, 0, 1]) { o += SO([[lx - 6, 82], [lx + 6, 82], [lx + d * 22 + 6, 94], [lx + d * 22 - 6, 94]].map(R), '#d8b048', '#a8842a', -1, -1); // toes on the ground line
      const tp = R([lx + d * 22, 94]); o += `<path d="M${tp[0]} ${tp[1] - 6} q${-12 * facing * Math.sign(d || 1)} 2 ${-10 * facing * Math.sign(d || 1)} 12" fill="none" stroke="#1a1008" stroke-width="5" stroke-linecap="round"/>`; } } // talons gripping the ground
  return o;
}
function crow(x, y, s = 1.6) {
  const R = ([a, b]) => [x + a * s, y + b * s];
  let o = SO(cm([[-40, 0], [-12, -26], [28, -24], [48, -8], [22, 14], [-30, 12]].map(R), 6), '#1b1a22', '#0c0b10', -6, -4);
  o += SO(cm([[22, -28], [38, -44], [58, -40], [60, -24], [40, -16]].map(R), 6), '#1b1a22', '#0c0b10', -4, -3);
  o += `<path d="${E.poly([R([56, -36]), R([84, -30]), R([56, -25])])}Z" fill="#45454f" stroke="${INK}" stroke-width="2"/><circle cx="${R([46, -34])[0]}" cy="${R([46, -34])[1]}" r="3.5" fill="#e04a2a"/>`;
  return o + SO(cm([[-38, 2], [-80, 18], [-72, 28], [-32, 12]].map(R), 4), '#1b1a22', '#0c0b10', -3, -2);
}

// ---------- full figure: tall and lean (krisha-dirgha) ----------
function draw(o = {}) {
  const four = o.arms !== 2, br = o.breath || 0;
  const M = {
    neck: cm([[486, 400], [594, 400], [612, 520], [468, 520]], 4),
    torso: cm([[408, 520], [672, 520], [722, 560], [728, 626], [690, 700], [672, 800], [640, 900], [440, 900], [408, 800], [390, 700], [352, 626], [358, 560]], 10),
    farmL: tubeMass([[372, 600], [338, 720], [344, 830], [384, 900]], 38, 26),
    farmR: tubeMass([[708, 600], [742, 720], [740, 830], [724, 930]], 38, 26),
    legL: cm([[450, 1440], [522, 1440], [528, 1520], [516, 1610], [504, 1690], [474, 1690], [462, 1610], [448, 1520]], 6),
    legR: cm([[558, 1440], [630, 1440], [632, 1520], [618, 1610], [606, 1690], [576, 1690], [564, 1610], [552, 1520]], 6),
    footL: cm([[466, 1680], [508, 1680], [512, 1720], [470, 1746], [404, 1748], [412, 1722], [444, 1704]], 6),
    footR: cm([[572, 1680], [614, 1680], [636, 1704], [668, 1722], [676, 1748], [610, 1746], [568, 1720]], 6),
  };
  const back = four ? { deltBL: cm([[360, 540], [420, 520], [450, 580], [420, 640], [370, 640], [346, 600]], 8), deltBR: cm([[720, 540], [660, 520], [630, 580], [660, 640], [710, 640], [734, 600]], 8),
    uarmL: tubeMass([[404, 590], [330, 640], [276, 650], [196, 604]], 46, 30), uarmR: tubeMass([[676, 590], [760, 520], [806, 450]], 46, 34) } : {};
  let g = '';
  if (o.vahana === 'vulture') g += vulture(236, 1742 - 100 * 1.45, 1.45, -1);
  // back arms and their weapons (behind the body): trishul (his left, viewer right), bow (his right, viewer left)
  if (four) {
    g += trishul(806, 1740, 60) + bow(222, 300, 900);
  } else g += trishul(806, 1740, 60);
  // blended skin union with a single outline
  // one union for everything that is skin, upper arms included, so all four arms grow out of the same shoulders
  const backs = Object.values(back), order = ['legL', 'legR', 'footL', 'footR', 'neck', 'torso', 'farmL', 'farmR'];
  g += `<g filter="url(#ssOutline)">${backs.concat(order.map(k => M[k])).map(p => `<path d="${E.poly(p)}Z" fill="${INK}"/>`).join('')}</g>`;
  for (const p of backs) g += S(p, C.skin, C.skinSh, -14, -10);
  for (const k of order) g += S(M[k], C.skin, C.skinSh, k.startsWith('farm') ? -16 : -26, -12);
  g += `<g filter="url(#ssRim)">${backs.concat(order.map(k => M[k])).map(p => `<path d="${E.poly(p)}Z" fill="#000"/>`).join('')}</g>`; // warm rim from the right
  if (four) { g += L(catmull([[392, 590], [420, 560], [448, 552]], 4, false), 2.4, C.line) + L(catmull([[688, 590], [660, 560], [632, 552]], 4, false), 2.4, C.line); // shoulder creases where the arms join
    g += fist([806, 420], 0, 0.78) + fist([162, 600], 0, 0.78); }
  for (const [x, d] of [[440, -1], [640, 1]]) for (const [k, dx] of [[0, 0], [1, 14], [2, 26], [3, 36]]) g += `<ellipse cx="${x + d * (-30 + dx)}" cy="${1736 - k * 2}" rx="${k ? 6 : 9}" ry="7" fill="${C.skin}" stroke="${C.line}" stroke-width="2"/>`; // toes
  for (const x of [489, 591]) g += L(catmull([[x - 14, 1530], [x - 18, 1580], [x - 12, 1630]], 4, false), 2, C.line); // calf line
  // lean musculature: collarbones, ribs suggestion, long abdomen
  g += L(catmull([[450, 548], [500, 566], [540, 560], [580, 566], [630, 548]], 6, false), 2.6, C.line);
  for (const s of [-1, 1]) g += L(catmull([[540, 600], [540 + s * 70, 650], [540 + s * 140, 640]], 6, false), 2.8, C.line);
  g += L([[540, 640], [540, 870]], 2.4, C.line);
  for (const y of [730, 772, 814]) for (const s of [-1, 1]) g += L(catmull([[540 + s * 8, y], [540 + s * 36, y - 4], [540 + s * 58, y + 2]], 4, false), 2, C.line);
  // nilambara: ankle-length blue dhoti with gold border and pleats, uttariya across the chest
  g += SO(cm([[430, 886], [650, 886], [690, 1100], [712, 1440], [690, 1474], [560, 1480], [540, 1430], [520, 1480], [390, 1474], [368, 1440], [390, 1100]], 8), C.cloth, C.clothSh, -28, -10);
  for (const f of [[[470, 900], [440, 1460]], [[610, 900], [640, 1460]], [[540, 930], [540, 1420]], [[500, 950], [492, 1440]], [[580, 950], [588, 1440]]]) g += L(catmull(f, 4, false), 2.4, C.clothHi);
  g += SO(cm([[506, 900], [574, 900], [596, 1200], [600, 1440], [578, 1470], [560, 1452], [540, 1474], [520, 1452], [502, 1470], [480, 1440], [484, 1200]], 6), C.clothHi, C.cloth, -6, -4); // front pleat fall
  for (const x of [500, 520, 540, 560, 580]) g += L(catmull([[540 + (x - 540) * 0.5, 910], [x, 1200], [x, 1450]], 4, false), 2.2, C.clothSh);
  g += L(catmull([[372, 1452], [480, 1462]], 4, false), 8, C.border) + L(catmull([[600, 1462], [708, 1452]], 4, false), 8, C.border) + L(catmull([[484, 1460], [520, 1450], [540, 1472], [560, 1450], [596, 1460]], 6, false), 6, C.border);
  g += SO(cm([[426, 870], [540, 856], [654, 870], [654, 906], [540, 894], [426, 906]], 6), C.gold, C.goldSh, -6, -4);
  g += SO(cm([[646, 528], [700, 560], [462, 896], [420, 880]], 6), C.cloth, C.clothSh, -10, -4) + L(catmull([[660, 540], [440, 880]], 6, false), 2.2, C.clothHi);
  // ornaments: sapphire necklace, armbands, janeu
  g += SO(cm([[470, 520], [540, 560], [610, 520], [600, 508], [540, 546], [480, 508]], 6), C.gold, C.goldSh, -6, -4) + `<path d="M540 556 l14 18 l-14 18 l-14 -18z" fill="${C.gem}" stroke="${INK}" stroke-width="2.5"/>`;
  g += clipped(M.farmL, fill(cm([[300, 690], [400, 700], [400, 720], [300, 712]], 4), C.gold)) + clipped(M.farmR, fill(cm([[680, 700], [780, 690], [780, 712], [680, 722]], 4), C.gold));
  const jn = catmull([[452, 540], [500, 660], [580, 790], [636, 880]], 8, false); g += L(jn, 10) + ink(jn, 5.5, { color: '#f6e7b8', taper: [0.05, 0.05], amp: 0.1 });
  // front hands: arrow in the hand at his right (viewer left), varada at his left (viewer right)
  g += arrow([388, 800], [376, 1300]) + fist([386, 906], 0, 0.74);
  g += varadaHand([724, 936]);
  g += `<g transform="translate(0 ${-br}) rotate(${o.headRot || 0} 540 420)">` + head(540, 300, o) + '</g>';
  if (o.vahana === 'crow') g += crow(640, 520, 1.5);
  return g;
}

// Seated Shani (tapasya / dhyana / gratitude), option C look: four arms, crow on the shoulder.
// Back hands keep the trishul and the bow upright. Front arms move through shoulder-elbow-wrist between the lap
// (dhyana mudra, k=0) and anjali at the chest (k=1). o.lid 1 = eyes closed. o.chains = iron cuffs on the front wrists.
function drawSeated(o = {}) {
  const k = o.k || 0, br = o.breath || 0, Lr = (a, b) => a + (b - a) * k;
  let g = '';
  g += trishul(806, 1386, 40) + bow(222, 300, 900);
  // crossed legs under the blue dhoti: a grounded mound with knees at the sides and the feet tucked in
  g += SO(cm([[400, 980], [680, 980], [820, 1150], [930, 1300], [910, 1372], [540, 1390], [170, 1372], [150, 1300], [260, 1150]], 8), C.cloth, C.clothSh, -40, -14);
  for (const f of [[[300, 1180], [220, 1330]], [[780, 1180], [860, 1330]], [[440, 1100], [400, 1370]], [[640, 1100], [680, 1370]], [[540, 1120], [540, 1380]]]) g += L(catmull(f, 4, false), 2.4, C.clothHi);
  for (const s2 of [-1, 1]) g += SO(cm([[540 + s2 * 320, 1300], [540 + s2 * 396, 1290], [540 + s2 * 410, 1346], [540 + s2 * 330, 1360]], 6), C.cloth, C.clothSh, -10, -6); // knees
  for (const s2 of [-1, 1]) g += SO(cm([[540 + s2 * 60, 1330], [540 + s2 * 150, 1322], [540 + s2 * 160, 1356], [540 + s2 * 70, 1364]], 6), C.skin, C.skinSh, -6, -4); // tucked feet
  g += L(catmull([[300, 1370], [780, 1370]], 4, false), 8, C.border);
  const Ls = [372, 600], Rs = [708, 600];
  const Le = [Lr(332, 356), Lr(800, 830)], Re = [Lr(748, 724), Lr(800, 830)];
  const Lw = [Lr(470, 512), Lr(1010, 780)], Rw = [Lr(610, 568), Lr(1010, 780)];
  const back = { deltBL: cm([[360, 540], [420, 520], [450, 580], [420, 640], [370, 640], [346, 600]], 8), deltBR: cm([[720, 540], [660, 520], [630, 580], [660, 640], [710, 640], [734, 600]], 8),
    uarmL: tubeMass([[404, 590], [330, 640], [276, 650], [196, 604]], 46, 30), uarmR: tubeMass([[676, 590], [760, 520], [806, 450]], 46, 34) };
  const M = { neck: cm([[486, 400], [594, 400], [612, 520], [468, 520]], 4),
    torso: cm([[408, 520], [672, 520], [722, 560], [728, 626], [690, 700], [672, 800], [640, 960], [440, 960], [408, 800], [390, 700], [352, 626], [358, 560]], 10),
    farmL: tubeMass([Ls, [Lr(344, 352), 700], Le, Lw], 38, 26), farmR: tubeMass([Rs, [Lr(736, 728), 700], Re, Rw], 38, 26) };
  const all = Object.values(back).concat(Object.values(M));
  let up = `<g filter="url(#ssOutline)">${all.map(p => `<path d="${E.poly(p)}Z" fill="${INK}"/>`).join('')}</g>`;
  for (const p of Object.values(back)) up += S(p, C.skin, C.skinSh, -14, -10);
  up += S(M.neck, C.skin, C.skinSh) + S(M.torso, C.skin, C.skinSh, -26, -12);
  up += L(catmull([[450, 548], [500, 566], [540, 560], [580, 566], [630, 548]], 6, false), 2.6, C.line);
  for (const s2 of [-1, 1]) up += L(catmull([[540, 600], [540 + s2 * 70, 650], [540 + s2 * 140, 640]], 6, false), 2.8, C.line);
  up += L([[540, 640], [540, 900]], 2.4, C.line);
  up += SO(cm([[430, 930], [650, 930], [690, 1000], [390, 1000]], 6), C.cloth, C.clothSh, -16, -6) + SO(cm([[426, 914], [540, 900], [654, 914], [654, 946], [540, 934], [426, 946]], 6), C.gold, C.goldSh, -6, -4); // waist wrap
  up += SO(cm([[646, 528], [700, 560], [462, 940], [420, 924]], 6), C.cloth, C.clothSh, -10, -4);
  up += SO(cm([[470, 520], [540, 560], [610, 520], [600, 508], [540, 546], [480, 508]], 6), C.gold, C.goldSh, -6, -4) + `<path d="M540 556 l14 18 l-14 18 l-14 -18z" fill="${C.gem}" stroke="${INK}" stroke-width="2.5"/>`;
  const jn = catmull([[452, 540], [500, 660], [580, 800], [630, 930]], 8, false); up += L(jn, 10) + ink(jn, 5.5, { color: '#f6e7b8', taper: [0.05, 0.05], amp: 0.1 });
  up += S(M.farmL, C.skin, C.skinSh, -16, -12) + S(M.farmR, C.skin, C.skinSh, -16, -12);
  up += `<g filter="url(#ssRim)">${all.map(p => `<path d="${E.poly(p)}Z" fill="#000"/>`).join('')}</g>`;
  up += L(catmull([[392, 590], [420, 560], [448, 552]], 4, false), 2.4, C.line) + L(catmull([[688, 590], [660, 560], [632, 552]], 4, false), 2.4, C.line);
  up += fist([806, 420], 0, 0.78) + fist([162, 600], 0, 0.78);
  // hands: right over left in the lap (dhyana), or palms pressed with the fingers up (anjali)
  if (k < 0.5) {
    up += SO(cm([[462, 1000], [618, 1000], [640, 1036], [540, 1062], [440, 1036]], 6), C.skin, C.skinSh, -8, -6) + L(catmull([[470, 1018], [540, 1034], [610, 1018]], 4, false), 2.4, C.line);
    for (const x of [500, 520, 560, 580]) up += L([[x, 1036], [x + 2, 1052]], 1.8, C.line);
    if (o.bahi) up += o.bahi(540, 980);
  } else {
    up += SO(cm([[540, 662], [566, 690], [576, 776], [540, 796], [504, 776], [514, 690]], 6), C.skin, C.skinSh, -6, -4) + L([[540, 674], [540, 790]], 2.4, C.line);
    for (const y of [700, 720, 740]) up += L([[510, y], [530, y + 4]], 1.6, C.line) + L([[570, y], [550, y + 4]], 1.6, C.line);
  }
  for (const w of [Lw, Rw]) up += `<ellipse cx="${w[0]}" cy="${w[1] - 22}" rx="30" ry="11" fill="${C.gold}" stroke="${INK}" stroke-width="3"/>`;
  if (o.chains) for (const w of [Lw, Rw]) {
    up += `<ellipse cx="${w[0]}" cy="${w[1] - 34}" rx="36" ry="15" fill="#3b3f4a" stroke="${INK}" stroke-width="3"/>`;
    const dir = w[0] < 540 ? -1 : 1; let x = w[0], y = w[1] - 34;
    for (let i = 0; i < 9; i++) { x += dir * 34; y -= 10 + i * 2; up += `<ellipse cx="${x}" cy="${y}" rx="18" ry="10" transform="rotate(${dir * -20} ${x} ${y})" fill="none" stroke="#596070" stroke-width="7"/><ellipse cx="${x}" cy="${y}" rx="18" ry="10" transform="rotate(${dir * -20} ${x} ${y})" fill="none" stroke="${INK}" stroke-width="2"/>`; }
  }
  up += `<g transform="rotate(${o.headRot || 0} 540 420)">` + head(540, 300, { look: o.look || 0, lid: o.lid ?? 1 }) + '</g>';
  up += crow(640, 520, 1.5);
  return g + `<g transform="translate(0 ${-br})">${up}</g>`;
}

const DEFS = `<filter id="ssRim" x="-10%" y="-10%" width="120%" height="120%"><feOffset in="SourceAlpha" dx="-7" dy="0" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="edge"/><feFlood flood-color="#ffb46a" flood-opacity="0.75"/><feComposite in2="edge" operator="in" result="r"/><feGaussianBlur in="r" stdDeviation="1.2"/></filter><filter id="ssOutline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="4.5" result="d"/><feFlood flood-color="${INK}"/><feComposite in2="d" operator="in"/></filter>`;
module.exports = { draw, drawSeated, DEFS, C, head, fist, trishul, bow, arrow, vulture, crow, varadaHand };
