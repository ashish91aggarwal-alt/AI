const INK = '#150c10';
const lerp = (a, b, t) => a + (b - a) * t;
const f1 = v => v.toFixed(1);
let uid = 0, SEED = 11;
const rnd = () => (SEED = (SEED * 16807) % 2147483647) / 2147483647;
// ---------- curves ----------
function catmull(pts, n = 14) {
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
}
function profile(ws, t) { const k = ws.length - 1, s = Math.min(k - 1e-9, t * k), i = Math.floor(s); return lerp(ws[i], ws[i + 1], s - i); }
// variable-width ribbon along a spline; widths = profile from start to end
function ribbon(pts, ws, caps = true) {
  const c = catmull(pts), n = c.length - 1, L = [], R = [];
  for (let i = 0; i <= n; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(n, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    const w = Math.max(0.3, profile(ws, i / n) / 2);
    L.push([c[i][0] - dy * w, c[i][1] + dx * w]); R.push([c[i][0] + dy * w, c[i][1] - dx * w]);
  }
  const f = p => `${f1(p[0])},${f1(p[1])}`;
  const w0 = Math.max(0.3, ws[0] / 2), w1 = Math.max(0.3, ws[ws.length - 1] / 2);
  return `M${f(L[0])}` + L.slice(1).map(p => `L${f(p)}`).join('') + (caps ? `A${f1(w1)},${f1(w1)} 0 0 0 ${f(R[n])}` : `L${f(R[n])}`) +
    R.slice(0, n).reverse().map(p => `L${f(p)}`).join('') + (caps ? `A${f1(w0)},${f1(w0)} 0 0 0 ${f(L[0])}` : '') + 'Z';
}
// hand-inked tapered stroke
function ink(pts, w = 4, col = INK, op = 1) { return `<path d="${ribbon(pts, [w * 0.15, w, w, w * 0.15])}" fill="${col}" opacity="${op}"/>`; }
function celMulti(parts, base, shade, k, ky) {
  const id = 'c' + (uid++);
  const all = parts.map(d => `<path d="${d}"/>`).join('');
  return `<clipPath id="${id}">${all}</clipPath><g clip-path="url(#${id})">` +
    `<g fill="${shade}">${all}</g><rect width="1080" height="1920" fill="url(#hatch)"/>` +
    `<g fill="${base}" transform="translate(${-k},${-ky})" filter="url(#soft15)">${all}</g></g>`;
}
function cel(d, base, shade, k, ky, hatch = true) {
  const id = 'c' + (uid++);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${shade}"/>${hatch ? `<path d="${d}" fill="url(#hatch)"/>` : ''}<path d="${d}" fill="${base}" transform="translate(${-k},${-ky})"/></g>`;
}


// transform every "x,y" pair of an absolute path (M/L/C/Q/Z only)
function T(cx, cy, ang = 0, sx = 1, sy = 1) {
  const c = Math.cos(ang * Math.PI / 180), s = Math.sin(ang * Math.PI / 180);
  const pt = (x, y) => { x *= sx; y *= sy; return [cx + x * c - y * s, cy + x * s + y * c]; };
  pt.path = d => d.replace(/(-?\d*\.?\d+),(-?\d*\.?\d+)/g, (_, a, b) => { const q = pt(+a, +b); return `${f1(q[0])},${f1(q[1])}`; });
  return pt;
}
module.exports = { INK, lerp, f1, catmull, profile, ribbon, ink, celMulti, cel, T, rnd, setSeed: v => { SEED = v; }, uid: () => uid++ };
