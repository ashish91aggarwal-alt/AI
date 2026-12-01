// Shani margi event reel (ev-2026-12-11-shani-margi): cinematic cut, all code, frames rendered at zero tokens.
// Batch 1 = F1 HOOK (0-6.5 s). Later batches add F2.. F8 as their own shot functions.
// Render: DRAW_FPS=24 node ../../cartoon-puppet/render.js film.js out/batch1.mp4
const path = require('path');
const CP = path.resolve(__dirname, '../../cartoon-puppet');
const HR = require(path.join(CP, 'heroic'));
const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;
const mixHex = (a, b, k) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); };
const hover = (t, a = 1) => ({ x: a * (6 * Math.sin(t * 0.37) + 3 * Math.sin(t * 0.83 + 1)), y: a * (5 * Math.sin(t * 0.29 + 2) + 2 * Math.sin(t * 0.71)) }); // slow designed sines only

const DEFS = `
<filter id="sil" x="-20%" y="-20%" width="140%" height="140%">
  <feFlood flood-color="#0b0a14" result="dk"/><feComposite in="dk" in2="SourceAlpha" operator="in" result="body"/>
  <feOffset in="SourceAlpha" dx="0" dy="9" result="sh"/><feComposite in="SourceAlpha" in2="sh" operator="out" result="edge"/>
  <feFlood flood-color="#ffc15a"/><feComposite in2="edge" operator="in" result="rim0"/><feGaussianBlur in="rim0" stdDeviation="1.6" result="rim"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="22" result="gl0"/><feFlood flood-color="#ff9a3a" flood-opacity="0.55"/><feComposite in2="gl0" operator="in" result="glow"/>
  <feMerge><feMergeNode in="glow"/><feMergeNode in="body"/><feMergeNode in="rim"/></feMerge></filter>
<filter id="whip" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation="40 0"/></filter>
<radialGradient id="bloomG" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff4d0" stop-opacity="1"/><stop offset="0.45" stop-color="#fff4d0" stop-opacity="0.45"/><stop offset="1" stop-color="#fff4d0" stop-opacity="0"/></radialGradient>
<linearGradient id="pillarG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffd27a" stop-opacity="0"/><stop offset="0.35" stop-color="#ffe7a8" stop-opacity="0.35"/><stop offset="0.5" stop-color="#fff6d8" stop-opacity="0.7"/><stop offset="0.65" stop-color="#ffe7a8" stop-opacity="0.35"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></linearGradient>
<radialGradient id="vig" cx="0.5" cy="0.45" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.62"/></radialGradient>
<radialGradient id="corona" cx="0.5" cy="0.5" r="0.5"><stop offset="0.62" stop-color="#fff6d8" stop-opacity="0"/><stop offset="0.7" stop-color="#fff6d8" stop-opacity="0.95"/><stop offset="0.78" stop-color="#ffcf7a" stop-opacity="0.45"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0"/></radialGradient>
<radialGradient id="sunG" cx="0.45" cy="0.42" r="0.6"><stop offset="0" stop-color="#fff3c2"/><stop offset="0.7" stop-color="#ffd36a"/><stop offset="1" stop-color="#f6a63a"/></radialGradient>`;

