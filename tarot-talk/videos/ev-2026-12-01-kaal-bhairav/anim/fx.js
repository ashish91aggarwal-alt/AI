// Cinematic effects for the code-drawn reel: depth of field, camera with parallax/roll/shake, particles, flares,
// shockwaves, heat haze, bloom, impact frames, grading. Everything is deterministic in time t, so any frame can be
// rendered on its own.
const { ribbon } = require('../helpers');
const f = v => (+v).toFixed(2);
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const seg = (t, a, b) => ease((t - a) / (b - a));
const lerp = (a, b, u) => a + (b - a) * u;
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// smooth value noise for camera shake / flicker
const noise = (x, s = 0) => { const i = Math.floor(x), u = x - i, a = hash(i + s * 57), b = hash(i + 1 + s * 57); return lerp(a, b, u * u * (3 - 2 * u)) * 2 - 1; };

// ---------- defs used by all shots (blur steps for depth of field, motion blur, heat haze, bloom, grades) ----------
function fxDefs(t) {
  HOVER_T = t;
  let d = '<defs>';
  [1, 2, 3, 4, 6, 8, 12, 16, 24].forEach(s => d += `<filter id="dof${s}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${s}"/></filter>`);
  [8, 16, 30, 50].forEach(s => d += `<filter id="mbv${s}" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="0 ${s}"/></filter><filter id="mbh${s}" x="-30%" y="-5%" width="160%" height="110%"><feGaussianBlur stdDeviation="${s} 0"/></filter>`);
  // heat haze: animated turbulence displacing whatever is inside
  d += `<filter id="heat" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.04" numOctaves="2" seed="${Math.floor(t * 24) % 97}" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="18" xChannelSelector="R" yChannelSelector="G"/></filter>`;
  d += `<filter id="bloom" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>`;
  d += `<filter id="invert"><feColorMatrix values="-1 0 0 0 1  0 -1 0 0 1  0 0 -1 0 1  0 0 0 1 0"/></filter>`;
  d += `<filter id="gradeGold"><feColorMatrix values="1.08 .04 0 0 .02  .02 1.0 0 0 .01  0 0 .86 0 0  0 0 0 1 0"/></filter>`;
  d += `<filter id="gradeRed"><feColorMatrix values="1.2 .1 0 0 .04  0 .82 0 0 0  0 0 .72 0 0  0 0 0 1 0"/></filter>`;
  d += `<filter id="gradeCold"><feColorMatrix values=".8 .05 .05 0 0  .05 .9 .1 0 0  .1 .1 1.15 0 .02  0 0 0 1 0"/></filter>`;
  d += `<filter id="gradeAmber"><feColorMatrix values="1.1 .05 0 0 .02  .03 .98 0 0 .01  0 0 .88 0 0  0 0 0 1 0"/></filter>`;
  d += `<radialGradient id="flareG"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#ffe6a8" stop-opacity=".7"/><stop offset="1" stop-color="#ff9a4a" stop-opacity="0"/></radialGradient>`;
  d += `<linearGradient id="streakG" x1="0" x2="1"><stop offset="0" stop-color="#9fd4ff" stop-opacity="0"/><stop offset=".5" stop-color="#e8f4ff"/><stop offset="1" stop-color="#9fd4ff" stop-opacity="0"/></linearGradient>`;
  d += `<radialGradient id="emberG"><stop offset="0" stop-color="#fff3b0"/><stop offset=".4" stop-color="#ff9a2a" stop-opacity=".9"/><stop offset="1" stop-color="#ff4a1a" stop-opacity="0"/></radialGradient>`;
  d += `<radialGradient id="vgx" cx="50%" cy="48%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".72"/></radialGradient>`;
  d += `<filter id="grainx"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="${Math.floor(t * 24) % 50}"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .09 0"/></filter>`;
  return d + '</defs>';
}
const dofId = s => { const steps = [0, 1, 2, 3, 4, 6, 8, 12, 16, 24]; let best = 0; steps.forEach(v => { if (Math.abs(v - s) < Math.abs(best - s)) best = v; }); return best ? `url(#dof${best})` : null; };
const blurWrap = (svg, s) => { const id = dofId(s); return id ? `<g filter="${id}">${svg}</g>` : svg; };

