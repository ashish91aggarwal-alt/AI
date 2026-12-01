// Shani margi reel v7.1 ("stuck since July" -> 11 Dec turn). Voice: Sakshi records it herself; audio/guide_voice.wav is a
// local Piper guide on the same timing. All frames by code. Render: DRAW_FPS=24 DUR=16.2 node ../../cartoon-puppet/render.js reel.js out/a.mp4
// Batch A: S1 hook (0-3.4), S2 eight stuck cards with stamp hits (3.4-13.8), S3 "mehnat poori, result nahi" (13.8-16.2).
const path = require('path');
const CP = path.resolve(__dirname, '../../cartoon-puppet');
const CARDS = require(path.join(CP, 'stuck_cards'));
const { actor, DEFS: ADEFS } = require(path.join(CP, 'actors'));
const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const easeOut = x => { x = clamp(x); return 1 - (1 - x) ** 3; };
const backOut = x => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const lerp = (a, b, k) => a + (b - a) * k;
const hover = (t, a = 1) => ({ x: a * (6 * Math.sin(t * 0.37) + 3 * Math.sin(t * 0.83 + 1)), y: a * (5 * Math.sin(t * 0.29 + 2) + 2 * Math.sin(t * 0.71)) });
const FONT = 'Poppins, Montserrat, Arial, sans-serif';
const INK = '#14110f';
const T = (x, y, s, size, col, o = '') => `<text x="${x}" y="${y}" font-family="${FONT}" font-weight="800" font-size="${size}" fill="${col}" text-anchor="middle" ${o}>${s}</text>`;
const A = (x, y, s, size, fill, o = '') => `<text x="${x}" y="${y}" font-family="Anton, Impact, sans-serif" font-size="${size}" fill="${fill}" text-anchor="middle" stroke="#000" stroke-width="${size * 0.16}" paint-order="stroke" stroke-linejoin="round" letter-spacing="1" filter="url(#ds)" ${o}>${s}</text>`;
const title = (lines, y, size, a = 1, col) => `<g opacity="${a}" transform="rotate(-2 540 ${y})">` + lines.map((l, i) => A(540, y + i * size * 1.1, l, size * 1.1, 'url(#gold)')).join('') + '</g>';

const DEFS = `<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b0"/><stop offset="0.5" stop-color="#ffcf3a"/><stop offset="1" stop-color="#e08a10"/></linearGradient><filter id="ds" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="4" flood-color="#000" flood-opacity="0.6"/></filter><radialGradient id="vig" cx="0.5" cy="0.45" r="0.75"><stop offset="0.5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.7"/></radialGradient>
<radialGradient id="lampG" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffd58a" stop-opacity="0.55"/><stop offset="1" stop-color="#ffd58a" stop-opacity="0"/></radialGradient>`;

// ---------- S1 hook: a wall calendar stuck on JULY; its pages lift and fall back but never turn ----------
function calendar(month, sub, flut) { // centred at 0,0, 600 x 640
  let g = `<rect x="-310" y="-300" width="620" height="660" rx="18" fill="#000" opacity="0.35" transform="translate(12 18)"/>`;
  g += `<rect x="-300" y="-300" width="600" height="640" rx="16" fill="#fbf6ea" stroke="${INK}" stroke-width="7"/>`;
  for (let k = 0; k < 3; k++) { // fluttering top pages lifting from the rings and dropping back
    const lift = flut * (1 - k * 0.3), ang = -18 * lift;
    g += `<g transform="rotate(${ang} 0 -300)"><rect x="-300" y="-300" width="600" height="${110 + k * 6}" rx="10" fill="${['#f4efe2', '#efe8d8', '#e8e0cc'][k]}" stroke="${INK}" stroke-width="3" opacity="${0.9 * lift}"/></g>`;
  }
  g += `<rect x="-300" y="-300" width="600" height="150" rx="16" fill="#b3122a" stroke="${INK}" stroke-width="7"/>`;
  g += T(0, -195, month, 92, '#fff4d8', 'letter-spacing="6"') + T(0, -122, sub, 34, '#f6d26a');
  for (let r = 0; r < 5; r++) for (let c = 0; c < 7; c++) { const d = r * 7 + c - 2; if (d < 1 || d > 31) continue; const x = -255 + c * 85, y = -60 + r * 76;
    g += T(x, y + 14, d, 38, d >= 27 ? '#b3122a' : '#3a3026'); if (d === 27) g += `<circle cx="${x}" cy="${y}" r="34" fill="none" stroke="#c4121f" stroke-width="6"/>`; }
  for (const x of [-180, -60, 60, 180]) g += `<rect x="${x - 8}" y="-322" width="16" height="44" rx="8" fill="#555" stroke="${INK}" stroke-width="3"/>`;
  return g;
}
function shotS1(t) {
  const hv = hover(t, 1.2), push = 1 + 0.05 * ease(t / 3.4);
  const beat = (tt) => { const p = (tt % 0.9) / 0.9; return Math.exp(-p * 9) + 0.6 * Math.exp(-Math.max(0, p - 0.18) * 9) * (p > 0.18 ? 1 : 0); };
  const flut = 0.5 + 0.5 * Math.sin(t * 7.5) * Math.sin(t * 2.1 + 0.6), thump = beat(t);
  let o = `<rect width="${W}" height="${H}" fill="#1b2134"/>`;
  for (let k = 0; k < 24; k++) o += `<rect x="${k * 46}" y="0" width="2" height="${H}" fill="#232a40"/>`; // wallpaper stripes
  o += `<circle cx="300" cy="420" r="420" fill="url(#lampG)"/>`;
  o += `<g transform="translate(${540 + hv.x} ${1040 + hv.y}) scale(${1.3 * push * (1 + 0.012 * thump)})">${calendar('JULY', '2026', flut)}</g>`;
  const ta = ease((t - 0.25) / 0.35), ts = lerp(1.25, 1, backOut((t - 0.25) / 0.45));
  o += `<g transform="translate(540 420) scale(${ts}) translate(-540 -420)">${title(['KYA AAPKA KAAM BHI', 'JULY SE ATKA HAI?'], 390, 78, ta)}</g>`;
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)"/>`;
}