// ---------- F1 HOOK: Suryalok sky, the eclipse closes over the sun ----------
function shotF1(t) {
  const D = 6.5, u = t / D;
  const ecl = ease((t - 3.6) / 2.0);          // moon slides in from off-frame, fully closed at 5.6 s (on "nahi")
  const cold = clamp(0.8 * ecl * ecl + 0.2 * ease((t - 5.6) / 0.9)); // the light cools gradually as the moon covers the sun
  const cam = 1 - (1 - u) * (1 - u);            // push-in from below, moving from frame 0, easing out
  const hv = hover(t);
  const SUN = [540, 560], R = 250;
  // sky bands (silkscreen), warm -> cold
  const warm = ['#3a1206', '#6e2410', '#a83e16', '#d86a22', '#f09a3a', '#f6c060'];
  const coldC = ['#05070e', '#0b1224', '#132036', '#1c2e48', '#28405e', '#3a587a'];
  let bg = '';
  const bandY = [0, 300, 560, 820, 1060, 1300];
  for (let i = 0; i < 6; i++) bg += `<rect x="-200" y="${bandY[i] - 60}" width="${W + 400}" height="${(bandY[i + 1] || H + 200) - bandY[i] + 120}" fill="${mixHex(warm[i], coldC[i], cold)}"/>`;
  // sun rings (parallax 0.3)
  const sR = 1 + 0.04 * cam, sx = hv.x * 0.3, sy = hv.y * 0.3 - 20 * cam;
  let rings = '';
  for (let k = 7; k >= 1; k--) rings += `<circle cx="${SUN[0]}" cy="${SUN[1]}" r="${R + k * 64}" fill="${mixHex(k % 2 ? '#e88a32' : '#f4ab4a', k % 2 ? '#101a2c' : '#18263c', cold)}" opacity="${(0.55 + 0.05 * (7 - k)) * (1 - 0.5 * ecl)}"/>`;
  // god rays (rotate very slowly), fade with the eclipse
  let rays = '';
  for (let k = 0; k < 18; k++) { const a = (k / 18) * Math.PI * 2 + t * 0.03; rays += `<path d="M${SUN[0]} ${SUN[1]} L${SUN[0] + Math.cos(a - 0.04) * 1400} ${SUN[1] + Math.sin(a - 0.04) * 1400} L${SUN[0] + Math.cos(a + 0.04) * 1400} ${SUN[1] + Math.sin(a + 0.04) * 1400}Z" fill="#fff1c4" opacity="${0.07 * (1 - ecl)}"/>`; }
  const sun = `<circle cx="${SUN[0]}" cy="${SUN[1]}" r="${R}" fill="url(#sunG)"/>`;
  const mx = lerp(SUN[0] + 1000, SUN[0], ecl), my = lerp(SUN[1] - 140, SUN[1], ecl);
  const moon = `<circle cx="${mx}" cy="${my}" r="${R + 2}" fill="#07080f"/>`;
  const corona = ecl > 0.97 ? `<circle cx="${SUN[0]}" cy="${SUN[1]}" r="${R * 1.45}" fill="url(#corona)" opacity="${ease((t - 5.55) / 0.4)}"/>` +
    `<circle cx="${SUN[0] + R * 0.94 + 30}" cy="${SUN[1] + R * 0.34 + 30}" r="${22 * (1 - ease((t - 5.6) / 0.5))}" fill="#fffbe8"/>` : ''; // diamond-ring flash as it closes
  // cloud floor of Suryalok, two parallax bands
  const cf = (y, col, amp, ph, par) => { let d = `M-300 ${H + 200} L-300 ${y}`; for (let x = -300; x <= W + 300; x += 60) d += ` L${x} ${y + amp * Math.sin(x * 0.012 + ph)}`; return `<path d="${d} L${W + 300} ${H + 200}Z" fill="${col}" transform="translate(${hv.x * par} ${hv.y * par})"/>`; };
  const clouds = cf(1460, mixHex('#f2b65a', '#25364e', cold), 26, 1, 0.6) + cf(1600, mixHex('#e49440', '#1a2638', cold), 34, 3, 0.9) + cf(1760, mixHex('#c8702a', '#111a2a', cold), 22, 5, 1.2);
  // Shani from behind: the real model through a hard-alpha silhouette with a warm rim; breath through the shoulders, gaze up
  const br = 2.5 + 2.5 * Math.sin(t * 2 * Math.PI / 4.2);
  const shani = `<g filter="url(#sil)" transform="translate(${540 + hv.x * 1.2} ${1935 + hv.y * 1.2}) scale(0.7) translate(-540 -1745)">${SS.draw({ vahana: 'crow', breath: br, headRot: -1.5 * ease((t - 1) / 3) })}</g>`;
  // embers / dust drifting up in the light (deterministic)
  let motes = '';
  for (let k = 0; k < 26; k++) { const x = (k * 137.5) % W, sp = 18 + (k % 5) * 6, y = H - ((t * sp + k * 211) % (H + 200)); motes += `<circle cx="${x + 14 * Math.sin(t * 0.6 + k)}" cy="${y}" r="${1.6 + (k % 3)}" fill="${mixHex('#ffd27a', '#9fb8d8', cold)}" opacity="${0.5 * (1 - 0.6 * cold)}"/>`; }
  // camera: push-in from below on the whole world, with per-layer parallax above
  const fl = Math.max(0, 1 - Math.abs(t - 5.6) / 0.06);
  const s = 1 + 0.11 * cam, ty = -60 * cam;
  const world = `<g transform="translate(540 1100) scale(${s}) translate(-540 ${-1100 + ty})">${bg}<g transform="translate(${sx} ${sy}) scale(${sR}) translate(${-(sR - 1) * SUN[0] / sR} ${-(sR - 1) * SUN[1] / sR})">${rays}${rings}${sun}${moon}${corona}</g>${fl > 0 ? `<rect x="-300" y="-300" width="${W + 600}" height="${H + 600}" fill="#ffb347" opacity="${0.5 * fl}"/><g transform="translate(${sx} ${sy}) scale(${sR}) translate(${-(sR - 1) * SUN[0] / sR} ${-(sR - 1) * SUN[1] / sR})">${moon}</g>` : ''}${clouds}${shani}${motes}</g>`; // impact flash on the sky layer only, behind the silhouette
  // impact flash on the closing (orange, never an inverted frame)
  const flash = '';
  // hook text from frame 0, kinetic settle, fades at the end of the shot
  const tk = ease(t / 0.35), to = 1 - ease((t - 6.0) / 0.45);
  const title = `<g opacity="${to}" transform="translate(540 380) scale(${lerp(0.94, 1, tk)})" font-family="Arial Black, Arial, sans-serif" font-weight="900" text-anchor="middle" letter-spacing="-1">
    <text y="0" font-size="96" textLength="760" lengthAdjust="spacingAndGlyphs" fill="#fff" stroke="#3a1a04" stroke-width="10" paint-order="stroke">KYA SHANI SIRF</text>
    <text y="110" font-size="90" textLength="900" lengthAdjust="spacingAndGlyphs" fill="${mixHex('#ffd34a', '#cfe0ff', cold)}" stroke="#3a1a04" stroke-width="10" paint-order="stroke">PARESHAN KARTE HAIN?</text></g>`;
  return world + `<rect width="${W}" height="${H}" fill="url(#vig)"/>` + flash + title;
}


const HM = require(path.join(CP, 'hanuman_mature'));
const SS = require(path.join(CP, 'shani_scripture')); // owner pick C (1 Dec 10:43 IST): four arms, crow
const rnd = k => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------- shared plates ----------
function kashiPlate(t, cam, grade = 0) { // night ghat: sky bands, stars, far bank shikharas, river, steps with diyas
  const sky = ['#05081a', '#0a1230', '#122042', '#1a2c56'];
  let o = '';
  [0, 360, 700, 980].forEach((y, i) => { o += `<rect x="-500" y="${y - (i ? 400 : 1400)}" width="${W + 1000}" height="${(i < 3 ? [360, 700, 980][i] : 1300) - y + (i ? 400 : 1400)}" fill="${mixHex(sky[i], '#3a2a40', grade * 0.4)}"/>`; });
  return o;
}
function stars(t, rot = 0, n = 70) { let o = ''; for (let k = 0; k < n; k++) { const a = rnd(k) * Math.PI * 2 + rot, r = 120 + rnd(k + 9) * 1500, x = 540 + Math.cos(a) * r, y = -200 + Math.sin(a) * r * 0.9;
  if (y > 1000) continue; o += `<circle cx="${x}" cy="${y}" r="${1 + rnd(k + 3) * 2.2}" fill="#e8eeff" opacity="${0.4 + 0.5 * rnd(k + 5) * (0.7 + 0.3 * Math.sin(t * 2 + k))}"/>`; } return o; }
