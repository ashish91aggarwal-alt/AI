// Krishna for the Amavasya reel: a backlit figure, never a face close-up. Scripture/iconography attributes:
// mor mukut (peacock-feather crown), bansuri held to the right, tribhanga stance (head, torso and hips bent three ways),
// right leg crossed over the left with the toe resting on the ground, pitambar dhoti, uttariya scarf, vanamala to the knees.
// Two looks for the owner: A = black silhouette with a gold rim; B = deep-blue (shyam) figure backlit in colour.
// Every limb is a smooth tube through its joints (shoulder, elbow, wrist, hip, knee, ankle), so poses can animate later.

function catmull(pts, n = 10, closed = false) {
  const out = [], N = pts.length, segs = closed ? N : N - 1;
  const P = i => closed ? pts[(i + N) % N] : pts[Math.max(0, Math.min(N - 1, i))];
  for (let s = 0; s < segs; s++) {
    const p0 = P(s - 1), p1 = P(s), p2 = P(s + 1), p3 = P(s + 2);
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
    }
  }
  if (!closed) out.push(pts[N - 1].slice());
  return out;
}
const d = pts => 'M' + pts.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' L') + ' Z';
const shape = (pts, n = 8) => d(catmull(pts, n, true));

// a limb as one closed outline: chain of joints and a radius at each joint
function tube(chain, radii) {
  const c = catmull(chain, 12, false), n = c.length;
  const r = c.map((_, i) => { const u = i / (n - 1) * (radii.length - 1), k = Math.min(radii.length - 2, Math.floor(u)); return radii[k] + (radii[k + 1] - radii[k]) * (u - k); });
  const L = [], R = [];
  for (let i = 0; i < n; i++) {
    const q = c[Math.min(n - 1, i + 1)], o = c[Math.max(0, i - 1)];
    let tx = q[0] - o[0], ty = q[1] - o[1]; const m = Math.hypot(tx, ty) || 1; tx /= m; ty /= m;
    L.push([c[i][0] - ty * r[i], c[i][1] + tx * r[i]]); R.push([c[i][0] + ty * r[i], c[i][1] - tx * r[i]]);
  }
  const cap = (p, rr, a0) => [...Array(9).keys()].map(k => [p[0] + Math.cos(a0 - Math.PI * k / 8) * rr, p[1] + Math.sin(a0 - Math.PI * k / 8) * rr]);
  const e = c[n - 1], s0 = c[0];
  return d(L.concat(cap(e, r[n - 1], Math.atan2(L[n - 1][1] - e[1], L[n - 1][0] - e[0])), R.reverse(), cap(s0, r[0], Math.atan2(R[R.length - 1][1] - s0[1], R[R.length - 1][0] - s0[0]))));
}

// Standing tribhanga pose, flute to the viewer's right. Units: px at s=1, feet at (0,0), height about 940 (head about 1/7.5).
const POSE = {
  head: [26, -880],
  shN: [86, -772], elN: [156, -644], wrN: [214, -790],      // near arm: elbow down and out, hand on the flute's far holes
  shF: [-60, -760], elF: [-44, -676], wrF: [104, -832],     // far arm: crosses the chest, hand near the mouth
  hipA: [44, -480], knA: [52, -262], anA: [44, -34], toeA: [94, -2],     // standing leg, straight under the hip
  hipB: [-4, -476], knB: [6, -262], anB: [-58, -40], toeB: [-104, -4],  // crossed leg, toe resting on the ground
  flute: [[46, -858], [338, -752]],
};

