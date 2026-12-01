// Bhairav's vahana: an Indian pariah (desi) dog, black coat, seated and alert, facing screen-right.
// Pure code. Built on a seated-dog skeleton: steep back from the rump on the ground to the withers, deep keel
// down to the elbow, tuck-up behind the ribs, lean thigh with the hock on the ground, long thin forelegs with a
// pastern bend and knuckled toes, an arched neck, a wedge head with a clear stop, erect ears, and the sickle
// tail rising from the croup and curling over the back.
// Local frame: ground y = 0, the dog is about 440 units tall; place with dog(x, y, scale).
const { INK, ribbon, ink, cel, T, f1 } = require('./helpers');

const D = { coat: '#2b2632', shade: '#141118', fur: '#3d3646', rim: '#9a8fc0', warm: '#d39a5a', eye: '#e3a23a', tan: '#7a5236', nose: '#0b090c', tongue: '#c4505e', cord: '#b0202d', gold: '#f0bd4c' };

function parts(o = {}) {
  const P = {};
  // body: rump on the ground, steep back to the withers, deep keel to the elbow, tuck-up, lean thigh in front of the rump
  P.body = 'M-118,0 C-150,0 -168,-20 -170,-50 C-174,-90 -150,-160 -100,-200 C-62,-232 -16,-252 22,-256 C54,-258 78,-240 86,-212 C92,-186 86,-158 70,-138 C58,-124 44,-118 30,-118 C12,-118 -6,-128 -22,-140 C-36,-148 -50,-150 -60,-140 C-64,-110 -60,-60 -52,-30 C-46,-14 -40,-6 -36,-4 Z';
  // arched neck from the withers and the chest up to the back of the skull and the throat
  P.neck = 'M8,-248 C24,-290 46,-326 76,-352 L124,-306 C110,-282 96,-246 84,-206 C66,-226 38,-244 8,-248 Z';
  // head: occiput, crown, a clear stop at the forehead, long muzzle, nose, lower jaw, cheek to the throat
  P.head = 'M68,-344 C74,-366 96,-378 120,-376 C134,-375 144,-368 150,-358 C158,-352 170,-350 186,-346 L222,-336 C232,-333 234,-322 226,-318 C206,-310 180,-306 160,-306 C142,-304 128,-300 118,-298 C100,-300 82,-316 68,-344 Z';
  P.earFar = 'M90,-370 C86,-398 88,-424 94,-444 C106,-428 116,-404 118,-376 Z';
  P.earNear = 'M108,-372 C106,-404 112,-432 122,-450 C136,-430 144,-404 142,-374 Z';
  // forelegs: elbow -> forearm -> wrist -> pastern bend -> paw
  P.legFar = ribbon([[30, -132], [32, -70], [34, -26], [42, -8]], [30, 22, 17, 16], false);
  P.legNear = ribbon([[56, -136], [58, -72], [60, -26], [70, -8]], [34, 24, 18, 17], false);
  P.pawFar = 'M28,-14 C26,-4 34,2 54,2 C66,2 72,-4 68,-12 C62,-18 40,-20 28,-14 Z';
  P.pawNear = 'M54,-16 C52,-4 62,4 84,4 C98,4 104,-4 98,-14 C92,-20 68,-22 54,-16 Z';
  // hind foot: the hock lies along the ground, the paw points forward in front of the thigh
  P.hindFoot = 'M-58,-14 C-60,-4 -48,2 -24,2 C-10,2 -4,-6 -10,-14 C-18,-20 -46,-20 -58,-14 Z';
  // thigh: an oval over the belly line, stifle pointing forward toward the elbow, its base resting on the hock
  P.thigh = 'M-140,-30 C-156,-80 -136,-150 -86,-160 C-50,-166 -24,-136 -18,-104 C-14,-80 -22,-54 -36,-36 C-60,-14 -110,-8 -140,-30 Z';
  // sickle tail: from the croup, tapering, curling forward over the back
  // tail as a joint chain: each segment adds the wag angle about the previous joint (natural whip, not a rigid swing)
  { const base = [[-138, -146], [-176, -190], [-164, -242], [-122, -262], [-88, -250]], W = (o.wag || 0) * Math.PI / 180; const out = [base[0]]; let ang = 0;
    for (let i = 1; i < base.length; i++) { ang += W * (i === 1 ? 1 : 0.18); const dx = base[i][0] - base[i - 1][0], dy = base[i][1] - base[i - 1][1], prev = out[i - 1]; out.push([prev[0] + dx * Math.cos(ang) - dy * Math.sin(ang), prev[1] + dx * Math.sin(ang) + dy * Math.cos(ang)]); }
    P.tail = ribbon(out, [24, 22, 16, 10, 5]); }
  return P;
}