function starTrails(t, sweep) { let o = ''; for (let k = 0; k < 60; k++) { const a = rnd(k) * Math.PI * 2, r = 120 + rnd(k + 9) * 1100, cx = 540, cy = -200;
  const a2 = a + sweep; const p = (q) => [cx + Math.cos(q) * r, cy + Math.sin(q) * r * 0.9];
  const [x1, y1] = p(a), [x2, y2] = p(a2); if (Math.min(y1, y2) > 1000) continue;
  o += `<path d="M${x1} ${y1} A${r} ${r * 0.9} 0 0 ${sweep > 0 ? 1 : 0} ${x2} ${y2}" fill="none" stroke="#dfe8ff" stroke-width="${1.4 + rnd(k) * 1.6}" opacity="0.55"/>`; } return o; }
function farBank(par) { // shikharas and ghats across the river, silkscreen silhouettes
  let o = `<g transform="translate(${par.x} ${par.y})"><rect x="-500" y="960" width="${W + 1000}" height="140" fill="#0c1428"/>`;
  for (const [x, h, w] of [[-120, 300, 120], [60, 220, 90], [210, 360, 130], [380, 260, 100], [560, 420, 150], [760, 280, 110], [930, 340, 120], [1120, 240, 100]]) {
    o += `<path d="M${x - w} 1000 L${x - w * 0.8} ${1000 - h * 0.55} Q${x} ${1000 - h * 1.15} ${x + w * 0.8} ${1000 - h * 0.55} L${x + w} 1000Z" fill="#0f1a34"/><path d="M${x - 6} ${1000 - h * 0.98} L${x} ${1000 - h * 1.12} L${x + 6} ${1000 - h * 0.98}Z" fill="#0f1a34"/>`;
  }
  return o + '</g>';
}
function river(t, y0 = 1080, y1 = 1330, glow = 0) {
  let o = `<rect x="-500" y="${y0}" width="${W + 1000}" height="${y1 - y0}" fill="#0a1736"/>`;
  for (let k = 0; k < 14; k++) { const y = y0 + 16 + k * ((y1 - y0 - 20) / 14), x = ((k * 173 + t * (20 + k * 3)) % (W + 400)) - 200;
    o += `<rect x="${x}" y="${y}" width="${80 + (k % 4) * 40}" height="3" rx="1.5" fill="${mixHex('#3a5a96', '#ffe9b0', glow)}" opacity="${0.35 + 0.4 * glow}"/>`; }
  return o;
}
function steps(t, top = 1330) { // ghat steps toward the viewer with diyas on their edges
  let o = ''; const cols = ['#3a3346', '#332d40', '#2c2738', '#252131', '#1e1b29', '#1a1724', '#16141f', '#13111b', '#100e17', '#0d0c13'];
  for (let i = 0; i < 10; i++) { const y = top + i * 120; o += `<rect x="-500" y="${y}" width="${W + 1000}" height="122" fill="${cols[i]}"/><rect x="-500" y="${y}" width="${W + 1000}" height="10" fill="#4a4258"/>`; }
  for (let i = 0; i < 3; i++) for (let k = 0; k < 7; k++) { const x = 60 + k * 160 + (i % 2) * 80, y = top + i * 120 + 6;
    if (Math.abs(x - 540) < 200 && i === 0) continue;
    const fl = 0.85 + 0.15 * Math.sin(t * 9 + k * 2.1 + i) * Math.sin(t * 5.3 + k);
    o += `<ellipse cx="${x}" cy="${y}" rx="22" ry="8" fill="#7a3a12"/><circle cx="${x}" cy="${y - 20}" r="${46 * fl}" fill="#ffb347" opacity="0.16"/><path d="M${x - 7} ${y - 4} Q${x} ${y - 34 * fl} ${x + 7} ${y - 4}Z" fill="#ffd27a"/>`; }
  return o;
}
function bahi(x, y, glow = 1, op = 1) { // the karma ledger: red cloth binding, gold corners, a soft glow
  return `<g opacity="${op}"><circle cx="${x}" cy="${y}" r="${90 + 20 * glow}" fill="#ffd27a" opacity="${0.25 * glow}"/>` +
    `<rect x="${x - 62}" y="${y - 40}" width="124" height="80" rx="6" fill="#a8201a" stroke="#1a1008" stroke-width="4"/>` +
    `<rect x="${x - 54}" y="${y - 32}" width="108" height="64" rx="4" fill="none" stroke="#e9b934" stroke-width="3"/>` +
    `<path d="M${x - 62} ${y - 40} l18 0 l-18 18z M${x + 62} ${y - 40} l-18 0 l18 18z M${x - 62} ${y + 40} l18 0 l-18 -18z M${x + 62} ${y + 40} l-18 0 l18 -18z" fill="#e9b934"/>` +
    `<circle cx="${x}" cy="${y}" r="12" fill="#e9b934" stroke="#1a1008" stroke-width="2"/></g>`;
}
const BR = t => 2.5 + 2.5 * Math.sin(t * 2 * Math.PI / 4.2);