// ---------- S2 eight stuck cards fly in, a red stamp slams each on the beat, they pile up and the light drains ----------
const LAND = [3.5, 5.6, 6.56, 7.76, 10.4, 10.78, 11.4, 12.04]; // each card lands on its word in the guide voice (Whisper times); Sakshi's cue sheet uses the same times
const C0 = LAND[0], CD = 1.12;
const FROM = [[-900, 300, -40], [900, -200, 35], [0, 1500, -10], [-900, -300, 30], [900, 400, -30], [-700, 1300, 20], [800, 1200, -25], [0, -1400, 15]];
const REST = [[-14, 10, -3], [16, -8, 2.5], [-8, 14, -1.5], [12, 6, 3], [-16, -6, -2.5], [10, 12, 1.5], [-6, -10, -3.5], [4, 4, 1]];
// grid: 3 x 3, the eight cards round a centre tile, so all the stuck lives can be seen together
const GS = 0.345, GW = 900 * GS, GH = 700 * GS, GG = 12, GX0 = (W - 3 * GW - 2 * GG) / 2, GY0 = 560;
const cellPos = (i) => { const idx = i < 4 ? i : i + 1, c = idx % 3, r = Math.floor(idx / 3); return [GX0 + GW / 2 + c * (GW + GG), GY0 + GH / 2 + r * (GH + GG)]; };
const goGrid = (i) => i < 7 ? Math.max(LAND[i] + 0.35, Math.min(LAND[i] + 0.9, LAND[i + 1] - 0.1)) : LAND[i] + 0.9;
function cardAt(i, t, extra = {}) { // flies in big on its word, takes its stamp, then settles into its grid cell
  const L = LAND[i], k = easeOut((t - L + 0.32) / 0.32), G = goGrid(i), m = ease((t - G) / 0.3);
  const [fx, fy, fr] = FROM[i], [rx, ry, rr] = REST[i], [gx, gy] = cellPos(i);
  const bx = 540 + lerp(fx, rx * 0.4, k), by = 880 + lerp(fy, ry * 0.4, k), br = lerp(fr, rr, k), bs = lerp(0.8, 1.0, k);
  const x = lerp(bx, gx, m), y = lerp(by, gy, m), r = lerp(br, 0, m), s = lerp(bs, GS, m);
  const st = clamp((t - (L + 0.14)) / 0.12);
  return `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s}) translate(-450 -350)">${CARDS.card(i, { stamp: st, dim: extra.dim || 0, short: m > 0.5, up: extra.up, cid: extra.cid || '' })}</g>`;
}
function centreTile(t, n, up, k = 1) {
  const [x, y] = [W / 2, GY0 + GH * 1.5 + GG], a = clamp(k);
  return `<g opacity="${a}" transform="translate(${x} ${y})"><rect x="${-GW / 2}" y="${-GH / 2}" width="${GW}" height="${GH}" rx="12" fill="${up ? '#1f7a3a' : '#1a1f30'}" stroke="${up ? '#ffcf4a' : '#c4121f'}" stroke-width="6"/>` +
    (up ? T(0, -40, '11 DEC', 52, '#ffcf4a') + T(0, 14, 'SHANI', 44, '#fff') + T(0, 62, 'MARGI', 44, '#fff')
        : T(0, -46, 'JULY SE', 40, '#f6d26a') + T(0, 22, `${n} KAAM`, 56, '#fff') + T(0, 74, 'ATKE', 40, '#ff6a6a')) + '</g>';
}
function stampHit(t) { // impact strength for flash and shake, peaking on each stamp frame
  let m = 0; for (let i = 0; i < 8; i++) { const ts = LAND[i] + 0.26; const d = t - ts; if (d >= 0 && d < 0.25) m = Math.max(m, Math.exp(-d * 18)); } return m;
}
function shotS2(t) {
  const hv = hover(t, 0.8), hit = stampHit(t), shake = 7 * hit;
  const last = LAND[7] + 0.5, drain = ease((t - last) / 1.2);
  let o = `<rect width="${W}" height="${H}" fill="${drain > 0 ? '#151a28' : '#1b2134'}"/>`;
  for (let k = 0; k < 24; k++) o += `<rect x="${k * 46}" y="0" width="2" height="${H}" fill="#232a40"/>`;
  const push = 1 + 0.04 * ease((t - last) / 2.5);
  o += `<g transform="translate(${540 + hv.x + shake * Math.sin(t * 90)} ${960 + hv.y + shake * Math.cos(t * 77)}) scale(${push}) translate(-540 -960)">`;
  const n = LAND.filter(x => t >= x + 0.26).length;
  if (t > LAND[0]) o += centreTile(t, n, false, ease((t - LAND[0]) / 0.3));
  const order = [...Array(8).keys()].filter(i => t >= LAND[i] - 0.32).sort((a, b) => (t >= goGrid(a) + 0.3 ? 0 : 1) - (t >= goGrid(b) + 0.3 ? 0 : 1) || a - b);
  for (const i of order) o += cardAt(i, t, { dim: 0.3 * drain });
  o += '</g>';
  if (hit > 0.05) o += `<rect width="${W}" height="${H}" fill="#fff" opacity="${0.22 * hit}"/>`;
  return o + `<rect width="${W}" height="${H}" fill="#000" opacity="${0.35 * drain}"/><rect width="${W}" height="${H}" fill="url(#vig)"/>`;
}

