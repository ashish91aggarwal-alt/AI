// King Janaka's court hall in Mithila, flat inked poster look with Mithila (Madhubani) folk-art borders.
// Layers (for 2.5D parallax): back (wall, door, throne), mid (mid pillars, floor, carpet), front (near pillars, toran), light.
const INK = '#150c10';
const f = v => (+v).toFixed(1);
const P = {
  wall: '#dca45c', wallSh: '#b97f3e', sand: '#d49a5e', sandSh: '#a9703c', floor: '#c98c55', floorLn: '#9c6435',
  red: '#b3261e', redSh: '#7e1a15', indigo: '#2b3570', yellow: '#f2b51f', green: '#3f7d3a', greenSh: '#2a5a2a', cream: '#f6ecd6',
  beam: '#6e3f22', beamSh: '#4a2714', door: '#ffe3a3', gold: '#f3c444', wood: '#7a4422', woodSh: '#552c14'
};
const st = (w = 4) => `stroke="${INK}" stroke-width="${w}" stroke-linejoin="round"`;
function cel(d, base, shade, k = 8, lw = 4) {
  const id = 'cc' + (cel.n = (cel.n || 0) + 1);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/><path d="${d}" fill="${base}" transform="translate(${-k},${-k * 0.6})"/></g><path d="${d}" fill="none" ${st(lw)}/>`;
}
const rect = (x, y, w, h) => `M${x},${y} L${x + w},${y} L${x + w},${y + h} L${x},${y + h} Z`;

// Mithila fish motif (pair symbol of marriage and luck), drawn as a leaf body with scales and a tail
function fish(x, y, s, dir, col) {
  const d = (dx, dy) => `${f(x + dx * s * dir)},${f(y + dy * s)}`;
  let o = `<path d="M${d(-30, 0)} C${d(-10, -16)} ${d(18, -14)} ${d(30, 0)} C${d(18, 14)} ${d(-10, 16)} ${d(-30, 0)} Z" fill="${col}" ${st(2.5)}/>`;
  o += `<path d="M${d(28, 0)} L${d(42, -10)} L${d(40, 0)} L${d(42, 10)} Z" fill="${col}" ${st(2.5)}/>`;
  o += `<circle cx="${f(x - 20 * s * dir)}" cy="${f(y - 2 * s)}" r="${f(3 * s)}" fill="${P.cream}" stroke="${INK}" stroke-width="1.5"/>`;
  for (let i = 0; i < 3; i++) o += `<path d="M${d(-8 + i * 10, -8)} Q${d(-3 + i * 10, 0)} ${d(-8 + i * 10, 8)}" fill="none" stroke="${INK}" stroke-width="1.6"/>`;
  return o;
}
function lotus(x, y, s) {
  let o = '';
  [[-1, P.red], [1, P.red], [0, '#e0584f']].forEach(([k, c]) => {
    o += `<path d="M${f(x)},${f(y + 10 * s)} C${f(x + k * 26 * s - 8 * s)},${f(y - 4 * s)} ${f(x + k * 20 * s)},${f(y - 22 * s)} ${f(x + k * 14 * s)},${f(y - 26 * s)} C${f(x + k * 6 * s)},${f(y - 18 * s)} ${f(x + k * 2 * s)},${f(y - 6 * s)} ${f(x)},${f(y + 10 * s)} Z" fill="${c}" ${st(2)}/>`;
  });
  return o;
}
// a horizontal Madhubani frieze band between y0 and y1
function frieze(x0, x1, y0, y1, seed = 0) {
  const h = y1 - y0, cy = (y0 + y1) / 2;
  let o = `<path d="${rect(x0, y0, x1 - x0, h)}" fill="${P.cream}" ${st(4)}/>`;
  o += `<path d="${rect(x0, y0, x1 - x0, 9)}" fill="${P.red}"/><path d="${rect(x0, y1 - 9, x1 - x0, 9)}" fill="${P.red}"/>`;
  // zigzag edges
  let z1 = `M${x0},${y0 + 9}`, z2 = `M${x0},${y1 - 9}`;
  for (let x = x0; x < x1; x += 18) { z1 += ` L${x + 9},${y0 + 18} L${x + 18},${y0 + 9}`; z2 += ` L${x + 9},${y1 - 18} L${x + 18},${y1 - 9}`; }
  o += `<path d="${z1}" fill="none" stroke="${P.indigo}" stroke-width="2.5"/><path d="${z2}" fill="none" stroke="${P.indigo}" stroke-width="2.5"/>`;
  const s = (h - 40) / 34;
  for (let x = x0 + 70, i = seed; x < x1 - 40; x += 150, i++) {
    if (i % 2) o += lotus(x, cy + 6 * s, s);
    else o += fish(x - 30, cy, s * 0.9, 1, P.yellow) + fish(x + 30, cy, s * 0.9, -1, P.indigo.replace('70', 'a0'));
  }
  return o + `<path d="${rect(x0, y0, x1 - x0, h)}" fill="none" ${st(4)}/>`;
}
function pillar(x, y0, y1, w, k = 1) {
  // carved sandstone pillar: base, square shaft with fluting, ring bands, pot capital, bracket
  let o = '';
  o += cel(rect(x - w * 0.75, y1 - 60 * k, w * 1.5, 60 * k), P.sand, P.sandSh, 7);
  o += cel(rect(x - w / 2, y0 + 80 * k, w, y1 - y0 - 140 * k), P.sand, P.sandSh, 10);
  // carved diamond medallions on the square shaft
  for (let t = 0.18; t < 0.95; t += 0.27) { const yy = y0 + 80 * k + (y1 - y0 - 140 * k) * t, r = w * 0.28; o += `<path d="M${f(x)},${f(yy - r)} L${f(x + r)},${f(yy)} L${f(x)},${f(yy + r)} L${f(x - r)},${f(yy)} Z" fill="${P.sandSh}" stroke="${INK}" stroke-width="${f(2 * k)}" opacity=".8"/>`; }
  [0.35, 0.62].forEach(t => { const yy = y0 + 80 * k + (y1 - y0 - 140 * k) * t; o += cel(rect(x - w * 0.6, yy, w * 1.2, 24 * k), P.red, P.redSh, 4, 3.5); o += `<path d="M${f(x - w * 0.6)},${f(yy + 12 * k)} L${f(x + w * 0.6)},${f(yy + 12 * k)}" stroke="${P.gold}" stroke-width="${f(3 * k)}"/>`; });
  // inverted lotus capital (petals) + bracket arms
  for (let i = -2; i <= 2; i++) o += `<path d="M${f(x + i * w * 0.24 - w * 0.13)},${f(y0 + 80 * k)} Q${f(x + i * w * 0.26)},${f(y0 + 112 * k)} ${f(x + i * w * 0.24 + w * 0.13)},${f(y0 + 80 * k)} Z" fill="${P.red}" stroke="${INK}" stroke-width="${f(2.4 * k)}"/>`;
  o += cel(`M${f(x - w * 0.55)},${f(y0 + 80 * k)} C${f(x - w * 0.9)},${f(y0 + 50 * k)} ${f(x - w * 0.7)},${f(y0 + 20 * k)} ${f(x - w * 0.4)},${f(y0 + 18 * k)} L${f(x + w * 0.4)},${f(y0 + 18 * k)} C${f(x + w * 0.7)},${f(y0 + 20 * k)} ${f(x + w * 0.9)},${f(y0 + 50 * k)} ${f(x + w * 0.55)},${f(y0 + 80 * k)} Z`, P.sand, P.sandSh, 6);
  o += cel(`M${f(x - w * 1.3)},${f(y0)} L${f(x + w * 1.3)},${f(y0)} L${f(x + w * 0.9)},${f(y0 + 20 * k)} L${f(x - w * 0.9)},${f(y0 + 20 * k)} Z`, P.wood, P.woodSh, 5);
  return o;
}
// hanging toran of mango leaves with jasmine strings, sagging between xa and xb at height y, swaying by phase
function toran(xa, xb, y, sag, t, n = 16) {
  let o = `<path d="M${xa},${y} Q${(xa + xb) / 2},${y + sag * 2} ${xb},${y}" fill="none" stroke="${INK}" stroke-width="4"/>`;
  for (let i = 1; i < n; i++) {
    const u = i / n, x = xa + (xb - xa) * u, yy = y + sag * 4 * u * (1 - u);
    const sw = Math.sin(t * 1.3 + i * 0.7) * 4;
    if (i % 3 === 0) { // jasmine strand
      o += `<path d="M${f(x)},${f(yy)} L${f(x + sw * 0.6)},${f(yy + 70)}" stroke="${P.cream}" stroke-width="3"/>`;
      for (let j = 1; j < 6; j++) o += `<circle cx="${f(x + sw * 0.6 * j / 5)}" cy="${f(yy + j * 13)}" r="5" fill="#fffaf0" stroke="${INK}" stroke-width="1.6"/>`;
    } else { // mango leaf
      const lx = x + sw, ly = yy + 64;
      o += `<path d="M${f(x)},${f(yy)} C${f(x - 15)},${f(yy + 22)} ${f(lx - 12)},${f(ly - 18)} ${f(lx)},${f(ly)} C${f(lx + 12)},${f(ly - 18)} ${f(x + 15)},${f(yy + 22)} ${f(x)},${f(yy)} Z" fill="${i % 2 ? P.green : '#4f9446'}" stroke="${INK}" stroke-width="2.6" stroke-linejoin="round"/>`;
      o += `<path d="M${f(x)},${f(yy + 4)} L${f(lx)},${f(ly - 6)}" stroke="${P.greenSh}" stroke-width="1.8"/>`;
    }
  }
  return o;
}
const VP = [540, 1000];
function back(t) {
  let o = '';
  // far wall
  o += cel(rect(-600, 200, 2280, 900), P.wall, P.wallSh, 0, 4);
  o += `<rect x="-600" y="200" width="2280" height="900" fill="url(#wallGrad)"/>`;
  o += frieze(-600, 1680, 400, 520, 0);
  o += frieze(-600, 1680, 960, 1000, 1);
  // cusped arched doorway behind the throne, bright with morning light
  const door = `M400,1000 L400,720 C400,640 450,600 470,592 C480,560 500,548 520,546 C530,520 550,520 560,546 C580,548 600,560 610,592 C630,600 680,640 680,720 L680,1000 Z`;
  o += `<path d="${door}" fill="url(#doorGrad)" ${st(5)}/>`;
  o += `<path d="M380,1000 L380,716 C380,628 438,584 462,574 C474,540 498,528 516,526 C528,500 552,500 564,526 C582,528 606,540 618,574 C642,584 700,628 700,716 L700,1000" fill="none" stroke="${P.red}" stroke-width="16"/>`;
  o += `<path d="M380,1000 L380,716 C380,628 438,584 462,574 C474,540 498,528 516,526 C528,500 552,500 564,526 C582,528 606,540 618,574 C642,584 700,628 700,716 L700,1000" fill="none" stroke="${INK}" stroke-width="4" transform="translate(0,0)"/>`;
  // throne platform and simple carved throne
  o += cel(`M340,1000 L740,1000 L770,1040 L310,1040 Z`, P.sand, P.sandSh, 6);
  o += cel(`M300,1040 L780,1040 L800,1072 L280,1072 Z`, P.sand, P.sandSh, 6);
  o += cel(`M478,1000 L478,880 C478,846 502,830 540,826 C578,830 602,846 602,880 L602,1000 Z`, P.wood, P.woodSh, 7);
  o += cel(`M466,960 L614,960 L620,1000 L460,1000 Z`, P.red, P.redSh, 5);
  o += `<circle cx="540" cy="864" r="14" fill="${P.gold}" stroke="${INK}" stroke-width="3"/>`;
  // high windows (jaali) on the back wall
  [[90, 560], [990, 560]].forEach(([x, y]) => {
    o += `<path d="${rect(x - 55, y, 110, 140)}" fill="#ffe8b0" ${st(5)}/>`;
    for (let i = 1; i < 5; i++) o += `<path d="M${x - 55 + i * 22},${y} L${x - 55 + i * 22},${y + 140}" stroke="${P.wood}" stroke-width="5"/>`;
    for (let i = 1; i < 6; i++) o += `<path d="M${x - 55},${y + i * 23} L${x + 55},${y + i * 23}" stroke="${P.wood}" stroke-width="5"/>`;
  });
  // ceiling beam and brackets
  o += cel(rect(-600, 120, 2280, 90), P.beam, P.beamSh, 6, 5);
  for (let x = -560; x < 1680; x += 120) o += `<path d="M${x},210 L${x + 30},210 L${x + 15},236 Z" fill="${P.beam}" ${st(3)}/>`;
  o += `<path d="${rect(-600, -400, 2280, 520)}" fill="${P.beamSh}"/>`;
  return o;
}
function mid(t) {
  let o = '';
  // floor in perspective: sandstone slabs, lines to the vanishing point
  o += `<path d="M-700,1072 L1780,1072 L1780,2700 L-700,2700 Z" fill="${P.floor}"/>`;
  for (let i = -14; i <= 14; i++) { const x = 540 + i * 160; o += `<path d="M${f(VP[0] + (x - VP[0]) * 0.07)},1072 L${f(VP[0] + (x - VP[0]) * 1.9)},2700" stroke="${P.floorLn}" stroke-width="3" opacity=".7"/>`; }
  let yy = 1072, g = 14; while (yy < 2700) { o += `<path d="M-700,${f(yy)} L1780,${f(yy)}" stroke="${P.floorLn}" stroke-width="3" opacity=".7"/>`; yy += g; g *= 1.32; }
  // red carpet runner to the throne with a gold border
  o += `<path d="M500,1072 L580,1072 L760,2700 L320,2700 Z" fill="${P.red}" ${st(4)}/>`;
  o += `<path d="M512,1072 L568,1072 L716,2700 L364,2700 Z" fill="none" stroke="${P.gold}" stroke-width="6"/>`;
  // courtiers seated along the sides, soft and dark so they never compete with the hero
  const sitter = (x, y, s2, c) => `<path d="M${f(x - 30 * s2)},${f(y)} C${f(x - 32 * s2)},${f(y - 50 * s2)} ${f(x - 20 * s2)},${f(y - 70 * s2)} ${f(x)},${f(y - 72 * s2)} C${f(x + 20 * s2)},${f(y - 70 * s2)} ${f(x + 32 * s2)},${f(y - 50 * s2)} ${f(x + 30 * s2)},${f(y)} Z" fill="${c}"/><circle cx="${f(x)}" cy="${f(y - 88 * s2)}" r="${f(17 * s2)}" fill="${c}"/><path d="M${f(x - 18 * s2)},${f(y - 98 * s2)} Q${f(x)},${f(y - 118 * s2)} ${f(x + 18 * s2)},${f(y - 98 * s2)} Z" fill="${c}"/>`;
  [[110, 1150, 1.0], [180, 1110, 0.85], [40, 1200, 1.15], [970, 1150, 1.0], [900, 1110, 0.85], [1040, 1200, 1.15], [300, 1086, 0.6], [780, 1086, 0.6]].forEach(([x, y, s2], i) => o += sitter(x, y, s2, ['#7a3b2a', '#8a6a3a', '#5e4a6a', '#7d5230'][i % 4]));
  // mid pillars
  o += pillar(230, 230, 1080, 64, 0.9) + pillar(850, 230, 1080, 64, 0.9);
  return o;
}
function front(t) {
  let o = '';
  o += pillar(-40, 0, 2050, 150, 1.6) + pillar(1120, 0, 2050, 150, 1.6);
  o += toran(-200, 1280, 262, 60, t, 30);
  return o;
}
// slanted morning light from the upper-left window, with drifting dust in the shafts
function light(t) {
  let o = '';
  const shaft = (x0, w, a) => `<path d="M${x0},440 L${x0 + w},430 L${x0 + w + 1200},2200 L${x0 + 1200 - w * 0.2},2230 Z" fill="url(#shaft)" opacity="${a}"/>`;
  o += `<g style="mix-blend-mode:screen" filter="url(#soft)">` + shaft(-80, 150, 0.55 + 0.05 * Math.sin(t * 0.9)) + shaft(140, 70, 0.35 + 0.05 * Math.sin(t * 1.3 + 1)) + `</g>`;
  // dust motes: deterministic drift along the shaft
  for (let i = 0; i < 44; i++) {
    const h = Math.sin(i * 127.1) * 43758.5453, r = h - Math.floor(h);
    const h2 = Math.sin(i * 311.7) * 23421.631, r2 = h2 - Math.floor(h2);
    const u = (r + t * 0.025 * (0.5 + r2)) % 1;
    const x = -40 + u * 1000 + r2 * 160 + Math.sin(t * 0.7 + i) * 8, y = 450 + u * 1450 + Math.cos(t * 0.5 + i * 2) * 10;
    o += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(1.6 + r2 * 2.6)}" fill="#fff6d8" opacity="${f(0.35 + 0.4 * r)}"/>`;
  }
  return o;
}
const defs = `<defs>
<linearGradient id="wallGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a2a10" stop-opacity=".35"/><stop offset=".5" stop-color="#5a2a10" stop-opacity="0"/><stop offset="1" stop-color="#5a2a10" stop-opacity=".15"/></linearGradient>
<radialGradient id="doorGrad" cx=".5" cy=".7" r=".7"><stop offset="0" stop-color="#fff6d6"/><stop offset=".6" stop-color="#ffdf96"/><stop offset="1" stop-color="#f4b862"/></radialGradient>
<linearGradient id="shaft" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff1c4" stop-opacity=".9"/><stop offset=".55" stop-color="#ffd98a" stop-opacity=".35"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></linearGradient>
<radialGradient id="vig" cx=".5" cy=".48" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1a0a04" stop-opacity=".55"/></radialGradient>
<radialGradient id="shadow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3a1a08" stop-opacity=".55"/><stop offset="1" stop-color="#3a1a08" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="dof" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="dofF" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .4  0 0 0 0 .3  0 0 0 .07 0"/></filter>
</defs>`;
module.exports = { back, mid, front, light, defs, P };