// ---------- F2 TAPASYA: Kashi ghat at night, seasons pass, the pillar of light, the bahi descends ----------
function shotF2(t, T0) { // local t from 0; abs = T0 + t
  const a = T0 + t, hv = hover(a);
  const crane = ease(t / 2.6), cy = lerp(380, 0, crane), sc = lerp(1.08, 1.0, crane); // crane down from the stars to Shani
  const seasons = clamp((a - 8.0) / 1.4), rain = Math.max(0, Math.sin(Math.PI * clamp((a - 8.3) / 0.8))), mist = Math.max(0, Math.sin(Math.PI * clamp((a - 8.9) / 0.9)));
  const pil = ease((a - 9.5) / 0.9), bloom = Math.max(0, 1 - Math.abs(a - 9.75) / 0.35);
  const bk = ease((a - 11.0) / 1.0), bglow = ease((a - 11.6) / 0.5);
  let o = kashiPlate(a, 0, pil * 0.6);
  o += seasons > 0 && seasons < 1 ? starTrails(a, 0.9 * seasons) : stars(a, 0);
  // the pillar of light rising from the river (Mahadev): no figure, light only
  if (pil > 0) {
    const top = lerp(1150, -600, pil);
    o += `<rect x="220" y="${top}" width="640" height="${1200 - top}" fill="url(#pillarG)" opacity="${pil.toFixed(3)}"/><rect x="478" y="${top}" width="124" height="${1200 - top}" rx="62" fill="#fff8e2" opacity="${(0.9 * pil).toFixed(3)}"/>`;
    for (let k = 0; k < 10; k++) { const ang = -Math.PI / 2 + (k - 4.5) * 0.17; o += `<path d="M540 1080 L${540 + Math.cos(ang - 0.03) * 1500} ${1080 + Math.sin(ang - 0.03) * 1500} L${540 + Math.cos(ang + 0.03) * 1500} ${1080 + Math.sin(ang + 0.03) * 1500}Z" fill="#fff1c4" opacity="${0.08 * pil}"/>`; }
  }
  o += farBank({ x: hv.x * 0.3, y: hv.y * 0.3 }) + river(a, 1080, 1330, pil);
  o += `<g transform="translate(${hv.x * 0.8} ${hv.y * 0.8})">${steps(a)}</g>`;
  // Shani in tapasya on the top step, trishul planted upright beside him
  const bahiFn = bk > 0 ? (x, y) => bahi(x, lerp(y - 420, y, bk), 0.4 + 0.6 * bglow) : null;
  const fig = `<g transform="translate(${540 + hv.x} ${1352 + hv.y}) scale(0.66) translate(-540 -1386)">${SS.drawSeated({ breath: BR(a), lid: 1, bahi: bahiFn })}</g>`;
  o += fig;
  if (pil > 0) o += `<g transform="translate(${540 + hv.x} ${1400 + hv.y}) scale(0.56) translate(-540 -1386)" opacity="${0.3 * pil}"><rect x="200" y="300" width="680" height="1090" fill="#ffd27a" style="mix-blend-mode:screen"/></g>`.replace('<rect', '<rect') && '';
  // rain and mist as the seasons pass
  if (rain > 0) for (let k = 0; k < 90; k++) { const x = rnd(k) * (W + 200) - 100, y = ((rnd(k + 4) * 2400 + a * 2600) % 2400) - 300; o += `<path d="M${x} ${y} l-10 46" stroke="#b8c8ee" stroke-width="2" opacity="${0.45 * rain}"/>`; }
  if (mist > 0) for (let k = 0; k < 5; k++) o += `<ellipse cx="${(k * 300 + a * 60) % (W + 600) - 300}" cy="${1230 + k * 50}" rx="420" ry="46" fill="#c8d4ee" opacity="${0.14 * mist}"/>`;
  if (bloom > 0) o += `<circle cx="540" cy="700" r="900" fill="url(#bloomG)" opacity="${(0.3 * bloom).toFixed(3)}"/>`; // feathered bloom, no hard edges
  const sc2 = sc * (1 + 0.05 * ease((t - 2.6) / 4.5));
  return `<g transform="translate(540 1200) scale(${sc2}) translate(-540 ${-1200 + cy})">${o}</g>`;
}