function figure(o = {}) {
  const P = POSE, s = o.s || 1, X = o.x || 540, Y = o.y || 1500;
  const T = ([x, y]) => [X + x * s, Y + y * s];
  const t = (pts, r) => tube(pts.map(T), r.map(v => v * s));
  const sp = (pts, n) => shape(pts.map(T), n);
  const L = {}; // named layers, drawn back to front
  // hair: dark curls behind the neck to the shoulder blades
  L.hair = sp([[-24, -930], [-52, -880], [-60, -820], [-74, -760], [-60, -726], [-30, -744], [-6, -790], [40, -820], [64, -860], [56, -920], [20, -944]]);
  // uttariya: a ribbon from the far shoulder falling behind the body, the tail lifted by the wind
  L.scarf = sp([[-52, -770], [-96, -700], [-112, -600], [-104, -500], [-124, -420], [-170, -372], [-226, -360], [-196, -396], [-150, -430], [-138, -506], [-146, -610], [-128, -706], [-82, -772]], 8);
  L.scarfN = sp([[92, -760], [120, -680], [116, -590], [98, -520], [108, -470], [86, -480], [78, -560], [90, -660], [74, -740]], 8);
  L.legA = t([P.hipA, P.knA, P.anA], [40, 27, 15]);
  L.footA = sp([[P.anA[0] - 16, P.anA[1] - 6], [P.anA[0] + 14, P.anA[1] - 10], [P.toeA[0] + 6, P.toeA[1] - 6], [P.toeA[0], P.toeA[1] + 4], [P.anA[0] - 18, P.anA[1] + 30]]);
  L.legB = t([P.hipB, P.knB, P.anB], [40, 27, 14]);
  L.footB = sp([[P.anB[0] + 14, P.anB[1] - 8], [P.anB[0] - 12, P.anB[1] - 6], [P.toeB[0] - 4, P.toeB[1] - 2], [P.toeB[0] + 4, P.toeB[1] + 4], [P.anB[0] + 12, P.anB[1] + 16]]);
  // pitambar dhoti: waist to mid-shin, a pleated front panel falling between the legs
  L.dhoti = sp([[-46, -572], [62, -580], [82, -520], [92, -420], [94, -320], [86, -220], [62, -196], [38, -230], [22, -170], [4, -150], [-14, -176], [-28, -222], [-50, -210], [-64, -300], [-62, -420], [-56, -520]], 6);
  // kamarbandh (sash knot) hanging at the hip
  L.sash = sp([[38, -572], [60, -560], [66, -500], [58, -420], [46, -430], [44, -500]]);
  // torso: chest swayed to the left of the hips (tribhanga), slim waist
  L.torso = sp([[-6, -800], [52, -800], [92, -778], [94, -730], [76, -660], [60, -600], [62, -566], [-46, -566], [-46, -604], [-64, -660], [-74, -722], [-62, -764], [-34, -790]], 6);
  L.neck = sp([[0, -830], [44, -832], [46, -790], [2, -786]]);
  L.armF = t([P.shF, P.elF, P.wrF], [30, 20, 13]);
  L.armN = t([P.shN, P.elN, P.wrN], [30, 21, 13]);
  L.flute = t(P.flute, [8, 7]);
  // slim side-palms wrapped round the flute, fingers along the bamboo
  const ang = Math.atan2(P.flute[1][1] - P.flute[0][1], P.flute[1][0] - P.flute[0][0]);
  const handAt = (w, len) => { const c = Math.cos(ang), si = Math.sin(ang), R = ([u, v]) => [w[0] + u * c - v * si, w[1] + u * si + v * c];
    return sp([[-14, -12], [len * 0.5, -16], [len, -10], [len + 6, 2], [len - 4, 12], [8, 16], [-12, 10]].map(R)); };
  L.handF = handAt(P.wrF, 54); L.handN = handAt(P.wrN, 56);
  // head turned toward the flute, chin a little down
  const hd = P.head;
  // head turned toward the flute: a 3/4 profile so brow, nose and lips read in silhouette; lips meet the flute
  L.head = sp([[hd[0] - 44, hd[1] - 18], [hd[0] - 34, hd[1] - 54], [hd[0] + 0, hd[1] - 66], [hd[0] + 34, hd[1] - 54], [hd[0] + 46, hd[1] - 30], [hd[0] + 50, hd[1] - 14], [hd[0] + 62, hd[1] + 2], [hd[0] + 54, hd[1] + 10], [hd[0] + 56, hd[1] + 20], [hd[0] + 52, hd[1] + 28], [hd[0] + 46, hd[1] + 42], [hd[0] + 24, hd[1] + 58], [hd[0] - 6, hd[1] + 52], [hd[0] - 30, hd[1] + 34], [hd[0] - 42, hd[1] + 10]], 5);
  // mukut: a rounded crown band with soft lotus-petal points
  L.crown = sp([[hd[0] - 46, hd[1] - 30], [hd[0] - 44, hd[1] - 62], [hd[0] - 32, hd[1] - 70], [hd[0] - 22, hd[1] - 88], [hd[0] - 8, hd[1] - 76], [hd[0] + 6, hd[1] - 94], [hd[0] + 20, hd[1] - 78], [hd[0] + 34, hd[1] - 86], [hd[0] + 42, hd[1] - 66], [hd[0] + 46, hd[1] - 40], [hd[0] + 2, hd[1] - 52]], 5);
  // mor pankh: one broad peacock plume tucked in the crown, leaning back, fanned barbs and the eye near its top
  const fb = [hd[0] + 4, hd[1] - 86];
  { // plume with fanned barbs: the smooth outline, then every 3rd point pushed out to make a soft fringe
    const base = catmull([[fb[0] - 2, fb[1] + 4], [fb[0] + 4, fb[1] - 30], [fb[0] + 12, fb[1] - 70], [fb[0] + 14, fb[1] - 112], [fb[0] + 2, fb[1] - 146], [fb[0] - 20, fb[1] - 162], [fb[0] - 40, fb[1] - 150], [fb[0] - 44, fb[1] - 118], [fb[0] - 32, fb[1] - 80], [fb[0] - 16, fb[1] - 40], [fb[0] - 10, fb[1] - 4]], 8, true);
    const cx = fb[0] - 15, cy = fb[1] - 100;
    // fine barbs: thin tapering hairs standing out along the plume's edge (not spikes)
    let barbs = '';
    base.forEach(([x, y], i) => { if (i % 2 || y > fb[1] - 24) return; const dx = x - cx, dy = y - cy, m = Math.hypot(dx, dy) || 1, len = 16 + (i * 7) % 9;
      const a = T([x, y]), b = T([x + dx / m * len, y + dy / m * len - 4]), n = [-dy / m * 1.6 * s, dx / m * 1.6 * s];
      barbs += `M${(a[0] + n[0]).toFixed(1)} ${(a[1] + n[1]).toFixed(1)} L${b[0].toFixed(1)} ${b[1].toFixed(1)} L${(a[0] - n[0]).toFixed(1)} ${(a[1] - n[1]).toFixed(1)} Z `; });
    L.feather = d(base.map(T)) + ' ' + barbs; L.featherStem = t([[fb[0] - 6, fb[1] + 6], [fb[0] - 10, fb[1] - 60]], [3, 2]); }
  const eye = T([fb[0] - 16, fb[1] - 124]);
  // kundal: makara earring hanging at the ear
  L.kundal = sp([[hd[0] - 18, hd[1] + 10], [hd[0] - 4, hd[1] + 22], [hd[0] - 8, hd[1] + 46], [hd[0] - 22, hd[1] + 50], [hd[0] - 30, hd[1] + 30]]);
  const garland = catmull([[-50, -790], [-56, -660], [-40, -520], [-8, -380], [22, -330], [46, -380], [70, -520], [82, -660], [78, -786]].map(T), 10, false);
  const order = ['scarf', 'hair', 'legB', 'footB', 'legA', 'footA', 'dhoti', 'torso', 'sash', 'neck', 'scarfN', 'armF', 'head', 'kundal', 'crown', 'featherStem', 'feather', 'flute', 'armN', 'handF', 'handN'];
  return { L, order, eye, T, s, garland, featherAng: -0.95 };
}

module.exports = { figure, catmull, shape, tube, d };