// ---------- camera: each layer has a depth factor k (0 = infinitely far, 1 = the focal plane, >1 = in front) ----------
// cam = { x, y, zoom, roll, focus (depth in focus), aperture (blur per unit depth), shake }
let HOVER_T = 0;
function shoot(layers, cam) {
  let { x = 540, y = 960, zoom = 1, roll = 0, focus = 1, aperture = 0, sx = 0, sy = 0, hover = 1 } = cam;
  // a floating crane/steadicam: slow multi-octave drift on position, roll and zoom breath, so no shot is ever locked off
  const h = hover, T = HOVER_T;
  x += h * 16 * Math.sin(T * .55 + 1) * Math.cos(T * .23); y += h * 12 * Math.sin(T * .47 + 2);
  roll += h * .6 * Math.sin(T * .31); zoom *= 1 + h * .01 * Math.sin(T * .27);
  let out = '';
  layers.forEach(L => {
    // the camera looks at world point (x, y); a layer at depth k is seen with parallax: its look-point moves k times as far
    const k = L.k ?? 1, z = 1 + (zoom - 1) * k, px = 540 + (x - 540) * k, py = 960 + (y - 960) * k;
    const blur = Math.abs(k - focus) * aperture + (L.blur || 0);
    out += `<g transform="translate(${f(540 + sx * k)},${f(960 + sy * k)}) rotate(${f(roll * Math.min(1, k))}) scale(${f(z)}) translate(${f(-px)},${f(-py)})">${blurWrap(L.svg, blur)}</g>`;
  });
  return out;
}
function shake(t, t0, amp, dur = 0.6, freq = 28) { const u = (t - t0) / dur; if (u < 0 || u > 1) return [0, 0]; const a = amp * Math.pow(1 - u, 2); return [noise(t * freq, 1) * a, noise(t * freq, 2) * a]; }