// ---------- F3 RAVAN: the grahas bow to a ten-headed shadow, Shani does not; whip pan into the cell ----------
function ravanShadow(x, y, s, sweep = 0, a = 0) { // one body: shoulders tapering to a waist that fades into darkness, arms angled out;
  // ten crowned heads in one row with clear gaps, short necks leaning in to the shoulders; main head biggest on the middle neck.
  // Every shape is one union: the rim light is a dilated copy of the whole silhouette behind it, so it shows only on the outer edge.
  let o = `<g transform="translate(${x} ${y}) scale(${s})">`;
  o += `<defs><linearGradient id="rvFade" gradientUnits="userSpaceOnUse" x1="0" y1="700" x2="0" y2="1350"><stop offset="0" stop-color="#14060a"/><stop offset="1" stop-color="#14060a" stop-opacity="0"/></linearGradient>`
    + `<linearGradient id="rvRim" gradientUnits="userSpaceOnUse" x1="0" y1="650" x2="0" y2="1150"><stop offset="0" stop-color="#ff7a3a" stop-opacity="0.5"/><stop offset="1" stop-color="#ff7a3a" stop-opacity="0"/></linearGradient>`
    + `<filter id="rvRimF" x="-10%" y="-10%" width="120%" height="120%"><feMorphology operator="dilate" radius="5"/></filter></defs>`;
  let d = `M-580 520 Q-600 440 -470 425 L-100 400 L100 400 L470 425 Q600 440 580 520 L470 700 Q400 820 390 950 Q370 1150 300 1420 L-300 1420 Q-370 1150 -390 950 Q-400 820 -470 700Z `;
  d += `M-590 450 Q-670 560 -705 800 L-745 1100 L-630 1112 L-604 800 Q-560 640 -440 540Z M590 450 Q670 560 705 800 L745 1100 L630 1112 L604 800 Q560 640 440 540Z `; // upper arms taper shoulder to elbow
  d += `M-62 270 L62 270 L90 420 L-90 420Z `;
  d += `M-680 500 a95 95 0 1 0 190 0 a95 95 0 1 0 -190 0Z M490 500 a95 95 0 1 0 190 0 a95 95 0 1 0 -190 0Z `; // round shoulder caps join arms, necks and torso
  const head = (hx, hy, k, r) => `<g transform="rotate(${r} ${hx} ${hy + 60 * k})"><ellipse cx="${hx}" cy="${hy}" rx="${52 * k}" ry="${64 * k}"/><path d="M${hx - 46 * k} ${hy - 40 * k} L${hx - 34 * k} ${hy - 104 * k} L${hx - 14 * k} ${hy - 84 * k} L${hx} ${hy - 132 * k} L${hx + 14 * k} ${hy - 84 * k} L${hx + 34 * k} ${hy - 104 * k} L${hx + 46 * k} ${hy - 40 * k}Z"/></g>`;
  let hs = '';
  for (const [side, n] of [[-1, 5], [1, 4]]) for (let i = 1; i <= n; i++) {
    const k = 0.72 - 0.01 * i, hx = side * (160 + (i - 1) * 124), bob = 6 * Math.sin(a * 1.7 + i * 1.3 + side), by = 440 + i * 14, hy = by - 125 - 6 * i + bob;
    const r = side * (2 + i) + 3 * Math.sin(a * 1.1 + i * 2.1 + side);
    const bx = side * Math.min(Math.abs(hx), 120 + i * 88);
    d += `M${hx - 20} ${hy + 30} L${hx + 20} ${hy + 30} L${bx + 34} ${by + 20} L${bx - 34} ${by + 20}Z `;
    hs += head(hx, hy, k, r);
  }
  hs += head(0, 220 + 4 * Math.sin(a * 1.3), 1.4, 1.5 * Math.sin(a * 0.9));
  const ang = -30 + 120 * sweep; // the commanding arm: round shoulder, tapered upper arm, round elbow, tapered forearm, fist
  const arm = `<g transform="rotate(${ang} 520 480)"><circle cx="530" cy="480" r="62"/><path d="M520 425 Q640 412 745 440 L905 398 L922 452 L752 515 Q640 540 520 540Z"/><circle cx="748" cy="477" r="40"/><circle cx="925" cy="424" r="50"/></g>`;
  const all = (f) => `<g fill="${f}">${d.split('Z').filter(q => q.trim()).map(q => `<path d="${q}Z"/>`).join('')}${hs}${arm}</g>`; // separate shapes, so winding never cuts holes
  o += `<g filter="url(#rvRimF)">${all('url(#rvRim)')}</g>` + all('url(#rvFade)');
  return o + '</g>';
}
function planet(name, x, y, r, a) { // each graha drawn as its planet: Surya fiery, Chandra cratered, Mangal red, Budh grey, Guru banded,
  // Shukra pale and clouded, Shani ringed, Rahu a dark eclipse disc with a red rim, Ketu a smoky comet with a tail
  const id = 'pl' + name, cp = `<clipPath id="${id}"><circle cx="${x}" cy="${y}" r="${r}"/></clipPath>`;
  const shade = `<circle cx="${x + r * 0.28}" cy="${y + r * 0.22}" r="${r}" fill="#000" opacity="0.32" clip-path="url(#${id})"/>`;
  const rim = `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="#120204" stroke-width="3"/>`;
  const C2 = (cx, cy, rr, f, op = 1) => `<circle cx="${cx}" cy="${cy}" r="${rr}" fill="${f}" opacity="${op}"/>`;
  let body = '';
  if (name === 'Surya') { let fl = ''; for (let k = 0; k < 14; k++) { const th = k / 14 * Math.PI * 2 + a * 0.6, l = r * (1.28 + 0.1 * Math.sin(a * 5 + k)); fl += `<path d="M${x + Math.cos(th - 0.18) * r * 0.9} ${y + Math.sin(th - 0.18) * r * 0.9} L${x + Math.cos(th) * l} ${y + Math.sin(th) * l} L${x + Math.cos(th + 0.18) * r * 0.9} ${y + Math.sin(th + 0.18) * r * 0.9}Z" fill="#ff9a2a"/>`; }
    return fl + C2(x, y, r, '#ffc93a') + C2(x - r * 0.2, y - r * 0.2, r * 0.6, '#ffe58a') + rim; }
  if (name === 'Chandra') body = C2(x, y, r, '#e4e6ee') + C2(x - r * 0.3, y - r * 0.2, r * 0.22, '#b8bccb') + C2(x + r * 0.35, y + r * 0.1, r * 0.16, '#b8bccb') + C2(x - r * 0.05, y + r * 0.45, r * 0.12, '#b8bccb') + C2(x + r * 0.1, y - r * 0.5, r * 0.1, '#c6cad8');
  if (name === 'Mangal') body = C2(x, y, r, '#c8452a') + `<path d="M${x - r} ${y + r * 0.1} Q${x} ${y - r * 0.2} ${x + r} ${y + r * 0.2} L${x + r} ${y + r * 0.45} Q${x} ${y + r * 0.1} ${x - r} ${y + r * 0.4}Z" fill="#8e2a18" clip-path="url(#${id})"/>` + `<ellipse cx="${x}" cy="${y - r * 0.92}" rx="${r * 0.35}" ry="${r * 0.12}" fill="#f4ece4" clip-path="url(#${id})"/>`;
  if (name === 'Budh') body = C2(x, y, r, '#9a9688') + C2(x - r * 0.3, y + r * 0.2, r * 0.18, '#7e7a6e') + C2(x + r * 0.3, y - r * 0.3, r * 0.14, '#7e7a6e') + C2(x + r * 0.2, y + r * 0.45, r * 0.1, '#86827a');
  if (name === 'Guru') { body = C2(x, y, r, '#e8cfa0'); for (const [dy, h, c] of [[-0.6, 0.16, '#c08a5a'], [-0.25, 0.14, '#b07448'], [0.12, 0.18, '#c99a66'], [0.5, 0.12, '#a86a40']]) body += `<rect x="${x - r}" y="${y + dy * r}" width="${2 * r}" height="${h * r}" fill="${c}" clip-path="url(#${id})"/>`; body += `<ellipse cx="${x + r * 0.3}" cy="${y + r * 0.3}" rx="${r * 0.2}" ry="${r * 0.11}" fill="#b0422a" clip-path="url(#${id})"/>`; }
  if (name === 'Shukra') body = C2(x, y, r, '#f2e6c4') + `<path d="M${x - r} ${y - r * 0.2} Q${x} ${y - r * 0.5} ${x + r} ${y - r * 0.1}" stroke="#dcc898" stroke-width="${r * 0.14}" fill="none" clip-path="url(#${id})"/><path d="M${x - r} ${y + r * 0.3} Q${x} ${y} ${x + r} ${y + r * 0.4}" stroke="#e6d6aa" stroke-width="${r * 0.12}" fill="none" clip-path="url(#${id})"/>`;
  if (name === 'Shani') { const ring = (front) => `<path d="M${x - r * 1.75} ${y + r * 0.1} A${r * 1.75} ${r * 0.42} 0 0 ${front ? 0 : 1} ${x + r * 1.75} ${y - r * 0.1}" fill="none" stroke="#d6c69a" stroke-width="${r * 0.16}" transform="rotate(-14 ${x} ${y})"/>`;
    return cp + ring(false) + C2(x, y, r, '#d8c08a') + `<rect x="${x - r}" y="${y - r * 0.2}" width="${2 * r}" height="${r * 0.16}" fill="#b89a60" clip-path="url(#${id})"/><rect x="${x - r}" y="${y + r * 0.25}" width="${2 * r}" height="${r * 0.12}" fill="#c4a870" clip-path="url(#${id})"/>` + shade + rim + ring(true); }
  if (name === 'Rahu') return C2(x, y, r * 1.18, '#c8401a', 0.55) + C2(x, y, r, '#0c0608') + `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="#ff7a3a" stroke-width="3" opacity="0.8"/>`;
  if (name === 'Ketu') { let tl = ''; for (let k = 0; k < 6; k++) tl += `<path d="M${x - r * 0.4 + k * r * 0.16} ${y} Q${x - r * 0.2 + k * 0.1 * r} ${y - r * 1.4} ${x - r * 0.8 + r * (k - 2.5) * 0.3} ${y - r * 2.6}" stroke="#a8a0b8" stroke-width="${r * 0.16}" fill="none" opacity="${0.45 - k * 0.05}"/>`;
    return tl + C2(x, y, r * 0.8, '#d8d0e6') + C2(x, y, r * 0.5, '#fff') ; }
  return cp + body + shade + rim;
}
const GRAHA = [['#ffcf4a', 'Surya'], ['#eef2ff', 'Chandra'], ['#e0442a', 'Mangal'], ['#4ac06a', 'Budh'], ['#f3b324', 'Guru'], ['#ffd8e8', 'Shukra'], ['#2f6bff', 'Shani'], ['#6a6a7a', 'Rahu'], ['#9a8a7a', 'Ketu']];
function ravanRoom(a, t, hv) {
  const bow = ease((a - 16.2) / 0.7), stand = ease((a - 17.7) / 0.4), hit = Math.max(0, 1 - Math.abs(a - 17.9) / 0.12);
  const sweep = ease((a - 18.15) / 0.5), u = clamp(t / 4.8), push = 1 - (1 - u) * (1 - u), sc = 1 + 0.045 * push;
  const pulse = 0.3 + 0.12 * Math.sin(a * 2 * Math.PI / 2.6), sway = 6 * Math.sin(a * 2 * Math.PI / 3.8), rise = 10 * Math.sin(a * 2 * Math.PI / 4.4);
  let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#3a0a0c"/>`;
  [[0, '#4a0e10'], [420, '#5a1412'], [840, '#6a1a14'], [1260, '#2a0608']].forEach(([y, c]) => { o += `<rect x="-500" y="${y}" width="${W + 1000}" height="460" fill="${c}"/>`; });
  o += `<circle cx="540" cy="700" r="${520 + 20 * Math.sin(a * 1.7)}" fill="#a02a16" opacity="${pulse + 0.2 * hit}"/>`;
  o += `<g transform="rotate(${sway * 0.15} 540 1100)">` + ravanShadow(600 + hv.x * 0.3 + sway, 270 + hv.y * 0.3 - 30 * push + rise, 0.72, sweep, a) + '</g>';
  o += `<rect x="-500" y="1370" width="${W + 1000}" height="700" fill="#1e0406"/>`;
  GRAHA.forEach(([c, n], i) => {
    const x = 108 + i * 108, isS = n === 'Shani', b = isS ? 0 : bow, y = 1250 + 80 * b + 3 * Math.sin(a * 2 + i);
    o += `<rect x="${x - 40}" y="1330" width="80" height="40" fill="#2a0a0c" stroke="#120204" stroke-width="3"/>`;
    if (isS) o += `<circle cx="${x}" cy="${y}" r="${80 + 40 * stand}" fill="#5a8aff" opacity="${(0.22 * stand + 0.3 * hit).toFixed(3)}"/>`;
    o += planet(n, x, y, isS ? 44 + 6 * stand : 42, a);
    if (!isS && b > 0) o += `<circle cx="${x}" cy="${y}" r="${50}" fill="#2a0608" opacity="${(0.55 * b).toFixed(3)}"/>`; // the bowing grahas dim
  });
  return `<g transform="translate(540 1000) scale(${sc}) translate(-540 -1000)">${o}</g>`;
}
function cellScene(a, hv) {
  const c = Math.max(0, a - 18.75), push = 1 - (1 - clamp(c / 2.6)) ** 2, sc = 1.0 + 0.08 * push;
  let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#07070c"/>`;
  for (let r = 0; r < 14; r++) for (let k = 0; k < 6; k++) { const x = -200 + k * 260 + (r % 2) * 130, y = -100 + r * 150; o += `<rect x="${x}" y="${y}" width="250" height="140" rx="10" fill="${mixHex('#12121c', '#1a1a26', rnd(r * 7 + k))}" stroke="#05050a" stroke-width="6"/>`; }
  o += `<path d="M560 -200 L640 -200 L900 1500 L380 1500Z" fill="#c8d6ff" opacity="0.13"/><rect x="560" y="120" width="80" height="16" fill="#e8f0ff" opacity="0.85"/>`;
  for (let k = 0; k < 24; k++) { const y = ((rnd(k) * 1400 + a * (30 + k)) % 1400) + 140, x = 560 + (y - 140) * 0.2 * (rnd(k + 2) - 0.2) + 30; o += `<circle cx="${x}" cy="${y}" r="${1.2 + rnd(k) * 2}" fill="#dfe8ff" opacity="0.5"/>`; }
  o += `<g transform="translate(${540 + hv.x} ${1520 + hv.y}) scale(0.62) translate(-540 -1386)">${SS.drawSeated({ breath: BR(a), lid: 1, chains: 1 })}</g>`;
  o += `<rect x="-500" y="1530" width="${W + 1000}" height="600" fill="#0b0b12"/>`;
  return `<g transform="translate(540 1100) scale(${sc}) translate(-540 -1100)">${o}</g>`;
}
function shotF3(t, T0) { // the grahas bow to a ten-headed shadow, Shani does not; a continuous whip pan into the cell
  const a = T0 + t, hv = hover(a);
  const whip = ease((a - 18.35) / 0.45);
  if (whip <= 0) return ravanRoom(a, t, hv);
  if (whip >= 1) return cellScene(a, hv);
  let o = `<g transform="translate(${-W * whip} 0)">${ravanRoom(a, t, hv)}</g><g transform="translate(${W * (1 - whip)} 0)">${cellScene(a, hv)}</g>`;
  const sw = Math.sin(Math.PI * whip);
  for (let k = 0; k < 46; k++) o += `<rect x="-200" y="${rnd(k) * H}" width="${W + 400}" height="${4 + rnd(k + 1) * 26}" fill="${k % 3 ? '#2a0608' : '#c8401a'}" opacity="${0.6 * sw}"/>`;
  const jf = Math.max(0, 1 - Math.abs(whip - 0.5) / 0.08);
  if (jf > 0) o += `<rect width="${W}" height="${H}" fill="#c8401a" opacity="${0.35 * jf}"/>`;
  return o;
}

