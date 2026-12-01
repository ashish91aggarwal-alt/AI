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
<radialGradient id="vig" cx="0.5" cy="0.45" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.62"/></radialGradient>
<radialGradient id="corona" cx="0.5" cy="0.5" r="0.5"><stop offset="0.62" stop-color="#fff6d8" stop-opacity="0"/><stop offset="0.7" stop-color="#fff6d8" stop-opacity="0.95"/><stop offset="0.78" stop-color="#ffcf7a" stop-opacity="0.45"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0"/></radialGradient>
<radialGradient id="sunG" cx="0.45" cy="0.42" r="0.6"><stop offset="0" stop-color="#fff3c2"/><stop offset="0.7" stop-color="#ffd36a"/><stop offset="1" stop-color="#f6a63a"/></radialGradient>`;

// ---------- F1 HOOK: Suryalok sky, the eclipse closes over the sun ----------
function shotF1(t) {
  const D = 6.5, u = t / D;
  const ecl = ease((t - 3.6) / 2.0);          // moon slides in from off-frame, fully closed at 5.6 s (on "nahi")
  const cold = ease((t - 5.5) / 0.7);          // grade turns cold steel after the closing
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
  const shani = `<g filter="url(#sil)" transform="translate(${540 + hv.x * 1.2} ${1935 + hv.y * 1.2}) scale(0.7) translate(-540 -1745)">${HR.shani({ breath: br, headRot: -1.5 * ease((t - 1) / 3) })}</g>`;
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

const SHOTS = [[0, 6.5, shotF1]];
const DUR = +(process.env.DUR || 6.5);
function svg(t) {
  const sh = SHOTS.find(([a, b]) => t >= a && t < b) || SHOTS[SHOTS.length - 1];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${DEFS}</defs><rect width="${W}" height="${H}" fill="#000"/>${sh[2](t - sh[0])}</svg>`;
}
module.exports = { DUR, svg };