// ---------- S3 "mehnat poori, par result nahi": the interview candidate at his desk, the pile above him, the clock stops ----------
function clockFace(r, hh, mm, ss) {
  const a = (q, n) => q / n * 2 * Math.PI;
  let g = `<circle r="${r}" fill="#f6f1e4" stroke="${INK}" stroke-width="10"/>`;
  for (let k = 0; k < 12; k++) g += `<rect x="-5" y="${-r + 14}" width="10" height="${k % 3 ? 22 : 38}" fill="${INK}" transform="rotate(${k * 30})"/>`;
  const hand = (ang, len, w, col) => `<rect x="${-w / 2}" y="${-len}" width="${w}" height="${len + 18}" rx="${w / 2}" fill="${col}" transform="rotate(${ang * 180 / Math.PI})"/>`;
  return g + hand(a(hh % 12 + mm / 60, 12), r * 0.5, 16, INK) + hand(a(mm, 60), r * 0.75, 11, INK) + hand(a(ss, 60), r * 0.82, 5, '#c4121f') + `<circle r="14" fill="#c4121f" stroke="${INK}" stroke-width="3"/>`;
}
function shotS3(t, t0) {
  const u = t - t0, hv = hover(t, 0.8);
  // the second hand runs, slows and stops dead on "nahi"
  const stopAt = 2.0, sec = u < stopAt ? 8 * (u - u * u / (2 * stopAt)) : 8 * stopAt / 2;
  let o = `<rect width="${W}" height="${H}" fill="#121624"/>`;
  for (let k = 0; k < 24; k++) o += `<rect x="${k * 46}" y="0" width="2" height="${H}" fill="#1a2032"/>`;
  // the pile of cards, dark, hanging above
  o += `<g transform="translate(${hv.x * 0.5} ${260 + hv.y * 0.5 - 20 * ease(u / 2.4)}) scale(0.5) translate(630 0)">`;
  for (let i = 0; i < 8; i++) o += `<g transform="translate(${450 + REST[i][0] * 3} ${350 + REST[i][1] * 3 + i * 6}) rotate(${REST[i][2] * 2}) translate(-450 -350)">${CARDS.card(i, { stamp: 1, dim: 0.62 })}</g>`;
  o += '</g>';
  // the candidate at his desk at night, head lowered over the dark phone
  o += `<circle cx="540" cy="1150" r="560" fill="url(#lampG)"/>`;
  o += `<rect x="-20" y="1420" width="1120" height="540" fill="#4a2e1a" stroke="${INK}" stroke-width="6"/><rect x="-20" y="1420" width="1120" height="22" fill="#6a4428"/>`;
  const br = Math.sin(u * 2.2);
  o += `<g transform="translate(${540 + hv.x * 0.3} ${1090 + br * 2}) scale(1.05)">${actor({ skin: '#c98a5e', hair: 'side', attire: 'shirt', c1: '#eef2f8', tie: '#2f4f8a', longSleeve: true }, { pose: u < 0.5 ? 'desk' : 'head', eye: lerp(0.6, 0.3, ease(u / 2)), worry: 1, lookY: 6, headRot: 4, headDrop: 14 + 4 * ease(u / 2) })}</g>`;
  // wall clock, the second hand slowing to a stop
  o += `<g transform="translate(${860 + hv.x * 0.2} ${900})">${clockFace(105, 1, 40, sec)}</g>`;
  o += `<g transform="translate(300 1470) rotate(-6)"><rect x="-50" y="-24" width="100" height="48" rx="10" fill="#111" stroke="${INK}" stroke-width="4"/></g>`; // the phone, face down and silent
  o += title(['MEHNAT POORI, RESULT NAHI'], 640, 56, ease((u - 0.2) / 0.3));
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)"/>`;
}