// ---------- F4 HANUMAN: the wall breaks, the chain snaps, Shani's gratitude ----------
function shotF4(t, T0) {
  const a = T0 + t, hv = hover(a);
  if (a < 22.7) { // cracks of orange light spread, the wall bursts, Hanuman ji stands in the breach
    const cr = ease((a - 21.2) / 0.6), burst = ease((a - 21.85) / 0.25), rev = ease((a - 21.95) / 0.7);
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#07070c"/>`;
    if (burst < 0.8) for (let r = 0; r < 14; r++) for (let k = 0; k < 6; k++) { const x = -200 + k * 260 + (r % 2) * 130, y = -100 + r * 150, d = Math.hypot(x + 125 - 540, y + 70 - 900), fly = burst * (1 + rnd(r + k));
      o += `<rect x="${x + (x + 125 - 540) * fly * 0.8}" y="${y + (y + 70 - 900) * fly * 0.8}" width="250" height="140" rx="10" fill="${mixHex('#12121c', '#1a1a26', rnd(r * 7 + k))}" stroke="#05050a" stroke-width="6" opacity="${1 - burst}"/>`; }
    for (let k = 0; k < 16; k++) { const ang = rnd(k) * Math.PI * 2, len = 700 * cr * (0.5 + rnd(k + 1)); let x = 540, y = 900, d = `M540 900`;
      for (let s2 = 1; s2 <= 5; s2++) { x = 540 + Math.cos(ang + (rnd(k * 5 + s2) - 0.5) * 0.5) * len * s2 / 5; y = 900 + Math.sin(ang + (rnd(k * 5 + s2) - 0.5) * 0.5) * len * s2 / 5; d += ` L${x} ${y}`; }
      if (burst < 0.8) o += `<path d="${d}" fill="none" stroke="#ffb347" stroke-width="${6 - 3 * cr}" opacity="${(0.9 * (1 - burst)).toFixed(3)}"/>`; }
    if (burst > 0) {
      o += `<circle cx="540" cy="900" r="${300 + 900 * burst}" fill="#ffb347" opacity="${(0.75 * burst).toFixed(3)}"/><circle cx="540" cy="820" r="${200 + 420 * burst}" fill="#ffe9b0" opacity="${(0.7 * burst).toFixed(3)}"/>`;
      if (burst > 0.5) o += `<g transform="translate(${540 + hv.x * 0.6} ${1880 + hv.y * 0.6}) scale(${lerp(0.7, 0.74, rev)}) translate(-540 -1745)">${HM.draw({ breath: BR(a), look: 0 })}</g>`; // (resvg aborts on a near-zero-opacity group with the outline filter)
      for (let k = 0; k < 40; k++) { const ang = rnd(k) * Math.PI * 2, r = 200 + 900 * burst * (0.4 + rnd(k + 2)), cx = 540 + Math.cos(ang) * r, cy = 900 + Math.sin(ang) * r, w2 = 5 + rnd(k) * 13, h2 = 4 + rnd(k + 1) * 9, th = (k * 37 + a * 200) * Math.PI / 180; // flying stone chips as plain polygons
      if (cx < -100 || cx > W + 100 || cy < -100 || cy > H + 100) continue; // resvg aborts on some shapes far outside the canvas
      const pts = [[-w2, -h2], [w2, -h2], [w2, h2], [-w2, h2]].map(([x, y]) => `${(cx + x * Math.cos(th) - y * Math.sin(th)).toFixed(1)},${(cy + x * Math.sin(th) + y * Math.cos(th)).toFixed(1)}`).join(' ');
      o += `<polygon points="${pts}" fill="#1a1a26" opacity="${(1 - rev * 0.6).toFixed(3)}"/>`; }
    }
    const push = ease(t / 1.5), dive = ease((a - 22.5) / 0.21) ** 2; // accelerate toward his gada hand before the cut
    const dip = clamp((a - 22.62) / 0.08);
    return '<g>' + `<g transform="translate(700 1100) scale(${(1 + 0.05 * push) * (1 + 0.5 * dive)}) translate(-700 -1100)">${o}</g></g>` + (dip > 0 ? `<rect width="${W}" height="${H}" fill="#000" opacity="${(0.85 * dip).toFixed(3)}"/>` : ''); // dip to dark before the cut (an overlay: resvg aborts on group opacity over huge content)
  }
  if (a < 23.6) { // insert: Hanuman ji's fist closes on the chain and snaps it
    const close = ease((a - 22.7) / 0.35), snap = ease((a - 23.22) / 0.3), sp = Math.max(0, 1 - Math.abs(a - 23.22) / 0.1);
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#120a08"/><circle cx="540" cy="960" r="700" fill="#ff9a3a" opacity="0.25"/>`;
    for (let i = -6; i <= 6; i++) { if (i === 0) continue; const side = i < 0 ? -1 : 1, off = snap * side * (120 + Math.abs(i) * 30), drop = snap * snap * 260 * (0.6 + rnd(i + 9));
      const x = 540 + i * 118 + off, y = 960 + drop + i * 4, rot = (i % 2 ? 90 : 0) + snap * side * 40;
      o += `<ellipse cx="${x}" cy="${y}" rx="62" ry="34" transform="rotate(${rot} ${x} ${y})" fill="none" stroke="#5a6070" stroke-width="22"/><ellipse cx="${x}" cy="${y}" rx="62" ry="34" transform="rotate(${rot} ${x} ${y})" fill="none" stroke="#0b0b10" stroke-width="4"/>`; }
    { // both fists on the chain; on the snap they pull apart, each holding its broken end
      const pull = snap < 0.5 ? 0 : ease((snap - 0.5) / 0.5);
      for (const [hx0, rot, sd] of [[400, 8, -1], [680, -8, 1]]) {
        const hx = hx0 + sd * 270 * pull, hy = 960 + 50 * pull;
        const fa = `<path d="M${hx - 74} 2000 C${hx - 96} 1600 ${hx - 84} 1300 ${hx - 56} 1100 Q${hx} 1050 ${hx + 58} 1100 C${hx + 90} 1300 ${hx + 104} 1600 ${hx + 80} 2000Z" fill="${HM.C.skin}" stroke="#1a1008" stroke-width="7"/>` +
          `<path d="M${hx + 22} 1990 C${hx + 60} 1600 ${hx + 66} 1300 ${hx + 44} 1112 Q${hx + 56} 1120 ${hx + 62} 1130 C${hx + 88} 1320 ${hx + 96} 1600 ${hx + 74} 1990Z" fill="${HM.C.skinSh}"/>` +
          `<path d="M${hx - 50} 1400 C${hx - 30} 1300 ${hx - 20} 1220 ${hx - 26} 1150" fill="none" stroke="#5a1a08" stroke-width="4"/>`;
        if (pull > 0) { const ex = hx + sd * 60; o += `<ellipse cx="${ex}" cy="${hy}" rx="56" ry="30" transform="rotate(${sd * 25} ${ex} ${hy})" fill="none" stroke="#5a6070" stroke-width="20"/><path d="M${ex + sd * 46} ${hy - 20} l${sd * 26} -14" stroke="#5a6070" stroke-width="18"/>`; }
        o += fa + `<g transform="translate(${hx} ${hy}) scale(2.0) rotate(${lerp(rot - 10, rot, close) + sd * 22 * pull}) translate(${-hx} ${-hy})">${HM.grip([hx, hy], -Math.PI / 2)}</g>`;
      }
    }
    if (sp > 0) { o += `<rect x="-200" y="-200" width="${W + 400}" height="${H + 400}" fill="#ffd27a" opacity="${0.45 * sp}"/>`; for (let k = 0; k < 30; k++) { const ang = rnd(k) * Math.PI * 2, r = 60 + 500 * (1 - sp); o += `<path d="M${540 + Math.cos(ang) * r} ${960 + Math.sin(ang) * r} l${Math.cos(ang) * 40} ${Math.sin(ang) * 40}" stroke="#fff1c4" stroke-width="5"/>`; } }
    return `<g transform="translate(${hv.x * 2} ${hv.y * 2})">${o}</g>`;
  }
  // two-shot: Hanuman ji in the breach light, Shani opens his eyes and folds his hands; a soft glow passes to Hanuman ji
  const c = a - 23.6, open = ease((a - 23.9) / 0.6), fold = ease((a - 24.5) / 1.1), gl = ease((a - 26.4) / 1.0), push = ease(c / 4.4);
  let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#0a0810"/>`;
  o += `<circle cx="300" cy="900" r="${760}" fill="#ff9a3a" opacity="0.28"/><circle cx="300" cy="900" r="420" fill="#ffd27a" opacity="0.25"/>`;
  for (let k = 0; k < 22; k++) { const x = 60 + rnd(k) * 540, y = ((rnd(k + 3) * 1600 - c * 40) % 1600 + 1600) % 1600 + 100; o += `<circle cx="${x}" cy="${y}" r="${1.5 + rnd(k) * 2.5}" fill="#ffd27a" opacity="0.5"/>`; }
  o += `<rect x="-500" y="1600" width="${W + 1000}" height="600" fill="#0d0b14"/>`;
  o += `<g transform="translate(${310 + hv.x * 0.9} ${1700 + hv.y * 0.9}) scale(0.62) translate(-540 -1745)">${HM.draw({ breath: BR(a + 1.3), look: 14, headRot: 4 })}</g>`;
  o += `<g transform="translate(${770 + hv.x} ${1640 + hv.y}) scale(0.6) translate(-540 -1386)">${SS.drawSeated({ breath: BR(a), lid: lerp(1, 0.32, open), k: fold, headRot: -4 * open })}</g>`;
  if (gl > 0) { // a stream of blue-gold light from Shani's folded hands to Hanuman ji's heart
    const P0 = [770, 1300], P1 = [560, 820], P2 = [330, 1020];
    const B = q => [(1 - q) ** 2 * P0[0] + 2 * (1 - q) * q * P1[0] + q * q * P2[0], (1 - q) ** 2 * P0[1] + 2 * (1 - q) * q * P1[1] + q * q * P2[1]];
    for (let k = 0; k < 60; k++) { const q = k / 59; if (q > gl) break; const [x, y] = B(q), fl = 0.6 + 0.4 * Math.sin(a * 12 - k * 0.6);
      o += `<circle cx="${x}" cy="${y}" r="${14 * fl}" fill="${k % 2 ? '#9fc4ff' : '#ffd27a'}" opacity="${0.85 * fl}"/><circle cx="${x}" cy="${y}" r="${30 * fl}" fill="#ffe9b0" opacity="${0.18 * fl}"/>`; }
    if (gl > 0.95) o += `<circle cx="330" cy="1020" r="${60 + 30 * Math.sin(a * 6)}" fill="#ffe9b0" opacity="0.45"/>`; }
  return `<g transform="translate(540 1400) scale(${1 + 0.06 * push}) translate(-540 -1400)">${o}</g>`;
}

const SHOTS = [[0, 6.5, shotF1], [6.5, 13.6, (t) => shotF2(t, 6.5)], [13.6, 21.2, (t) => shotF3(t, 13.6)], [21.2, 28.0, (t) => shotF4(t, 21.2)]];
const DUR = +(process.env.DUR || 28.0);
function svg(t) {
  const sh = SHOTS.find(([a, b]) => t >= a && t < b) || SHOTS[SHOTS.length - 1];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${DEFS}${HM.DEFS}${SS.DEFS}</defs><rect width="${W}" height="${H}" fill="#000"/>${sh[2](t - sh[0])}${t >= 6.5 ? `<rect width="${W}" height="${H}" fill="url(#vig)"/>` : ''}</svg>`;
}
module.exports = { DUR, svg, planet };
