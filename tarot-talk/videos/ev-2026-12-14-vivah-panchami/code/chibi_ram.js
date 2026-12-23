// Soft chibi Shri Ram (owner 14 Dec 2026: "Instagram is filled with soft chibi cartoons without these joints").
// Big round head, small soft body, noodle arms that bend in one smooth curve (no elbows), round mitten hands.
// Same scripture points as ram.js: rain-cloud blue skin, lotus eyes, yellow pitambar, uttariya, sacred thread,
// quiver on the back, topknot with a gold band (no tall crown), Vaishnava tilak. No bow.
// look 'A' = no outlines, soft gradient shading.  look 'B' = thin same-hue outlines, flat colour with one soft shade.
const f = v => (+v).toFixed(1);
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
const C = {
  skin: '#4a74b8', skinSh: '#355a98', skinLt: '#6c95d2', skinLine: '#2f4f86', blush: '#e88aa0',
  hair: '#2a2236', hairLt: '#4a3d5e', hairLine: '#14101c',
  dhoti: '#ffc93c', dhotiSh: '#f0a51e', dhotiLine: '#b87512', border: '#e0463a',
  utt: '#ff9a4a', uttSh: '#ef7a2a', uttLine: '#b8541a', gold: '#ffd257', goldLine: '#b8861d',
  quiver: '#b07a4e', quiverSh: '#8a5a34', quiverLine: '#5e3820', feather: '#fff7ea', featherR: '#e0463a',
  eyeW: '#ffffff', iris: '#2a1a24', irisLt: '#5a3a4a', tilakW: '#ffffff', tilakR: '#e0263e', thread: '#fff7ea', mouth: '#7a3048'
};
let UID = 0, LOOK = 'A';
function smooth(pts, closed = true) {
  const n = pts.length, g = i => pts[(i + n) % n];
  let d = `M${f(pts[0][0])},${f(pts[0][1])}`; const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = closed ? g(i - 1) : pts[Math.max(0, i - 1)], p1 = g(i), p2 = closed ? g(i + 1) : pts[Math.min(n - 1, i + 1)], p3 = closed ? g(i + 2) : pts[Math.min(n - 1, i + 2)];
    d += ` C${f(p1[0] + (p2[0] - p0[0]) / 6)},${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)},${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])},${f(p2[1])}`;
  }
  return d + (closed ? ' Z' : '');
}
// soft shape: A = radial gradient body + soft inner shadow, no outline; B = flat + soft shade + thin same-hue line
function soft(d, base, shade, lite, lineCol, opt = {}) {
  const id = 'g' + (UID++);
  if (LOOK === 'A') {
    return `<defs><radialGradient id="${id}" cx="${opt.cx ?? 0.38}" cy="${opt.cy ?? 0.3}" r="${opt.r ?? 0.85}"><stop offset="0" stop-color="${lite}"/><stop offset=".55" stop-color="${base}"/><stop offset="1" stop-color="${shade}"/></radialGradient></defs><path d="${d}" fill="url(#${id})"/>`;
  }
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/><path d="${d}" fill="${base}" transform="translate(-7,-6)" filter="url(#chSoft)"/></g><path d="${d}" fill="none" stroke="${lineCol}" stroke-width="${opt.lw ?? 4}" stroke-linejoin="round"/>`;
}
const stroke = (pts, w, col, op = 1, cap = 'round') => `<path d="${smooth(pts, false)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="${cap}" stroke-linejoin="round" opacity="${op}"/>`;
// noodle arm: a soft tube along a quadratic curve shoulder -> hand, tapering slightly; one smooth bend, no elbow
function noodle(S, H, bend, w0, w1) {
  const M = [(S[0] + H[0]) / 2 + bend[0], (S[1] + H[1]) / 2 + bend[1]];
  const pts = []; for (let i = 0; i <= 16; i++) { const t = i / 16, a = (1 - t) * (1 - t), b = 2 * (1 - t) * t, c = t * t; pts.push([a * S[0] + b * M[0] + c * H[0], a * S[1] + b * M[1] + c * H[1]]); }
  const L = [], R = [];
  pts.forEach((p, i) => { const q = pts[Math.min(16, i + 1)], o = pts[Math.max(0, i - 1)]; let dx = q[0] - o[0], dy = q[1] - o[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d; const w = lerp(w0, w1, i / 16) / 2; L.push([p[0] - dy * w, p[1] + dx * w]); R.push([p[0] + dy * w, p[1] - dx * w]); });
  return { d: smooth([...L, ...R.reverse()]), pts };
}
function build(p = {}, look = 'A') {
  LOOK = look; UID = 0;
  const br = p.breath || 0, pr = ease(p.pranam || 0), bow = p.bow || 0, eye = p.eye ?? 1, sway = p.sway || 0;
  const lift = br * 4, hx = 540 + sway * 4, hy = 760 - lift + bow * 14, tilt = sway * 1.5 + bow * 6;
  let s = '';
  // ---- quiver on the back (peeks over his right shoulder) ----
  const qd = smooth([[340, 860], [376, 842], [470, 1150], [440, 1166]]);
  s += soft(qd, C.quiver, C.quiverSh, '#c99468', C.quiverLine, { lw: 3.5 });
  [[322, 806, C.feather], [340, 792, C.featherR], [358, 790, C.feather], [374, 800, C.featherR]].forEach(([x, y, c]) => {
    s += stroke([[x + 14, y + 56], [x, y + 8]], 5, C.quiverLine);
    s += `<path d="M${x - 9},${y + 12} Q${x},${y - 18} ${x + 9},${y + 12} Q${x},${y + 4} ${x - 9},${y + 12} Z" fill="${c}"${look === 'B' ? ` stroke="${C.quiverLine}" stroke-width="2.5"` : ''}/>`;
  });
  // ---- hair behind ----
  s += `<g transform="rotate(${f(tilt * 0.6)} ${hx} ${hy + 150})">` + soft(smooth([[hx - 160, hy - 30], [hx - 176, hy + 90], [hx - 150, hy + 230], [hx - 90, hy + 270], [hx + 90, hy + 270], [hx + 150, hy + 230], [hx + 176, hy + 90], [hx + 160, hy - 30], [hx, hy - 200]]), C.hair, C.hairLine, C.hairLt, C.hairLine) + `</g>`;
  // ---- feet and dhoti (soft rounded) ----
  const by = 1300 - lift * 0.3;
  [[492, -1], [588, 1]].forEach(([x, sd]) => s += soft(smooth([[x - 34 + sd * 4, 1440], [x + 30 + sd * 10, 1436], [x + 40 + sd * 20, 1466], [x + 16 + sd * 20, 1484], [x - 30 + sd * 6, 1484], [x - 44 + sd * 2, 1466]]), C.skin, C.skinSh, C.skinLt, C.skinLine, { lw: 3.5 }));
  const dh = smooth([[440, 1150], [640, 1150], [670, 1250], [660, 1380], [628, 1446], [558, 1446], [540, 1400], [522, 1446], [452, 1446], [420, 1380], [410, 1250]]);
  s += soft(dh, C.dhoti, C.dhotiSh, '#ffe28a', C.dhotiLine);
  s += stroke([[458, 1440], [490, 1432], [520, 1442]], 8, C.border) + stroke([[560, 1442], [590, 1432], [622, 1440]], 8, C.border);
  s += stroke([[540, 1170], [536, 1300], [540, 1390]], 3, C.dhotiLine, 0.5) + stroke([[520, 1180], [508, 1300]], 3, C.dhotiLine, 0.4) + stroke([[560, 1180], [572, 1300]], 3, C.dhotiLine, 0.4);
  s += soft(smooth([[436, 1138], [644, 1138], [648, 1166], [432, 1166]]), C.border, '#b02e26', '#f06a5a', '#8a1f18', { lw: 3 });
  // ---- body (small rounded torso) ----
  const tb = smooth([[470, 935 - lift], [610, 935 - lift], [652, 980 - lift], [656, 1080], [640, 1160], [440, 1160], [424, 1080], [428, 980 - lift]]);
  s += soft(tb, C.skin, C.skinSh, C.skinLt, C.skinLine, { cx: 0.35, cy: 0.25 });
  // sacred thread, quiver strap, uttariya, necklace
  s += stroke([[606, 950 - lift], [560, 1040], [470, 1150]], 4, C.thread, 0.95);
  s += stroke([[452, 948 - lift], [530, 1040], [628, 1152]], 14, C.quiverLine) + stroke([[452, 948 - lift], [530, 1040], [628, 1152]], 9, C.quiver);
  s += soft(smooth([[556, 930 - lift], [632, 934 - lift], [672, 962 - lift], [676, 1000 - lift], [654, 1004], [642, 1070], [656, 1140], [640, 1200], [662, 1236], [624, 1226], [612, 1150], [618, 1070], [610, 1000], [586, 962 - lift]]), C.utt, C.uttSh, '#ffc08a', C.uttLine);
  s += stroke([[640, 960 - lift], [660, 975 - lift]], 3, C.uttLine, 0.6) + stroke([[630, 1030], [628, 1120], [638, 1200]], 3, C.uttLine, 0.5);
  s += stroke([[hx - 44, 942 - lift], [hx, 990 - lift], [hx + 44, 942 - lift]], 8, look === 'B' ? C.goldLine : C.gold) + (look === 'B' ? stroke([[hx - 44, 942 - lift], [hx, 990 - lift], [hx + 44, 942 - lift]], 4.5, C.gold) : '');
  s += `<circle cx="${hx}" cy="${992 - lift}" r="9" fill="${C.border}"/>`;
  // ---- noodle arms and round mitten hands ----
  const SL = [440, 976 - lift], SR = [640, 976 - lift];
  const HL = [lerp(404, 524, pr), lerp(1196, 1062, pr)], HR = [lerp(676, 556, pr), lerp(1196, 1062, pr)];
  const bendL = [lerp(-10, -52, pr), lerp(0, 42, pr)], bendR = [lerp(10, 52, pr), lerp(0, 42, pr)];
  const aL = noodle(SL, HL, bendL, 50, 38), aR = noodle(SR, HR, bendR, 50, 38);
  s += soft(aL.d, C.skin, C.skinSh, C.skinLt, C.skinLine) + soft(aR.d, C.skin, C.skinSh, C.skinLt, C.skinLine);
  // bangles at the wrists
  [aL, aR].forEach(a => { const q = a.pts[14], r = a.pts[16]; const ang = Math.atan2(r[1] - q[1], r[0] - q[0]); const nx = -Math.sin(ang) * 19, ny = Math.cos(ang) * 19; s += `<path d="M${f(q[0] - nx)},${f(q[1] - ny)} L${f(q[0] + nx)},${f(q[1] + ny)}" stroke="${look === 'B' ? C.goldLine : C.gold}" stroke-width="10" stroke-linecap="round"/>` + (look === 'B' ? `<path d="M${f(q[0] - nx)},${f(q[1] - ny)} L${f(q[0] + nx)},${f(q[1] + ny)}" stroke="${C.gold}" stroke-width="6" stroke-linecap="round"/>` : ''); });
  // hands: round mittens at rest; in pranam they stand up and meet as one soft leaf at the chest
  const mit = (H, sd) => {
    const up = pr, ang = lerp(90, -90 + sd * -6, up) * Math.PI / 180, w = lerp(30, 19, up), L = lerp(48, 66, up);
    const tip = [H[0] + Math.cos(ang) * L, H[1] + Math.sin(ang) * L], nx = -Math.sin(ang), ny = Math.cos(ang);
    const pts = [[H[0] - nx * w * 0.8, H[1] - ny * w * 0.8], [H[0] - nx * w + Math.cos(ang) * L * 0.55, H[1] - ny * w + Math.sin(ang) * L * 0.55], tip, [H[0] + nx * w + Math.cos(ang) * L * 0.55, H[1] + ny * w + Math.sin(ang) * L * 0.55], [H[0] + nx * w * 0.8, H[1] + ny * w * 0.8]];
    let o = soft(smooth(pts), C.skin, C.skinSh, C.skinLt, C.skinLine, { lw: 3.5 });
    // a little thumb bump on the inner side
    const th = [H[0] + nx * w * sd * -0.9 + Math.cos(ang) * 14, H[1] + ny * w * sd * -0.9 + Math.sin(ang) * 14];
    o += `<circle cx="${f(th[0])}" cy="${f(th[1])}" r="11" fill="${C.skin}"${look === 'B' ? ` stroke="${C.skinLine}" stroke-width="3"` : ''}/>`;
    return o;
  };
  s += mit(HL, -1) + mit(HR, 1);
  // ---- head ----
  let h = '';
  // ears + earrings
  [-1, 1].forEach(sd => { h += soft(`M${hx + sd * 132},${hy + 10} C${hx + sd * 172},${hy - 6} ${hx + sd * 176},${hy + 60} ${hx + sd * 132},${hy + 66} Z`, C.skin, C.skinSh, C.skinLt, C.skinLine, { lw: 3.5 });
    h += `<circle cx="${hx + sd * 150}" cy="${hy + 92}" r="14" fill="${C.gold}"${look === 'B' ? ` stroke="${C.goldLine}" stroke-width="3"` : ''}/><circle cx="${hx + sd * 150}" cy="${hy + 92}" r="5.5" fill="${C.border}"/>`; });
  // face: big soft round shape, fuller cheeks
  const face = smooth([[hx - 140, hy - 30], [hx - 136, hy + 60], [hx - 104, hy + 130], [hx - 50, hy + 166], [hx, hy + 172], [hx + 50, hy + 166], [hx + 104, hy + 130], [hx + 136, hy + 60], [hx + 140, hy - 30], [hx + 100, hy - 120], [hx, hy - 150], [hx - 100, hy - 120]]);
  h += soft(face, C.skin, C.skinSh, C.skinLt, C.skinLine, { cx: 0.4, cy: 0.35, r: 0.8 });
  // hair front: soft fringe, swept to both sides
  h += soft(smooth([[hx - 146, hy - 10], [hx - 140, hy - 110], [hx - 80, hy - 168], [hx, hy - 182], [hx + 80, hy - 168], [hx + 140, hy - 110], [hx + 146, hy - 10], [hx + 120, hy - 70], [hx + 70, hy - 104], [hx + 10, hy - 110], [hx - 10, hy - 100], [hx - 70, hy - 104], [hx - 120, hy - 70]]), C.hair, C.hairLine, C.hairLt, C.hairLine);
  h += stroke([[hx - 96, hy - 140], [hx - 50, hy - 158]], 6, C.hairLt, 0.8) + stroke([[hx + 40, hy - 160], [hx + 86, hy - 144]], 6, C.hairLt, 0.8);
  // topknot bun with a gold band
  h += soft(smooth([[hx - 62, hy - 184], [hx - 56, hy - 240], [hx, hy - 262], [hx + 56, hy - 240], [hx + 62, hy - 184]]), C.hair, C.hairLine, C.hairLt, C.hairLine);
  h += `<path d="M${hx - 64},${hy - 192} Q${hx},${hy - 172} ${hx + 64},${hy - 192} L${hx + 62},${hy - 176} Q${hx},${hy - 156} ${hx - 62},${hy - 176} Z" fill="${C.gold}"${look === 'B' ? ` stroke="${C.goldLine}" stroke-width="3"` : ''}/>`;
  h += `<circle cx="${hx}" cy="${hy - 176}" r="8" fill="${C.border}"/>`;
  // tilak: white U with a red line
  h += `<path d="M${hx - 13},${hy - 96} L${hx - 10},${hy - 50} Q${hx},${hy - 38} ${hx + 10},${hy - 50} L${hx + 13},${hy - 96}" fill="none" stroke="${C.tilakW}" stroke-width="7" stroke-linecap="round"/><path d="M${hx},${hy - 92} L${hx},${hy - 52}" stroke="${C.tilakR}" stroke-width="6" stroke-linecap="round"/>`;
  // brows: soft short arcs
  [-1, 1].forEach(sd => h += stroke([[hx + sd * 88, hy - 30], [hx + sd * 62, hy - 42], [hx + sd * 36, hy - 36]], 7, C.hairLine, 0.9));
  // eyes: big gentle lotus-shaped eyes with a large iris and two highlights; close to a soft smiling curve
  [-1, 1].forEach(sd => {
    const ex = hx + sd * 62, ey = hy + 26;
    if (eye > 0.1) {
      const hh = 26 * eye, id = 'e' + (UID++), o = sd * 44, ix = -sd * 40;
      // almond: inner corner low and round, outer corner lifted and pointed (lotus petal)
      const sh = `M${ex + ix},${ey + 4} C${ex + ix * 0.6},${ey - hh} ${ex + o * 0.5},${ey - hh - 6} ${ex + o},${ey - 10} C${ex + o * 0.5},${ey + hh * 0.7} ${ex + ix * 0.5},${ey + hh * 0.8} ${ex + ix},${ey + 4} Z`;
      h += `<clipPath id="${id}"><path d="${sh}"/></clipPath><path d="${sh}" fill="${C.eyeW}"/><g clip-path="url(#${id})"><circle cx="${ex}" cy="${ey}" r="24" fill="${C.iris}"/><circle cx="${ex}" cy="${ey + 8}" r="14" fill="${C.irisLt}" opacity=".7"/><circle cx="${ex + 9}" cy="${ey - 8}" r="7" fill="#fff"/><circle cx="${ex - 8}" cy="${ey + 10}" r="3.5" fill="#fff" opacity=".9"/></g>`;
      h += `<path d="M${ex + ix - 3},${ey + 5} C${ex + ix * 0.6},${ey - hh - 2} ${ex + o * 0.5},${ey - hh - 8} ${ex + o + sd * 4},${ey - 12}" fill="none" stroke="${C.hairLine}" stroke-width="6.5" stroke-linecap="round"/>`;
      h += `<path d="M${ex + ix * 0.6},${ey + hh * 0.55} C${ex},${ey + hh * 0.85} ${ex + o * 0.5},${ey + hh * 0.6} ${ex + o},${ey - 10}" fill="none" stroke="${C.hairLine}" stroke-width="2.5" opacity=".5"/>`;
    } else {
      h += `<path d="M${ex - 34},${ey - 4} Q${ex},${ey + 20} ${ex + 34},${ey - 4}" fill="none" stroke="${C.hairLine}" stroke-width="7" stroke-linecap="round"/>`;
    }
  });
  // blush, tiny nose, soft smile
  h += `<ellipse cx="${hx - 98}" cy="${hy + 86}" rx="26" ry="14" fill="${C.blush}" opacity=".45"/><ellipse cx="${hx + 98}" cy="${hy + 86}" rx="26" ry="14" fill="${C.blush}" opacity=".45"/>`;
  h += `<path d="M${hx - 6},${hy + 74} Q${hx},${hy + 80} ${hx + 6},${hy + 74}" fill="none" stroke="${C.skinLine}" stroke-width="4" stroke-linecap="round" opacity=".7"/>`;
  h += `<path d="M${hx - 22},${hy + 108} Q${hx},${hy + 124} ${hx + 22},${hy + 108}" fill="none" stroke="${C.mouth}" stroke-width="6" stroke-linecap="round"/>`;
  s += `<g transform="rotate(${f(tilt)} ${hx} ${hy + 160})">${h}</g>`;
  // in pranam the joined hands come in front of the chin area: redraw them on top
  if (pr > 0.6) s += mit(HL, -1) + mit(HR, 1);
  return s;
}
const defs = `<defs><filter id="chSoft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="6"/></filter></defs>`;
module.exports = { build, defs, C };