// ================= Batch B =================
const SS = require(path.join(CP, 'shani_scripture'));
const { planet } = require('./film');
const BR = (t) => 3 * Math.sin(t * 1.7);
// AI still art for Shani (owner 1 Dec 14:26 IST: static Shani shots may use GPT images); data URIs loaded once
const fs = require('fs');
const ART = {};
const artURI = (name) => ART[name] || (ART[name] = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'art', name + '.png')).toString('base64'));
const useArt = process.env.ART !== '0';
const artImg = (name, cx, top, w) => `<image href="${artURI(name)}" x="${cx - w / 2}" y="${top}" width="${w}" height="${w * 1.5}" preserveAspectRatio="xMidYMid meet"/>`;
function stars(t, n = 90, seed = 3) { let g = ''; for (let k = 0; k < n; k++) { const x = (k * 137.5 + seed * 41) % W, y = (k * 89.3 + seed * 13) % 1500, tw = 0.5 + 0.5 * Math.sin(t * (1 + (k % 5) * 0.3) + k); g += `<circle cx="${x}" cy="${y}" r="${1.2 + (k % 3)}" fill="#fff" opacity="${0.25 + 0.6 * tw}"/>`; } return g; }
// orbit arc across the sky: x from 80 to 1000, a gentle dome
const ARC = (k) => [80 + 920 * k, 700 - 240 * Math.sin(Math.PI * k)];
function orbit(kNow, trail, dir, label, labCol, t) {
  let g = `<path d="M80 700 Q540 220 1000 700" fill="none" stroke="#8aa0ff" stroke-opacity="0.35" stroke-width="4" stroke-dasharray="14 12"/>`;
  for (let j = 1; j <= 10; j++) { const kk = clamp(kNow - dir * j * trail / 10); const [x, y] = ARC(kk); g += `<circle cx="${x}" cy="${y}" r="${30 - j * 2.4}" fill="#d8c08a" opacity="${0.22 - j * 0.02}"/>`; } // ghost trail behind the motion
  const [x, y] = ARC(kNow);
  g += `<circle cx="${x}" cy="${y}" r="110" fill="url(#lampG)" opacity="0.8"/>` + planet('Shani', x, y, 56, t);
  if (label) g += T(x < 540 ? x + 312 : x - 312, y + 14, label, 40, labCol, `stroke="${INK}" stroke-width="7" paint-order="stroke"`);
  return g;
}
function bahi(open, flip, glow, x, y, s) { // red cloth ledger lying open; a page flips back over the spine; gold lines light up one by one
  let g = `<g transform="translate(${x} ${y}) scale(${s})">`;
  g += `<path d="M-330 -10 L330 -10 L350 230 L-350 230Z" fill="#7a1018" stroke="${INK}" stroke-width="6"/>`;
  for (const sd of [-1, 1]) { g += `<path d="M0 0 Q${sd * 160} -30 ${sd * 320} -6 L${sd * 330} 210 Q${sd * 160} 188 0 214Z" fill="#f6ecd2" stroke="${INK}" stroke-width="5"/>`;
    for (let r = 0; r < 7; r++) { const yy = 26 + r * 26, w = 250, lit = clamp(glow * 7 - r - (sd > 0 ? 0 : 0.5)); g += `<line x1="${sd * 40}" y1="${yy}" x2="${sd * (40 + w)}" y2="${yy + 4}" stroke="#6a5a3a" stroke-width="3.4"/>`; if (lit > 0) g += `<line x1="${sd * 40}" y1="${yy - 2}" x2="${sd * (40 + w * lit)}" y2="${yy + 2 + 4 * lit}" stroke="#ffcf4a" stroke-width="6" stroke-linecap="round"/><circle cx="${sd * (40 + w * lit)}" cy="${yy + 2}" r="${10 * lit}" fill="#ffe7a0" opacity="${0.7 * lit}"/>`; } }
  if (flip > 0 && flip < 1) { const sx = Math.cos(Math.PI * flip); g += `<g transform="scale(${sx} 1)"><path d="M0 0 Q160 -40 320 -14 L330 204 Q160 180 0 214Z" fill="${sx > 0 ? '#efe3c4' : '#e6d6b0'}" stroke="${INK}" stroke-width="4"/></g>`; }
  g += `<line x1="0" y1="-4" x2="0" y2="216" stroke="${INK}" stroke-width="5"/></g>`;
  return g;
}
function shotS4(t, t0) { // 16.4-24.8: up into the night sky; Shani's planet runs backward (vakri since 27 July); Shani opens his bahi and checks the old hisaab
  const u = t - t0, hv = hover(t, 1), rise = 1 - easeOut(u / 0.7); // the sky drops into frame from above (crane up out of the room)
  let o = `<rect width="${W}" height="${H}" fill="#0a1024"/><g transform="translate(0 ${-900 * rise})"><rect y="-900" width="${W}" height="${H + 900}" fill="#0a1024"/>`;
  o += `<rect y="1100" width="${W}" height="820" fill="#0e1630"/>` + stars(t);
  const kNow = 0.72 - 0.4 * ease((u - 0.4) / 7.5); // retrograde: drifting back along the arc
  o += `<g transform="translate(${hv.x * 0.4} ${hv.y * 0.4})">${orbit(kNow, 0.12, -1, u > 0.8 ? '◀ VAKRI · 27 JULY SE' : '', '#ffcf4a', t)}</g>`;
  // Shani dev, four-armed, calm, crow at his side; breathing; eyes lowered to the ledger
  o += useArt ? `<g transform="translate(540 1300) scale(${1 + 0.05 * ease(u / 9)}) translate(-540 -1300)">` + artImg('shani_1_standing', 540 + hv.x, 520 + hv.y, 930) + [...Array(18).keys()].map(q => `<circle cx="${(q * 167 + u * 45) % 1080}" cy="${1750 - ((q * 89 + u * 110) % 1400)}" r="${2 + q % 3}" fill="#cfe0ff" opacity="${0.35 + 0.35 * Math.sin(u * 3 + q)}"/>`).join('') + '</g>' : `<g transform="translate(${540 + hv.x} ${1980 + hv.y}) scale(0.78) translate(-540 -1745)">${SS.draw({ vahana: 'crow', breath: BR(t), headRot: -2 + 1.5 * Math.sin(u * 0.6), lid: 0.55, look: 0 })}</g>`;
  // the bahi floats in front of him; pages flip back (right to left over the spine) from 20.4; gold lines from 21.2
  const fl = (u - 4.6) % 0.7 / 0.7, flipping = u > 4.6 && u < 6.7;
  if (!useArt) o += bahi(1, flipping ? 1 - fl : 0, ease((u - 4.8) / 3.0), 540 + hv.x * 1.3, 1480 + hv.y * 1.3 + 6 * Math.sin(u * 1.3), 0.95);
  o += '</g>';
  o += title(['SAZA NAHI, HISAAB KI JAANCH'], 330, 54, ease((u - 5.3) / 0.4)) ;
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)"/>`;
}
// Vikramaditya: ink silhouette on a warm scroll; a king in rags walks through the seasons; crown and ring return; palace lamps light
function walker(x, y, s, ph, crown, rags, lean, u) { // king in profile facing right: turban, beard, torn shawl that flutters, dhoti, walking staff;
  // legs step through hip, knee and ankle; the staff is planted ahead on every other step; shoulders bent forward by `lean`
  const C = '#1a0e08';
  const leg = (a, b) => { const kn = [Math.sin(a) * 118, Math.cos(a) * 118], an = [kn[0] + Math.sin(a + b) * 118, kn[1] + Math.cos(a + b) * 118]; return `<path d="M0 0 L${kn[0]} ${kn[1]} L${an[0]} ${an[1]}" stroke="${C}" stroke-width="40" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M${an[0] - 14} ${an[1] - 6} L${an[0] + 44} ${an[1] + 6} L${an[0] + 40} ${an[1] + 20} L${an[0] - 16} ${an[1] + 18}Z" fill="${C}"/>`; };
  const a1 = 0.42 * Math.sin(ph), a2 = -0.42 * Math.sin(ph), k1 = -Math.max(0, 0.75 * Math.sin(ph + 1.2)), k2 = -Math.max(0, 0.75 * Math.sin(ph + 1.2 + Math.PI));
  const bob = -9 * Math.abs(Math.cos(ph));
  let g = `<g transform="translate(${x} ${y + bob}) scale(${s})">`;
  g += `<g transform="translate(0 -40)">${leg(a2, k2)}</g>`;
  // shawl streaming behind, torn edge fluttering
  const fl = (k) => 14 * Math.sin(u * 6 + k);
  const shawl = rags ? `M-10 -300 Q-90 -280 -150 -200 L${-190 + fl(0)} -120 L${-160 + fl(1)} -132 L${-176 + fl(2)} -90 L${-140 + fl(3)} -104 L${-150 + fl(4)} -60 L${-110 + fl(5)} -80 L-60 -150Z` : `M-10 -300 Q-90 -280 -150 -200 L${-180 + fl(0) * 0.6} -60 L-60 -120Z`;
  g += `<g transform="rotate(${lean} 0 -40)">`;
  g += `<path d="${shawl}" fill="${C}"/>`;
  g += `<path d="M-50 -310 Q10 -330 50 -300 L60 -40 L-56 -40Z" fill="${C}"/>`; // torso
  g += `<path d="M-56 -60 L60 -60 L70 70 ${rags ? 'L50 52 L36 78 L18 56 L0 82 L-18 58 L-36 80 L-52 56' : 'L-60 70'}Z" fill="${C}"/>`; // dhoti, torn hem
  // head in profile: turban, nose, beard
  g += `<g transform="translate(14 -360)"><path d="M-40 0 Q-46 -50 0 -54 Q40 -52 44 -10 L52 6 L44 12 L46 30 Q30 60 0 58 Q-34 54 -40 0Z" fill="${C}"/>`;
  g += `<path d="M44 18 Q40 70 6 84 Q-12 70 -6 50Z" fill="${C}"/>`; // beard
  g += `<path d="M-48 -22 Q-44 -82 6 -86 Q52 -84 52 -30 Q30 -50 0 -46 Q-30 -44 -48 -22Z" fill="${C}"/><path d="M-48 -22 Q-70 -10 -66 20" stroke="${C}" stroke-width="14" fill="none"/>`; // turban with a tail
  if (crown > 0) g += `<g transform="translate(4 ${-92 - 240 * (1 - crown)})"><path d="M-44 24 L-38 -26 L-18 2 L0 -40 L18 2 L38 -26 L44 24Z" fill="#ffcf4a" stroke="#7a5a10" stroke-width="5"/><circle cx="0" cy="6" r="8" fill="#c4121f"/></g>`;
  g += '</g>';
  // arm and staff: the staff tip is planted ahead and swings with the step
  const sa = 0.25 * Math.sin(ph), hand = [70 + 40 * Math.sin(ph), -200];
  g += `<path d="M30 -290 L${hand[0] - 10} -240 L${hand[0]} ${hand[1]}" stroke="${C}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  g += `<line x1="${hand[0] - 30 * Math.sin(sa)}" y1="-290" x2="${hand[0] + 160 * Math.sin(sa) + 30}" y2="200" stroke="#2a1a10" stroke-width="12" stroke-linecap="round"/>`;
  g += `</g><g transform="translate(0 -40)">${leg(a1, k1)}</g>`;
  return g + '</g>';
}
function shotS5(t, t0) { // 25.2-31.0: the king walks through rain and cold toward his palace; the crown settles on his turban; lamps light one by one
  const u = t - t0, D = 5.8, hv = hover(t, 0.6), push = 1 + 0.03 * ease(u / D);
  const seasons = ['#e8c88a', '#9fb7c4', '#c9d4d8', '#e0b070'];
  const si = clamp(u / 3.6) * 3, s0 = Math.floor(si), sk = si - s0;
  const mix = (a, b, k) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); };
  const sky = u < 3.6 ? mix(seasons[s0], seasons[Math.min(3, s0 + 1)], sk) : seasons[3];
  let o = `<rect width="${W}" height="${H}" fill="${sky}"/><g transform="translate(540 1100) scale(${push}) translate(-540 -1100)">`;
  if (u > 1.0 && u < 2.6) for (let k = 0; k < 60; k++) { const x = (k * 97 + u * 300) % W, y = (k * 53 + u * 900) % 1500; o += `<line x1="${x}" y1="${y}" x2="${x - 10}" y2="${y + 40}" stroke="#4a6a80" stroke-width="3" opacity="0.55"/>`; }
  if (u > 2.3 && u < 3.8) for (let k = 0; k < 50; k++) { const x = (k * 131 + 40 * Math.sin(u + k)) % W, y = (k * 71 + u * 160) % 1500; o += `<circle cx="${x}" cy="${y}" r="5" fill="#fff" opacity="0.8"/>`; }
  o += `<path d="M-100 1320 Q540 1180 1180 1320 L1180 2100 L-100 2100Z" fill="#3a2a1a"/>`;
  o += `<g transform="translate(${800 + hv.x * 0.3} 1080)"><path d="M-170 140 L-170 -20 L-120 -60 L-120 -120 Q-80 -190 -40 -120 L-40 -60 L40 -60 L40 -120 Q80 -190 120 -120 L120 -60 L170 -20 L170 140Z" fill="#2a1c12"/>`;
  for (let k = 0; k < 6; k++) { const lit = clamp((u - 3.6 - k * 0.32) / 0.25); o += `<circle cx="${-120 + k * 48}" cy="${40 + (k % 2) * 40}" r="${10 + 34 * lit}" fill="#ffd58a" opacity="${0.4 * lit}"/><rect x="${-130 + k * 48}" y="${30 + (k % 2) * 40}" width="20" height="26" fill="${lit > 0.5 ? '#ffcf4a' : '#1a120c'}"/>`; }
  o += '</g>';
  // walks the whole time, slowing near the palace; enters fully in frame
  const pos = (q) => 130 + 420 * (1 - Math.exp(-q / 3.2)) / (1 - Math.exp(-D / 3.2));
  const wx = pos(u), ph = u * lerp(5.2, 3.4, clamp(u / D));
  const crown = ease((u - 3.6) / 0.8), lean = lerp(12, 0, ease((u - 3.9) / 1.0));
  o += walker(wx + hv.x * 0.5, 1330, 1.0, ph, crown, crown < 0.6, lean, u);
  if (crown > 0.6) o += `<circle cx="${wx + 20}" cy="${1330 - 470}" r="${150 * crown}" fill="#ffe7a0" opacity="${0.25 * crown}"/>`;
  o += '</g>';
  o += `<rect width="${W}" height="${H}" fill="#3a2008" opacity="0.12"/>`;
  o += `<g opacity="${ease((u - 0.2) / 0.4)}">${T(540, 340, 'RAJA VIKRAMADITYA', 66, '#2a1408', `stroke="#fff6e4" stroke-width="8" paint-order="stroke" letter-spacing="2"`)}</g>`;
  o += `<g>${T(540, 440, u < 2.8 ? 'SAB KHOYA…' : u < 4.0 ? 'DHEERAJ RAKHA…' : 'SAB WAPAS PAAYA', 54, u < 4.0 ? '#4a2a14' : '#b3122a', `stroke="#fff6e4" stroke-width="8" paint-order="stroke"`)}</g>`;
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)"/>`;
}
function shotPause(t, t0) { // 31.0-31.8: silence; Shani's eyes close; a held breath of light
  const u = t - t0, hv = hover(t, 0.5);
  let o = `<rect width="${W}" height="${H}" fill="#070b18"/>` + stars(t, 50, 7);
  o += `<circle cx="540" cy="700" r="${500 + 120 * u}" fill="url(#lampG)" opacity="${0.4 + 0.5 * u}"/>`;
  o += useArt ? artImg('shani_3_eyes_closed', 540 + hv.x, 120, 1240 + 40 * u) : `<g transform="translate(${540 + hv.x} ${2900}) scale(1.6) translate(-540 -1745)">${SS.draw({ vahana: 'crow', breath: BR(t), lid: lerp(0.55, 1, ease(u / 0.5)) })}</g>`;
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)"/>`;
}