function rotLocal(d, ang, cx, cy) { const c = Math.cos(ang * Math.PI / 180), s2 = Math.sin(ang * Math.PI / 180); return d.replace(/(-?\d*\.?\d+),(-?\d*\.?\d+)/g, (_, a, b) => { const x = +a - cx, y = +b - cy; return `${(cx + x * c - y * s2).toFixed(1)},${(cy + x * s2 + y * c).toFixed(1)}`; }); }
function dog(x, y, s = 1, opts = {}) {
  const t0 = T(x, y, 0, s, s), HD = opts.headDown || 0, P = parts(opts), mood = opts.mood || 'alert';
  // eating: the neck bends at its base (shoulders) and the head follows, blended smoothly from the withers up so the line never kinks
  const PX = 70, PY = -200;
  const t = (a, b) => { if (!HD || b > PY + 40 || a < -10) return t0(a, b); const w = Math.min(1, (PY + 40 - b) / 120), A = HD * w * Math.PI / 180, c = Math.cos(A), s2 = Math.sin(A), X0 = a - PX, Y0 = b - PY; return t0(PX + X0 * c - Y0 * s2, PY + X0 * s2 + Y0 * c); };
  t.path = d => d.replace(/(-?\d*\.?\d+),(-?\d*\.?\d+)/g, (_, a, b) => { const q = t(+a, +b); return `${q[0].toFixed(1)},${q[1].toFixed(1)}`; });
  const Q = d => t.path(d);
  const near = [P.tail, P.body, P.neck, P.head, P.earNear, P.legNear, P.pawNear, P.hindFoot, P.thigh].map(Q), far = [P.earFar, P.legFar, P.pawFar].map(Q);
  let o = `<ellipse cx="${f1(x - 30 * s)}" cy="${f1(y + 4 * s)}" rx="${f1(170 * s)}" ry="${f1(14 * s)}" fill="#000" opacity=".55" filter="url(#b10)"/>`;
  o += `<g stroke="${INK}" stroke-width="${f1(9 * s)}" stroke-linejoin="round" fill="${INK}">${[...far, ...near].map(d => `<path d="${d}"/>`).join('')}</g>`;
  o += far.map(d => `<path d="${d}" fill="${D.shade}"/>`).join('');
  o += `<g fill="${D.coat}">${near.map(d => `<path d="${d}"/>`).join('')}</g>`;
  near.forEach(d => o += cel(d, D.coat, D.shade, 9 * s, 6 * s, false));
  const L = (pts, w, op = .9, col = INK) => o += ink(pts.map(p => t(p[0], p[1])), w * s, col, op);
  [[-120, -150, -100, -170], [-90, -190, -66, -206], [-50, -216, -24, -228], [-130, -90, -122, -112], [-110, -60, -104, -84], [10, -200, 30, -214], [40, -170, 60, -186], [-10, -170, 10, -180], [40, -280, 56, -300], [60, -300, 76, -318]].forEach(([a, b, c, d]) => L([[a, b], [c, d]], 2.4, .8, D.fur));
  L([[14, -236], [34, -196], [42, -150]], 2.6, .7);
  L([[22, -126], [36, -120]], 2.4, .7);
  [[62, -12], [74, -10], [86, -10], [36, -10], [48, -8]].forEach(([a, b]) => L([[a, b], [a + 2, b + 10]], 2, .8));
  [[-40, -10], [-28, -8]].forEach(([a, b]) => L([[a, b], [a + 2, b + 10]], 2, .8));
  o += `<path d="${Q('M116,-380 C116,-406 120,-426 126,-438 C134,-424 138,-402 136,-380 Z')}" fill="#5a3a3e"/>`;
  o += `<ellipse cx="${f1(t(142, -362)[0])}" cy="${f1(t(142, -362)[1])}" rx="${f1(6 * s)}" ry="${f1(3.4 * s)}" fill="${D.tan}"/>`;
  o += `<path d="${Q('M136,-348 C142,-356 156,-357 162,-348 C156,-342 142,-341 136,-348 Z')}" fill="${D.eye}" stroke="${INK}" stroke-width="${f1(2.8 * s)}"/>`;
  const e = t(150, -349); o += `<circle cx="${f1(e[0] + 2 * s)}" cy="${f1(e[1])}" r="${f1(4 * s)}" fill="${INK}"/><circle cx="${f1(e[0] + 3.4 * s)}" cy="${f1(e[1] - 1.6 * s)}" r="${f1(1.5 * s)}" fill="#fff"/>`;
  L([[134, -354], [148, -362], [164, -356]], 3.4);
  o += `<path d="${Q('M218,-342 C228,-344 236,-336 234,-326 C230,-318 220,-318 214,-324 C210,-332 212,-340 218,-342 Z')}" fill="${D.nose}" stroke="${INK}" stroke-width="${f1(2.2 * s)}"/>`;
  if (mood === 'pant') {
    o += `<path d="${Q('M170,-314 C186,-313 202,-315 218,-320 C212,-310 200,-306 188,-306 C180,-306 174,-309 170,-314 Z')}" fill="#4a1418" stroke="${INK}" stroke-width="${f1(2.4 * s)}"/>`;
    o += `<path d="${Q('M184,-308 C186,-302 192,-300 198,-302 C200,-306 198,-309 194,-310 Z')}" fill="${D.tongue}"/>`;
    L([[150, -314], [172, -313]], 3);
  } else L([[150, -314], [184, -312], [218, -320]], 3);
  [[198, -330], [204, -326], [200, -336]].forEach(([a, b]) => { const q = t(a, b); o += `<circle cx="${f1(q[0])}" cy="${f1(q[1])}" r="${f1(1.4 * s)}" fill="#5a5264"/>`; });
  o += `<path d="${ribbon([t(24, -274), t(62, -256), t(104, -262)], [7 * s, 7 * s, 7 * s], false)}" fill="${D.cord}" stroke="${INK}" stroke-width="${f1(1.6 * s)}"/>`;
  const bl = t(62, -250); o += `<path d="M${f1(bl[0] - 6 * s)},${f1(bl[1] + 8 * s)} C${f1(bl[0] - 6 * s)},${f1(bl[1] - 4 * s)} ${f1(bl[0] + 6 * s)},${f1(bl[1] - 4 * s)} ${f1(bl[0] + 6 * s)},${f1(bl[1] + 8 * s)} Z" fill="${D.gold}" stroke="${INK}" stroke-width="${f1(1.6 * s)}"/>`;
  L([[-162, -100], [-140, -170], [-80, -224], [0, -252], [30, -256]], 3.4, .85, D.rim);
  L([[76, -360], [100, -374], [132, -372], [150, -360]], 2.8, .85, D.rim);
  L([[124, -446], [138, -418], [142, -384]], 2.2, .7, D.rim);
  L([[88, -204], [86, -170], [72, -140]], 2.4, .3, D.warm);
  L([[70, -126], [72, -70], [74, -28]], 2.2, .75, D.rim);
  L([[-128, -40], [-142, -80], [-142, -110]], 2.4, .55, D.rim);
  L([[-176, -196], [-168, -238], [-126, -260]], 2.6, .75, D.rim);
  return o;
}
module.exports = { dog };