// ---------- particles ----------
function embers(t, o = {}) {
  const { n = 60, x0 = 0, x1 = 1080, y0 = 1920, rise = 220, spread = 40, seed = 1, size = 1, outward = 0, cx = 540, cy = 960, t0 = 0, op = 1 } = o;
  let s = '';
  for (let i = 0; i < n; i++) {
    const h = hash(i + seed * 100), life = 2.5 + hash(i * 3 + seed) * 3, age = ((t - t0) + h * life) % life;
    if (t < t0) continue;
    let x = lerp(x0, x1, hash(i * 7 + seed)), y = y0 - age * rise * (0.6 + hash(i * 11 + seed) * .8);
    x += Math.sin(age * 2 + i) * spread;
    if (outward) { const a = hash(i * 13 + seed) * 6.283, r = age * outward * (0.5 + hash(i * 17 + seed)); x = cx + Math.cos(a) * r; y = cy + Math.sin(a) * r - age * 40; }
    const r = (2 + hash(i * 5 + seed) * 4) * size * (1 + (outward ? age * .6 : 0)), fl = 0.5 + 0.5 * Math.sin(t * 15 + i * 3), a = (1 - age / life) * op * (0.6 + 0.4 * fl);
    s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r * 3)}" fill="url(#emberG)" opacity="${f(a)}"/><circle cx="${f(x)}" cy="${f(y)}" r="${f(r * .6)}" fill="#fff3c0" opacity="${f(a)}"/>`;
  }
  return s;
}
function dust(t, o = {}) {
  const { n = 50, seed = 4, col = '#fff6d0', op = .5, box = [0, 0, 1080, 1920], drift = 12 } = o; let s = '';
  for (let i = 0; i < n; i++) { const x = box[0] + hash(i + seed) * box[2] + Math.sin(t * .4 + i) * drift, y = box[1] + ((hash(i * 3 + seed) * box[3] - t * (8 + hash(i) * 14)) % box[3] + box[3]) % box[3], r = .8 + hash(i * 7) * 2.2; s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="${col}" opacity="${f(op * (0.4 + 0.6 * Math.abs(Math.sin(t * 1.3 + i))))}"/>`; }
  return s;
}
// expanding ring of light on a plane (rx >> ry for a ground plane)
function shockwave(t, t0, cx, cy, maxR, flat = .22, col = '#ffe6a8', dur = 0.9) {
  const u = (t - t0) / dur; if (u < 0 || u > 1) return '';
  const r = maxR * ease(u), a = (1 - u);
  return `<ellipse cx="${cx}" cy="${cy}" rx="${f(r)}" ry="${f(r * flat)}" fill="none" stroke="${col}" stroke-width="${f(30 * a + 4)}" opacity="${f(a)}" filter="url(#dof8)"/><ellipse cx="${cx}" cy="${cy}" rx="${f(r * .96)}" ry="${f(r * flat * .96)}" fill="none" stroke="#fff" stroke-width="${f(6 * a + 1)}" opacity="${f(a)}"/>`;
}
function flare(x, y, k, ang = 0) {
  if (k <= 0) return '';
  let s = `<circle cx="${f(x)}" cy="${f(y)}" r="${f(160 * k)}" fill="url(#flareG)" opacity="${f(Math.min(1, k))}"/>`;
  s += `<rect x="${f(x - 700 * k)}" y="${f(y - 5 * k)}" width="${f(1400 * k)}" height="${f(10 * k)}" fill="url(#streakG)" opacity="${f(.85 * Math.min(1, k))}" transform="rotate(${ang} ${f(x)} ${f(y)})"/>`;
  // ghosts along the line through the frame centre
  [[-.4, 40, '#7fd0ff'], [-.8, 22, '#ffb36a'], [.5, 30, '#c9a0ff']].forEach(([u, r, c]) => { const gx = 540 + (x - 540) * u, gy = 960 + (y - 960) * u; s += `<circle cx="${f(gx)}" cy="${f(gy)}" r="${f(r * k)}" fill="${c}" opacity="${f(.25 * Math.min(1, k))}"/>`; });
  return s;
}
function godRays(t, x, y, n = 14, len = 2200, op = .25, spin = .02) {
  let s = ''; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI + Math.PI * .02 + Math.sin(t * spin * 6 + i) * .03 + Math.PI * 0; const w = .018 + hash(i) * .03; const a0 = a - w, a1 = a + w; s += `<path d="M${x},${y} L${f(x + Math.cos(a0) * len)},${f(y + Math.sin(a0) * len)} L${f(x + Math.cos(a1) * len)},${f(y + Math.sin(a1) * len)} Z" fill="#ffe6a8" opacity="${f(op * (0.5 + 0.5 * Math.sin(t * .7 + i * 1.7)))}"/>`; }
  return `<g filter="url(#dof12)" style="mix-blend-mode:screen">${s}</g>`;
}
// screen-blended blurred copy: cheap bloom for bright layers
const bloom = (svg, op = .6) => `<g filter="url(#bloom)" opacity="${op}" style="mix-blend-mode:screen">${svg}</g>`;
const post = (t, grade) => `<rect width="1080" height="1920" fill="url(#vgx)"/><rect width="1080" height="1920" filter="url(#grainx)"/>`;
// cinematic title: gold letters with glow, letter-spaced, burning in
function title(text, t, t0, t1, y = 1500, size = 96) {
  const a = seg(t, t0, t0 + .4) * (1 - seg(t, t1 - .4, t1)); if (a <= 0) return '';
  let sp = 6 + 6 * (1 - seg(t, t0, t1));
  // auto-fit: keep the whole word inside a 900 px safe width (Georgia bold caps ~0.74 em)
  const n = text.length, est = n * size * .74 + (n - 1) * sp; if (est > 780) { const k = 780 / est; size *= k; sp *= k; }
  return `<g opacity="${f(a)}"><text x="540" y="${y}" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-weight="700" font-size="${size}" letter-spacing="${f(sp)}" fill="#ffcf6a" filter="url(#bloom)" opacity=".8">${text}</text><text x="540" y="${y}" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-weight="700" font-size="${size}" letter-spacing="${f(sp)}" fill="#fff4d6" stroke="#5a2a08" stroke-width="${f(Math.min(2, size * .018))}">${text}</text></g>`;
}
module.exports = { setT: t => { HOVER_T = t; }, f, ease, seg, lerp, hash, noise, fxDefs, blurWrap, shoot, shake, embers, dust, shockwave, flare, godRays, bloom, post, title };