// ================= Batch C =================
function sunrise(k) { // warm sky gradient strength 0..1
  const mix = (a, b, q) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], q)).toString(16).padStart(2, '0')).join(''); };
  const top = mix('#0a1024', '#f39a4a', k), mid = mix('#0e1630', '#ffd27a', k), bot = mix('#0e1630', '#ffe9b8', k);
  return `<linearGradient id="sr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="0.6" stop-color="${mid}"/><stop offset="1" stop-color="${bot}"/></linearGradient>`;
}
function shotS6a(t, t0) { // 31.8-36.6: the planet halts, then swings forward; 11 DECEMBER flares; sunrise floods behind Shani
  const u = t - t0, hv = hover(t, 1);
  const halt = clamp(u / 2.4), fwd = ease((u - 2.5) / 2.3); // turns forward on "seedhe" (34.3 s)
  const kNow = 0.32 - 0.03 * easeOut(halt) + 0.5 * fwd; // last backward creep, stop, then forward
  const sr = ease((u - 2.6) / 2.0);
  let o = `<defs>${sunrise(sr)}</defs><rect width="${W}" height="${H}" fill="url(#sr)"/>` + `<g opacity="${1 - sr}">${stars(t)}</g>`;
  o += `<circle cx="540" cy="${1500 - 420 * sr}" r="${260 + 40 * sr}" fill="#fff1c2" opacity="${0.9 * sr}"/><circle cx="540" cy="${1500 - 420 * sr}" r="${620}" fill="url(#lampG)" opacity="${sr}"/>`;
  o += `<g transform="translate(${hv.x * 0.4} ${hv.y * 0.4})">${orbit(kNow, fwd > 0 ? 0.12 : 0.03, fwd > 0 ? 1 : -1, fwd > 0.05 ? '11 DECEMBER · MARGI ▶' : '', fwd > 0.05 ? '#fff6e4' : '#ffcf4a', t)}</g>`;
  const flare = Math.exp(-Math.max(0, u - 2.5) * 4) * (u > 2.5 ? 1 : 0);
  if (flare > 0.02) { const [x, y] = ARC(kNow); o += `<circle cx="${x}" cy="${y}" r="${200 * flare + 60}" fill="#fff6d0" opacity="${0.8 * flare}"/>`; }
  o += useArt ? (u < 2.5 ? `<g transform="translate(540 1300) scale(${1 + 0.045 * ease(u / 2.5)}) translate(-540 -1300)">` + `<circle cx="540" cy="900" r="${520 + 160 * ease(u / 2.5)}" fill="url(#lampG)" opacity="${0.4 + 0.6 * ease(u / 2.5)}"/>` + artImg('shani_1_standing', 540 + hv.x, 520 + hv.y, 930) + [...Array(22).keys()].map(q => `<circle cx="${(q * 149 + u * 60) % 1080}" cy="${1700 - ((q * 83 + u * 140) % 1300)}" r="${2 + q % 3}" fill="#fff2c0" opacity="${0.5 + 0.4 * Math.sin(u * 4 + q)}"/>`).join('') + '</g>' : artImg('shani_4_sunrise', 540 + hv.x, 330 + hv.y, 1060)) : `<g transform="translate(${540 + hv.x} ${1980 + hv.y}) scale(0.78) translate(-540 -1745)">${SS.draw({ vahana: 'crow', breath: BR(t), lid: lerp(1, 0.35, ease((u - 0.2) / 0.8)), headRot: 1.5 * Math.sin(u * 0.5) })}</g>`;
  o += title(['SHANI SEEDHE CHALENGE'], 330, 60, ease((u - 2.4) / 0.25), sr > 0.5 ? '#2a1408' : '#fff6e4');
  if (u >= 2.5 && u < 2.58) o += `<rect width="${W}" height="${H}" fill="#fff" opacity="0.45"/>`; // drum-slam flash, 2 frames, on "seedhe"
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)" opacity="${1 - 0.6 * sr}"/>`;
}
function roomDawn(t, u, look, phone, extra = '', bright = 0) { // the candidate's room at dawn: window light, clock running, calendar flipping to December
  const hv = hover(t, 0.6);
  let o = `<rect width="${W}" height="${H}" fill="${bright ? '#f1d9a6' : '#3a3a52'}"/>`;
  for (let k = 0; k < 24; k++) o += `<rect x="${k * 46}" y="0" width="2" height="${H}" fill="${bright ? '#e8cc92' : '#44445e'}"/>`;
  o += `<g transform="translate(80 450)"><rect width="300" height="380" fill="#ffd994" stroke="${INK}" stroke-width="8"/><rect x="146" width="8" height="380" fill="${INK}"/><rect y="186" width="300" height="8" fill="${INK}"/><circle cx="220" cy="300" r="50" fill="#fff1c2"/></g>`;
  o += `<path d="M80 450 L380 450 L1080 1500 L520 1500Z" fill="#ffe2a0" opacity="0.22"/>`; // a beam of morning light
  const months = ['JULY', 'AUG', 'SEPT', 'OCT', 'NOV', 'DECEMBER'], mi = Math.min(5, Math.floor(clamp((u - 0.2) / 1.6) * 5.99));
  o += `<g transform="translate(880 820) scale(0.36)">${calendar(months[mi], mi === 5 ? '11 · MARGI' : '2026', mi < 5 ? 1 : 0)}</g>`;
  o += `<g transform="translate(900 520)">${clockFace(70, 7, 10 + u / 60, u)}</g>`;
  o += `<rect x="-20" y="1420" width="1120" height="540" fill="#6a4428" stroke="${INK}" stroke-width="6"/><rect x="-20" y="1420" width="1120" height="22" fill="#8a5a32"/>`;
  o += `<g transform="translate(${540 + hv.x * 0.3} ${1090 + 2 * Math.sin(u * 2)}) scale(1.05)">${actor({ skin: '#c98a5e', hair: 'side', attire: 'shirt', c1: '#eef2f8', tie: '#2f4f8a', longSleeve: true }, { pose: phone ? 'phone' : 'desk', eye: lerp(0.35, 0.95, look), worry: lerp(1, bright ? 0 : 0.25, look), lookY: lerp(6, -3, look), headRot: lerp(4, 0, look), headDrop: lerp(14, -4, look), smile: (bright ? 0.95 : 0.35) * look, prop: phone || '' })}</g>`;
  return o + extra;
}
function shotS6b(t, t0) { // 36.6-40.4: the same grid in morning light; card by card the faces lift, the red stamp turns into a green CHAL PADA
  const u = t - t0, hv = hover(t, 0.8);
  let o = `<defs>${sunrise(1)}</defs><rect width="${W}" height="${H}" fill="url(#sr)"/>`;
  for (let k = 0; k < 14; k++) { const a = k / 14 * 360 + u * 12; o += `<path d="M540 960 L${540 + 1600 * Math.cos(a * Math.PI / 180 - 0.06)} ${960 + 1600 * Math.sin(a * Math.PI / 180 - 0.06)} L${540 + 1600 * Math.cos(a * Math.PI / 180 + 0.06)} ${960 + 1600 * Math.sin(a * Math.PI / 180 + 0.06)}Z" fill="#fff6d0" opacity="0.18"/>`; } // turning rays
  o += `<g transform="translate(${hv.x} ${hv.y})">`;
  o += centreTile(t, 8, u > 0.3, 1);
  for (let i = 0; i < 8; i++) {
    const tf = 0.3 + i * 0.3, f = clamp((u - tf) / 0.28), sx = Math.cos(Math.PI * f), up = f > 0.5;
    const pop = 1 + 0.1 * Math.sin(Math.PI * clamp((u - tf - 0.28) / 0.3)) + 0.07 * ease((u - tf) / 1.2); const [gx, gy] = cellPos(i);
    o += `<g transform="translate(${gx} ${gy}) scale(${Math.abs(sx) * GS * pop} ${GS * pop}) translate(-450 -350)">${CARDS.card(i, { stamp: up ? clamp((u - tf - 0.14) / 0.12) : 1, short: !up, up, cid: 'p' })}</g>`;
    if (up) for (let q = 0; q < 6; q++) { const a = q / 6 * 6.28 + i, d = 60 + 160 * clamp((u - tf - 0.14) / 0.6); o += `<circle cx="${gx + Math.cos(a) * d}" cy="${gy + Math.sin(a) * d * 0.7}" r="${6 * (1 - clamp((u - tf - 0.14) / 0.6))}" fill="#ffcf4a"/>`; } // sparkle burst
  }
  o += '</g>';
  o += title(['RUKA KAAM, PHIR SE CHALE'], 440, 58, ease((u - 0.1) / 0.3));
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)" opacity="0.35"/>`;
}
function bigCard(lines, sub, k, col = '#b3122a', icon = '') { // a do-this card that pops in
  const s = backOut(k), a = clamp(k * 3);
  let g = `<g opacity="${a}" transform="translate(540 560) scale(${0.6 + 0.4 * s}) translate(-420 -170)">`;
  g += `<rect x="10" y="14" width="840" height="${sub ? 360 : 300}" rx="28" fill="#000" opacity="0.35"/><rect width="840" height="${sub ? 360 : 300}" rx="28" fill="#fff6e4" stroke="${INK}" stroke-width="8"/>`;
  g += `<rect width="840" height="90" rx="28" fill="${col}"/><rect y="60" width="840" height="30" fill="${col}"/>`;
  g += lines.map((l, i) => T(420, 64 + i * 110 + (i ? 70 : 0), l, i ? 64 : 46, i ? '#1a1410' : '#fff6e4')).join('');
  if (sub) g += T(420, 300, sub, sub.length > 20 ? 42 : 48, col, `stroke="#fff6e4" stroke-width="2" paint-order="stroke"`);
  return g + icon + '</g>';
}
function shotS7(t, t0, noCards = false) { // 40.4-48.8: he picks up the phone and sends one follow-up; only that card's bar starts moving; do-this cards
  const u = t - t0, look = 1;
  const sent = ease((u - 1.4) / 0.4);
  const phone = `<g transform="translate(70 130) rotate(-10)"><rect x="-74" y="-126" width="148" height="244" rx="18" fill="#111" stroke="${INK}" stroke-width="5"/><rect x="-64" y="-112" width="128" height="212" fill="#e9edf3"/><rect x="-64" y="-112" width="128" height="38" fill="#3d5a80"/>` +
    `<rect x="-58" y="-62" width="116" height="36" rx="8" fill="#cfe8c9"/><rect x="-58" y="${-16 + 30 * (1 - sent)}" width="116" height="46" rx="8" fill="#d6f0d0" opacity="${sent}"/></g>`;
  let o = roomDawn(t, 3 + u, look, phone, '', 1);
  for (let q = 0; q < 18; q++) { const x = (q * 173 + u * 40) % W, y = 300 + (q * 97 + u * 60) % 1100; o += `<circle cx="${x}" cy="${y}" r="${3 + (q % 3)}" fill="#fff6c0" opacity="${0.4 + 0.4 * Math.sin(u * 3 + q)}"/>`; } // warm motes in the sunlight
  // the interview card, small, top: its progress bar starts moving once the message is sent (not completed)
  const prog = 0.18 + 0.22 * ease((u - 1.8) / 4);
  const mini = 1 - ease((u - 2.6) / 0.3);
  if (mini > 0) o += `<g opacity="${mini}"><g transform="translate(540 420) scale(0.36) translate(-450 -350)">${CARDS.card(0, { stamp: 1 })}</g>`;
  o += `<g transform="translate(360 570)"><rect width="360" height="30" rx="15" fill="#2a2e36" stroke="${INK}" stroke-width="4"/><rect x="4" y="4" width="${352 * prog}" height="22" rx="11" fill="#3db86a"/>${T(180, 72, u > 1.8 ? 'FOLLOW-UP BHEJA ✓' : '', 32, '#fff6e4', `stroke="${INK}" stroke-width="6" paint-order="stroke"`)}</g>`;
  if (mini > 0) o += '</g>';
  if (!noCards && u > 2.7 && u < 5.6) o += bigCard(['DO THIS', '1 RUKA KAAM'], 'EK KADAM PHIR SE', ease((u - 2.8) / 0.35));
  if (!noCards && u > 5.5) o += bigCard(['SHANIVAAR 12 DEC', 'HANUMAN CHALISA'], 'kisi mehnatkash ko THANK YOU', ease((u - 5.6) / 0.35), '#c46a12', `<g transform="translate(760 40)"><path d="M0 -20 Q14 0 0 20 Q-14 0 0 -20Z" fill="#ffcf4a"/></g>`);
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)" opacity="0.6"/>`;
}
function shotS8(t, t0) { // 48.3-59: CTA. The planet glides forward through the whole shot; slow push-in; light sweeps the card; "1 dost" pops on "dost"
  const u = t - t0, hv = hover(t, 0.6), push = 1 + 0.03 * ease(u / 10.7);
  let o = `<defs>${sunrise(1)}</defs><rect width="${W}" height="${H}" fill="url(#sr)"/><g transform="translate(540 1000) scale(${push}) translate(-540 -1000)">`;
  o += `<g transform="translate(${hv.x * 0.4} ${hv.y * 0.4 + 120})">${orbit(0.12 + 0.76 * clamp(u / 10.7), 0.12, 1, '', '', t)}</g>`;
  const k1 = ease((u - 0.2) / 0.4), pulse = 1 + 0.065 * Math.max(0, Math.sin(u * 5.5)) * (u > 1 ? 1 : 0);
  o += `<g opacity="${k1}" transform="translate(540 1000) scale(${0.9 * (0.8 + 0.2 * backOut((u - 0.2) / 0.5))}) translate(-460 -260)">`;
  o += `<rect x="12" y="16" width="920" height="520" rx="34" fill="#000" opacity="0.3"/><rect width="920" height="520" rx="34" fill="#fff6e4" stroke="${INK}" stroke-width="9"/>`;
  o += T(460, 110, 'MARGI SHANI', 76, '#b3122a') + T(460, 200, 'APNI RASHI KA UPAAY', 60, '#1a1410');
  o += `<g transform="translate(460 360) scale(${pulse})"><rect x="-330" y="-62" width="660" height="124" rx="62" fill="#1f7a3a" stroke="${INK}" stroke-width="7"/>${T(0, 22, 'LINK PAR CLICK', 58, '#fff')}</g>`;
  const sw = ((u - 1.0) % 2.5) / 2.5; if (u > 1.0) o += `<clipPath id="ctaClip"><rect width="920" height="520" rx="34"/></clipPath><g clip-path="url(#ctaClip)"><rect x="${-300 + 1500 * sw}" y="-40" width="140" height="600" fill="#ffffff" opacity="0.35" transform="skewX(-22)"/></g>`;
  o += `</g>`;
  const k2 = ease((u - 5.66) / 0.3);
  o += `<g opacity="${k2}" transform="translate(540 1385) scale(${0.85 + 0.15 * backOut((u - 5.66) / 0.45)})"><rect x="-380" y="-70" width="760" height="140" rx="30" fill="#2f6bff" stroke="${INK}" stroke-width="7"/>${T(-30, 24, '1 DOST KO BHEJIYE', 60, '#fff')}<path d="M300 -26 L346 0 L300 26Z" fill="#fff"/></g>`;
  o += '</g>';
  if (u < 0.125) o += `<rect width="${W}" height="${H}" fill="#2a1a10" opacity="${0.55 * (1 - u / 0.125)}"/>`; // ease the brightness jump over 3 frames
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)" opacity="0.5"/>`;
}
const SHOTS = [[0, 3.4, shotS1], [3.4, 13.8, shotS2], [13.8, 15.9, (t) => shotS3(t, 13.8)], [15.9, 25.2, (t) => shotS4(t, 15.9)], [25.2, 31.0, (t) => shotS5(t, 25.2)], [31.0, 31.8, (t) => shotPause(t, 31.0)], [31.8, 36.6, (t) => shotS6a(t, 31.8)], [36.6, 40.4, (t) => shotS6b(t, 36.6)], [40.4, 48.3, (t) => shotS7(t, 40.4)], [48.3, 59.0, (t) => shotS8(t, 48.3)]];
const DUR = +(process.env.DUR || 16.2);
function svg(t) {
  const s = SHOTS.find(([a, b]) => t >= a && t < b) || SHOTS[SHOTS.length - 1];
  // short cross-dissolves are avoided: hard cuts on the beat; a 2-frame white flash marks the S1->S2 cut
  let body = s[2](t);
  if (t >= 3.4 && t < 3.48) body += `<rect width="${W}" height="${H}" fill="#fff" opacity="0.5"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${DEFS}${CARDS.DEFS}</defs>${body}</svg>`;
}
module.exports = { DUR, svg, K: { artURI, A, T, title, DEFS, shotS4, shotPause, shotS6a, shotS6b, shotS7, bahi, stars, sunrise, orbit, ARC, cellPos, centreTile, GS, CARDS, actor, SS, clockFace } };
