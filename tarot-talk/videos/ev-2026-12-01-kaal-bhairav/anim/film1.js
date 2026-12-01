// Film part 1 (0 - 22 s), cinematic rebuild. Timed to Pavan take B:
// L1 0.10-4.11 hook | L2 4.82-10.43 Meru, pride | L3 11.07-16.30 fifth head, Bhairav appears | L4 16.83-21.28 the nail
const { sceneDefs, meru } = require('../scenes');
const R = require('../brahma2'), B = require('../bhairav6');
const X = require('./fx');
const { f, seg, lerp, ease, hash, noise, shoot, shake, embers, dust, shockwave, flare, godRays, bloom, title } = X;
const { ribbon } = require('../helpers');
const { liveBhairav, liveBrahma, blinkAt } = require('./live');
const VENV = require('./venv.json');
const Wk = require('./walkers');
// lip movement follows the spoken syllables, smoothed over 2 samples (48 per second)
const mouthAt = t => { const i = Math.floor(t * 48); const v = ((VENV[i] || 0) + (VENV[i + 1] || 0) + (VENV[i - 1] || 0)) / 3; return Math.max(0, Math.min(1, (v - .12) * 1.4)); };
// silhouettes for the duel: Bhairav (front, left) and Brahma seated (right) with a compact fifth head on the crowns
function bhairavPose(t, sw) {
  const p = B.pose(); p.t = t;
  // his left lower arm: wind-up high (0) -> slash across and down to his left (1), through shoulder, elbow, wrist
  const K0 = [[652, 768], [690, 600], [600, 430]], K1 = [[652, 768], [800, 760], [960, 860]];
  const e = sw < .5 ? 2 * sw * sw : 1 - Math.pow(-2 * sw + 2, 2) / 2;
  p.lR = K0.map((q, i) => [lerp(q[0], K1[i][0], e) + (i === 1 ? 60 * Math.sin(Math.PI * e) : 0), lerp(q[1], K1[i][1], e) - (i === 1 ? 40 * Math.sin(Math.PI * e) : 0)]);
  p.lRAng = lerp(-120, 20, e);
  p.legR = [[592, 1030], [690, 1240], [720, 1540]]; p.legL = [[494, 1060], [440, 1300], [380, 1556]];   // a wide fighting stance
  return p;
}
function duel(t, sw, headU, cutAt) {
  const bp = bhairavPose(t, sw), bsil = inner(B.build(bp, { noBg: true, noKapala: true }));
  const rp = R.pose(); rp.tilt = headU > 0 ? -10 * Math.min(1, headU * 3) : 3; const rsil = inner(R.build(rp, { noBg: true }));
  // fifth head: sits right on the central crown (no neck); after the cut it flies up and away, spinning, and burns to embers
  const hx = 548, hy = 596; const u = Math.max(0, headU);
  const fx = hx + 300 * u, fy = hy - 480 * u + 300 * u * u, rot = 200 * u, hs = 1 + .8 * u;
  const head = `<g transform="translate(${f(fx)},${f(fy)}) rotate(${f(rot)}) scale(${f(hs)})"><ellipse cx="0" cy="0" rx="62" ry="74"/><path d="M-50,-40 C-50,-110 50,-110 50,-40 Z"/><path d="M-8,-104 L0,-140 L8,-104 Z"/><path d="M-30,60 C-20,96 20,96 30,60 Z"/></g>`;
  const B_ = `<g transform="translate(-60,600) scale(.62)">${bsil}</g>`, R_ = `<g transform="translate(400,690) scale(.62)">${rsil}${u < .97 ? `<g opacity="${f(Math.min(1, 1.6 * (1 - u)))}">${head}</g><g opacity="${f(u > 0 ? .9 * (1 - u) : 0)}" filter="url(#rimTop)">${head}</g>` : ''}</g>`;
  return { B: B_, R: R_, tip: (() => { const tp = B.fingertip(bp); return [-60 + tp[0] * .62, 600 + tp[1] * .62]; })(), headPos: [400 + fx * .62, 690 + fy * .62] };
}
const inner = svg => svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '');
const M = meru();
const backNoBeam = M.back.replace(/<path d="M540,0[^>]*\/>/g, '').replace(/<rect x="(400|500|528)"[^>]*\/>/g, '');
const beam = (M.back.match(/<path d="M540,0[^>]*\/>|<rect x="(400|500|528)"[^>]*\/>/g) || []).join('');

// big soft cloud wisps that fly past the lens when the camera dollies through the cloud sea
function wisps(t, seed = 1, n = 7, col = '#efe0ff') {
  let s = ''; for (let i = 0; i < n; i++) { const x = hash(i + seed) * 1080, y = 600 + hash(i * 3 + seed) * 1300, rx = 260 + hash(i * 5) * 260, ry = 90 + hash(i * 7) * 80; s += `<ellipse cx="${f(x + Math.sin(t * .3 + i) * 30)}" cy="${f(y)}" rx="${f(rx)}" ry="${f(ry)}" fill="${col}" opacity="${f(.18 + hash(i) * .2)}"/>`; }
  return `<g filter="url(#dof24)">${s}</g>`;
}
function brahma(t, o = {}) {
  const p = R.pose();
  const br = Math.sin(t * Math.PI / 2) * 4;
  ['uL', 'uR', 'lL', 'lR'].forEach(k => { p[k] = p[k].map((q, i) => i === 0 ? q : [q[0], q[1] - br * (i === 1 ? .6 : 1)]); });
  // his claim: the hand with the Veda rises through the elbow and wrist as he says it, the other upper hand opens outward
  const g = seg(t, o.g0 ?? 99, (o.g0 ?? 99) + .7);
  p.uR = [p.uR[0], [p.uR[1][0] + 30 * g, p.uR[1][1] - 80 * g], [p.uR[2][0] + 20 * g, p.uR[2][1] - 150 * g]];
  p.uL = [p.uL[0], [p.uL[1][0] - 14 * g, p.uL[1][1] - 14 * g], [p.uL[2][0] - 30 * g, p.uL[2][1] - 30 * g]];
  p.tilt = (o.tilt ?? 0);
  // bowing: shoulders and arms sink through the joints, eyes close
  const bw = o.bow || 0;
  ['uL', 'uR'].forEach(k => { p[k] = [p[k][0], [p[k][1][0], p[k][1][1] + 40 * bw], [p[k][2][0], p[k][2][1] + 90 * bw]]; });
  p.blink = o.blink || 0; p.mouthOpen = o.talk ? mouthAt(t) : 0; liveBrahma(p, t);
  return inner(R.build(p, { noBg: true }));
}
function bhairav(t, o = {}) {
  const p = B.pose(); p.t = t;
  const br = Math.sin(t * Math.PI / 1.6) * 7;
  ['uL', 'uR', 'lL'].forEach(k => { p[k] = p[k].map((q, i) => i === 0 ? q : [q[0], q[1] - br * (i === 1 ? .6 : 1)]); });
  // arrival: the upper right arm (damaru) and lower right arm (sword) come up into place through the elbow and wrist
  const ar = 1 - (o.arrive ?? 1);
  p.uL = [p.uL[0], [p.uL[1][0] + 40 * ar, p.uL[1][1] + 110 * ar], [p.uL[2][0] + 60 * ar, p.uL[2][1] + 230 * ar]];
  p.lL = [p.lL[0], [p.lL[1][0] + 20 * ar, p.lL[1][1] + 40 * ar], [p.lL[2][0] + 40 * ar, p.lL[2][1] + 70 * ar]];
  if (o.tilt != null) p.tilt = o.tilt;
  const u = o.raise || 0, rest = [[652, 768], [740, 894], [870, 966]], up = [[652, 768], [790, 790], [878, 660]];
  p.lR = rest.map((q, i) => [lerp(q[0], up[i][0], u), lerp(q[1], up[i][1], u)]);
  p.lRAng = lerp(4, -62, u);
  p.blink = o.blink ?? blinkAt(t); p.look = o.look || 0; p.expr = o.expr || 'stern';
  liveBhairav(p, t, o.energy || 0);
  return { svg: inner(B.build(p, { noBg: true, noKapala: true })), p };
}
function silhouette(t, withFifth, dissolve = 0) {
  const p = R.pose(); p.tilt = 0;
  const body = `<g transform="translate(1096,0) scale(-1,1)">${inner(R.build(p, { noBg: true }))}</g>`;
  const x = 548, y = 806;
  // speaking: the head turns up and out on its neck joint; the jaw (with the beard) opens and closes with the words
  const talking = t > 11.05 && t < 13.65, syl = talking ? Math.max(0, Math.sin((t - 11.05) * Math.PI * 2 * 2.6)) * (0.6 + 0.4 * Math.sin(t * 3.1)) : 0;
  const turn = talking ? -10 - 6 * Math.sin((t - 11.05) * 1.7) : -6;
  const jaw = 14 * syl;
  const nx = x + 6, ny = y - 120;
  const head = `<g transform="rotate(${f(turn)} ${nx} ${ny})">
    <path d="M${nx - 44},${ny + 10} C${nx - 40},${ny - 30} ${nx - 36},${ny - 60} ${nx - 30},${ny - 80} L${nx + 34},${ny - 76} C${nx + 34},${ny - 50} ${nx + 38},${ny - 20} ${nx + 46},${ny + 10} Z"/>
    <path d="M${nx - 46},${ny - 120} C${nx - 56},${ny - 170} ${nx - 30},${ny - 206} ${nx + 4},${ny - 206} C${nx + 40},${ny - 204} ${nx + 60},${ny - 180} ${nx + 62},${ny - 150} C${nx + 64},${ny - 138} ${nx + 76},${ny - 128} ${nx + 82},${ny - 118} C${nx + 84},${ny - 110} ${nx + 74},${ny - 106} ${nx + 66},${ny - 104} L${nx + 62},${ny - 92} C${nx + 30},${ny - 84} ${nx - 30},${ny - 80} ${nx - 46},${ny - 120} Z"/>
    <g transform="rotate(${f(jaw)} ${nx + 10} ${ny - 98})"><path d="M${nx - 30},${ny - 96} C${nx},${ny - 98} ${nx + 40},${ny - 100} ${nx + 62},${ny - 96} C${nx + 60},${ny - 70} ${nx + 48},${ny - 40} ${nx + 30},${ny - 22} C${nx + 20},${ny - 14} ${nx},${ny - 18} ${nx - 6},${ny - 30} C${nx - 20},${ny - 50} ${nx - 30},${ny - 70} ${nx - 30},${ny - 96} Z"/></g>
    <path d="M${nx - 48},${ny - 160} C${nx - 52},${ny - 220} ${nx - 20},${ny - 252} ${nx + 8},${ny - 254} C${nx + 36},${ny - 250} ${nx + 58},${ny - 222} ${nx + 54},${ny - 170} C${nx + 20},${ny - 184} ${nx - 20},${ny - 184} ${nx - 48},${ny - 160} Z"/>
    <path d="M${nx},${ny - 252} C${nx - 2},${ny - 268} ${nx + 6},${ny - 278} ${nx + 10},${ny - 284} C${nx + 14},${ny - 278} ${nx + 20},${ny - 268} ${nx + 18},${ny - 252} Z"/></g>`;
  const fifth = withFifth ? `<g fill="#000" opacity="${f(1 - dissolve)}">${head}</g>` : '';
  return `<g filter="url(#silF)">${body}${fifth}</g><g filter="url(#rimTop)" opacity="${f(.75 + .25 * Math.max(0, noise(t * 14, 5)))}">${body}${fifth}</g><g filter="url(#rimLeft)" opacity=".9">${fifth}</g><g filter="url(#rimRight)" opacity=".9">${fifth}</g>`;
}
let SD = 5; const rnd = () => (SD = (SD * 16807) % 2147483647) / 2147483647;
const TONGUES = Array.from({ length: 11 }, (_, i) => ({ u: i / 10, ph: rnd() * 6.28, h: .5 + rnd() * .5, w: .8 + rnd() * .4 }));
function flames(t, cx, by, W, H) {
  const cols = ['#c0221b', '#e2401c', '#ff8a1f', '#ffd23f']; let o = '';
  cols.forEach((c, li) => { const lk = 1 - li * .22; TONGUES.forEach(fl => { const x = cx + (fl.u - .5) * W * lk, h = H * fl.h * lk * (0.85 + 0.15 * Math.sin(t * 9 + fl.ph)) * (1 - Math.abs(fl.u - .5) * .8), w = 170 * fl.w * lk; const pts = []; for (let j = 0; j <= 5; j++) { const v = j / 5; pts.push([x + Math.sin(t * 5 + fl.ph + v * 3) * 34 * v, by - h * v]); } o += `<path d="${ribbon(pts, [w, w * .92, w * .74, w * .5, w * .24, 1])}" fill="${c}" stroke="${li ? 'none' : '#150c10'}" stroke-width="3"/>`; }); });
  return o;
}
const defsExtra = `<defs><linearGradient id="topShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient><filter id="silF"><feComponentTransfer in="SourceAlpha" result="A"><feFuncA type="discrete" tableValues="0 0 1 1"/></feComponentTransfer><feFlood flood-color="#07040a"/><feComposite in2="A" operator="in"/></filter><linearGradient id="redPillar" x1="0" x2="1"><stop offset="0" stop-color="#ff3b1a" stop-opacity="0"/><stop offset=".5" stop-color="#ff5a1f"/><stop offset="1" stop-color="#ff3b1a" stop-opacity="0"/></linearGradient></defs>`;

function frame(t) {
  X.setT(t);
  let s = '', grade = 'gradeGold';
  const fl = 0.95 + 0.05 * noise(t * 8, 3);
  if (t < 2.35) {
    // HOOK. 0-1.25: a storm; lightning reveals the giant shadow of Kaal Bhairav, eyes burning, damaru stirring.
    // 1.25-2.35: a glimpse of Brahma with five heads, gold-lit, the camera pushing in on the fifth.
    if (t < 1.25) {
      grade = 'gradeRed';
      const fl = Math.max(Math.exp(-Math.pow((t - .3) / .05, 2)), .8 * Math.exp(-Math.pow((t - .85) / .06, 2))), S = Wk.bhairavSil(t, 540, 2050, 1.25, .5);
      const sky = `<rect x="-400" y="-400" width="1880" height="2800" fill="#07040c"/>` + `<rect x="-400" y="-400" width="1880" height="2800" fill="#c9b8ff" opacity="${f(.55 * fl)}"/>`;
      const bolt = fl > .3 ? `<path d="M760,-20 L700,260 L760,300 L640,640 L700,660 L560,1000" fill="none" stroke="#fff" stroke-width="7" opacity="${f(fl)}" filter="url(#dof2)"/>` : '';
      const eyes = S.eyes.map(([x, y]) => `<circle cx="${f(x)}" cy="${f(y)}" r="22" fill="#ff3a1a" opacity="${f(.4 + .6 * seg(t, .1, .5))}" filter="url(#dof6)"/><circle cx="${f(x)}" cy="${f(y)}" r="8" fill="#ffd0a0" opacity="${f(seg(t, .1, .5))}"/>`).join('');
      s += shoot([{ svg: sky + bolt, k: .1 }, { svg: wisps(t, 41, 8, '#2a1f3a'), k: .5 },
        { svg: `<g opacity="${f(.35 + .65 * Math.max(fl, seg(t, .3, 1.2) * .5))}">${S.sil}</g><g opacity="${f(.25 + .75 * fl)}">${S.rim}</g>` + eyes, k: 1 },
        { svg: wisps(t, 43, 5, '#140c1e'), k: 1.8 }], { zoom: lerp(1.05, 1.25, ease(t / 1.25)), y: lerp(1000, 900, t / 1.25), roll: lerp(-3, 1, t / 1.25) });
      // the big title card over the shadow (first frame until the shadow scene ends), Instagram bold style
      { const A = (txt, y, size, fill) => `<text x="540" y="${y}" text-anchor="middle" font-family="Anton" font-size="${size}" fill="${fill}" stroke="#0b0306" stroke-width="14" stroke-linejoin="round" paint-order="stroke" letter-spacing="3">${txt}</text>`;
        const o = 1 - seg(t, 1.12, 1.25);
        s += `<g opacity="${f(o)}"><rect y="800" width="1080" height="640" fill="url(#botShade)"/><g transform="rotate(-3 540 1120)" filter="url(#ds2)">`
          + A('KAAL BHAIRAV JAYANTI', 990, 90, 'url(#gld2)') + A('1 DECEMBER 2026', 1085, 66, '#ffffff')
          + `<path d="M230,1122 L850,1108 L858,1268 L222,1280 Z" fill="#d4141c"/>` + `<text x="542" y="1246" text-anchor="middle" font-family="Anton" font-size="128" fill="#fff3b0" stroke="#3a0206" stroke-width="8" paint-order="stroke" letter-spacing="6">KA RAHASYA</text></g></g>`; }
    } else {
      const u = seg(t, 1.25, 2.35), rp = R.pose(); rp.tilt = -4;
      const head = `<g transform="translate(548,596)"><ellipse cx="0" cy="0" rx="62" ry="74"/><path d="M-50,-40 C-50,-110 50,-110 50,-40 Z"/><path d="M-8,-104 L0,-140 L8,-104 Z"/></g>`;
      const fig = `<g transform="translate(-60,330) scale(1.12)">${inner(R.build(rp, { noBg: true }))}${head}</g>`;
      // shown in colour, backlit by the pillar, so his three front heads read clearly; the camera pushes from full figure toward his faces
      const ch = brahma(t, { tilt: -6, talk: false });
      s += shoot([{ svg: backNoBeam, k: .1 }, { svg: beam, k: .15 }, { svg: `<g transform="translate(-60,-20) scale(1.12)"><circle cx="548" cy="760" r="320" fill="#ffd27a" opacity=".25" filter="url(#dof24)"/>${ch}<g filter="url(#rimTop)" opacity=".7">${ch}</g></g>`, k: 1 }, { svg: wisps(t, 47, 3), k: 2 }],
        { x: 560, y: lerp(980, 760, ease(u)), zoom: lerp(.95, 1.5, ease(u)), roll: lerp(2, -2, u) });
      s += `<rect width="1080" height="1920" fill="#fff6dc" opacity="${f(.8 * Math.max(0, 1 - (t - 1.25) / .12))}"/>`;
    }
  } else if (t < 4.6) {
    // S2 crane up out of the cloud sea; the pillar ignites on "kisne kaata" with a shockwave across the clouds; whip tilt on "kyun"
    const ign = seg(t, 2.35, 2.6), up = ease(Math.min(1, t / 3.7)), whip = seg(t, 3.75, 4.05);
    const camY = lerp(1640, 980, up) - 520 * whip, [sx, sy] = shake(t, 2.4, 22);
    s += shoot([
      { svg: backNoBeam, k: .15 }, { svg: `<g opacity="${f(ign * fl)}">${beam}</g>`, k: .2 },
      { svg: `<g opacity="${f(.2 + .8 * ign)}">${M.mid}</g>`, k: .5 },
      { svg: M.front + shockwave(t, 2.4, 540, 1600, 1400, .16), k: 1 },
      { svg: wisps(t, 3) + embers(t, { n: 14, x0: 300, x1: 780, y0: 1900, rise: 260, seed: 9, size: 2.2 }), k: 1.8 },
    ], { x: 540 + 80 * Math.sin(t * .6), roll: 3 * Math.sin(t * .5), y: camY, zoom: 1.15, sx, sy, focus: 1, aperture: 6 });
    s += flare(540, 1580 - (camY - 980) * .6, ign * (1 - seg(t, 2.6, 3.6)) * 1.4 + .25 * ign);
    if (whip > 0 && whip < 1) s = `<g filter="url(#mbv${whip > .3 && whip < .7 ? 50 : 16})">${s}</g>`;
    s += `<rect width="1080" height="1920" fill="#fff8e0" opacity="${f(.7 * Math.max(0, 1 - Math.abs(t - 2.42) / .12))}"/>`;
  } else if (t < 6.3) {
    // S3 dolly through the cloud layers toward Meru; rays turn slowly
    const u = seg(t, 4.6, 6.3);
    s += shoot([
      { svg: backNoBeam + godRays(t, 540, 760, 16, 2400, .22), k: .1 }, { svg: `<g opacity="${f(fl)}">${beam}</g>`, k: .15 },
      { svg: M.mid, k: .35 }, { svg: `<circle cx="540" cy="700" r="130" fill="#ffe7a0" opacity=".6" filter="url(#dof24)"/><g transform="translate(452,500) scale(.16)">${brahma(t, {})}</g>`, k: .35 }, { svg: M.front, k: .9 }, { svg: wisps(t, 7, 9), k: 2.4 },
    ], { y: 900, zoom: 1 + .5 * u, focus: .4, aperture: 3 });
    s += dust(t, { n: 30, op: .35 });
  } else if (t < 10.6) {
    // S4 low-angle hero on Brahma: slow orbit (parallax), dutch roll, rack focus from the near lotus petals to his face
    const u = (t - 6.3) / 4.3, focus = lerp(1.7, 1, seg(t, 6.3, 7.0)), thunder = Math.max(0, 1 - Math.abs(t - 9.55) / .08);
    const ch = brahma(t, { g0: 7.4, tilt: -6.5 * seg(t, 6.4, 7.1), talk: t > 7.3 });
    const petals = `<g transform="translate(0,0)"><path d="M-60,1960 C-40,1700 80,1560 200,1500 C240,1640 180,1840 120,1960 Z" fill="#f08fb0"/><path d="M1140,1960 C1120,1720 1000,1580 880,1520 C840,1660 900,1860 960,1960 Z" fill="#ea7fa3"/></g>`;
    s += shoot([
      { svg: backNoBeam + godRays(t, 540, 400, 16, 2400, .25), k: .12 }, { svg: `<g opacity="${f(fl * (1 - .7 * thunder))}">${beam}</g>`, k: .15 },
      { svg: M.mid, k: .3 },
      { svg: `<g transform="translate(-60,-20) scale(1.12)"><circle cx="548" cy="736" r="300" fill="#ffd27a" opacity="${f(.1 + .04 * Math.sin(t * 1.7))}" filter="url(#dof24)"/>${ch}<g filter="url(#rimTop)" opacity=".55">${ch}</g></g>`, k: 1 },
      { svg: M.front, k: 1.25 }, { svg: wisps(t, 11, 6), k: 2.0 }, { svg: petals, k: 1.8 },
    ], { x: lerp(760, 320, ease(u)), y: lerp(1000, 900, u), zoom: 1.1 + .12 * u, roll: lerp(-6, 2, ease(u)), focus, aperture: 12 });
    s += dust(t, { n: 26, op: .3 });
    s += `<rect width="1080" height="1920" fill="#000" opacity="${f(.45 * thunder)}"/>`;
  } else if (t < 13.7) {
    // S5 the insult: Brahma front-on, chin raised in pride, talking; the pillar strobes behind him; slow push from mid shot into his face
    const u = ease(seg(t, 10.6, 13.7)), strobe = .75 + .25 * Math.max(0, Math.sin(t * 23) * Math.sin(t * 7.3));
    const ch = brahma(t, { tilt: -8 + 3 * Math.sin(t * 1.3), talk: true });
    s += shoot([
      { svg: backNoBeam, k: .1 }, { svg: `<rect x="330" y="0" width="420" height="1920" fill="url(#pillarG)" filter="url(#b30)" opacity="${f(strobe)}"/>${beam}`, k: .12 },
      { svg: M.mid, k: .3 },
      { svg: `<g transform="translate(-60,-20) scale(1.12)">${ch}<g filter="url(#rimTop)" opacity="${f(.4 + .3 * strobe)}">${ch}</g></g>`, k: 1 },
      { svg: wisps(t, 21, 5), k: 2.2 },
    ], { x: lerp(560, 556, u), y: lerp(820, 640, u), zoom: lerp(1.3, 2.6, u), roll: lerp(-3, 2, u), focus: 1, aperture: 6 });
    s += dust(t, { n: 50, op: .4, drift: 60 });
    s += `<rect width="1080" height="1920" fill="#fff6dc" opacity="${f(.85 * Math.max(0, 1 - (t - 10.6) / .2))}"/>`;
  } else if (t < 17.1) {
    // S6 smash to black, then the pillar goes crimson in a shockwave; embers blow at the lens; the camera cranes up
    // Bhairav's body from his feet to his eyes through the receding fire; the eyes ignite on his name; title burns in
    grade = 'gradeRed';
    const red = seg(t, 13.82, 14.0), down = seg(t, 14.9, 16.0), crane = ease((t - 14.0) / 1.6), [sx, sy] = shake(t, 13.84, 30, .9);
    const bh = bhairav(t, { arrive: seg(t, 14.2, 15.3), blink: t < 15.45 ? .45 * seg(t, 14.9, 15.1) : 0, expr: t > 16.05 && t < 16.9 ? 'roar' : 'stern', tilt: -4 + 5 * seg(t, 14.4, 15.0) - 5 * seg(t, 15.4, 15.8), energy: seg(t, 15.2, 15.8) });
    const camY = lerp(1700, 620, crane), zoom = lerp(1.9, 1.45, crane);
    s += shoot([
      { svg: backNoBeam, k: .1 }, { svg: `<rect x="380" y="0" width="320" height="1920" fill="url(#redPillar)" filter="url(#b30)" opacity="${f(red * fl)}"/>`, k: .12 },
      { svg: M.mid, k: .3 },
      { svg: `<g transform="translate(108,280) scale(0.8)">${bh.svg}<g filter="url(#rimTop)" opacity=".6">${bh.svg}</g></g>`, k: 1 },
      { svg: `<g filter="url(#heat)">${flames(t, 540, 1760, 1000, 1150 * (1 - .82 * down) * red)}</g>` + M.front, k: 1.1 },
      { svg: embers(t, { n: 70, outward: 520, cx: 540, cy: 1300, seed: 3, t0: 13.84, size: 1.6 }), k: 1.6 },
    ], { y: camY, x: 540 + 60 * Math.sin((t - 14) * .9), zoom, roll: lerp(-5, 3, crane), sx, sy, focus: 1, aperture: 3 });
    const eg = seg(t, 15.45, 15.75); if (eg > 0) { const ey = 280 + 556 * .8, ex = 108 + 548 * .8, sc = zoom, oy = (960 - camY); [-1, 1].forEach(sd => { const x = 540 + (ex + sd * 29 - 540) * sc, y = 960 + oy + (ey - 960) * sc; s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(26 * eg)}" fill="#ffb347" opacity=".85" filter="url(#dof6)"/>` + flare(x, y, .35 * eg * (1 - seg(t, 16.0, 16.8))); }); }
    s += `<rect width="1080" height="1920" fill="#000" opacity="${f(t < 13.82 ? 1 : 0)}"/>`;
    s += `<rect width="1080" height="560" fill="url(#topShade)" opacity="${f(seg(t, 15.6, 15.9))}"/>` + title('KAAL BHAIRAV', t, 15.75, 17.1, 330, 96);
  } else if (t < 18.6) {
    // S7 extreme close-up over the shoulder: the left hand rises slowly; focus racks from the nail to the fifth head far away and back;
    // the sound pulls away to heartbeats; a point of light gathers at the nail
    grade = 'gradeRed';
    const u = seg(t, 17.1, 18.5), bh = bhairav(t, { raise: u, look: 6 * seg(t, 17.8, 18.2) });
    const tip = B.fingertip(bh.p), tx = 108 + tip[0] * .8, ty = 280 + tip[1] * .8;
    const rack = t < 18.2 ? 1 : t < 18.9 ? lerp(1, .3, seg(t, 18.2, 18.6)) : lerp(.3, 1, seg(t, 18.9, 19.2));
    s += shoot([
      { svg: backNoBeam, k: .08 }, { svg: `<rect x="380" y="0" width="320" height="1920" fill="url(#redPillar)" filter="url(#b30)" opacity="${f(.85 * fl)}"/>`, k: .1 },
      { svg: `<g transform="translate(600,380) scale(0.36)" filter="url(#silF)">${inner(R.build(R.pose(), { noBg: true }))}</g>`, k: .3 },
      { svg: `<g transform="translate(108,280) scale(0.8)">${bh.svg}<g filter="url(#rimTop)" opacity=".6">${bh.svg}</g></g>`, k: 1 },
      { svg: embers(t, { n: 30, x0: 0, x1: 1080, y0: 1900, rise: 160, seed: 6 }), k: 1.5 },
    ], { x: lerp(tx, tx - 40, u), y: lerp(ty + 160, ty + 40, u), zoom: 2.3, focus: rack, aperture: 10 });
    const g = seg(t, 18.9, 19.7);
    if (g > 0) { const gx = 540 + 40 * 2.3 * (1 - u) * 0, gy = 960 - 40 * 2.3 + 0; s += flare(540 + (40 * u) * 2.3 * 0, 960 - (40 + 120 * (1 - u)) * 0 + (ty - (lerp(ty + 160, ty + 40, u))) * 2.3, .9 * g, 0); }
  } else if (t < 20.8) {
    // S8 the strike, in silhouette against a blood-red sun: wind-up hold, a 0.12 s slash with a burning light-trail,
    // two inverted impact frames, then slow motion as the fifth head spins away and burns into embers; Brahma recoils
    grade = 'gradeRed';
    const sw = seg(t, 19.70, 19.82), headU = t < 19.82 ? 0 : Math.pow(seg(t, 19.82, 20.8), .8) * .9;
    const D = duel(t, sw, headU), [sx, sy] = shake(t, 19.8, 34, .8);
    const sky = `<rect x="-400" y="-400" width="1880" height="2800" fill="#2a0508"/><circle cx="560" cy="900" r="520" fill="#ff3a1a" opacity=".9" filter="url(#dof24)"/><circle cx="560" cy="900" r="380" fill="#ffb060"/><circle cx="560" cy="900" r="300" fill="#fff0c8"/>`;
    const ground = `<path d="M-400,1500 C100,1440 900,1440 1480,1500 L1480,2400 L-400,2400 Z" fill="#000"/>`;
    // light trail: the arc the nail traced in the last 0.12 s
    let trail = '';
    if (sw > 0) { const pts = []; for (let k = 0; k <= 10; k++) { const sv = Math.max(0, sw - .5 + k * .05); pts.push(duel(t, sv, 0, 0).tip); }
      const fade = 1 - seg(t, 19.84, 20.2); trail = `<path d="M${pts.map(q => f(q[0]) + ',' + f(q[1])).join(' L')}" fill="none" stroke="#ffe7a0" stroke-width="44" stroke-linecap="round" opacity="${f(fade)}" filter="url(#dof6)"/><path d="M${pts.map(q => f(q[0]) + ',' + f(q[1])).join(' L')}" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity="${f(fade)}"/>`; }
    const burst = headU > 0 ? embers(t, { n: 70, outward: 380, cx: D.headPos[0], cy: D.headPos[1], seed: 31, t0: 19.82, size: 2 }) : '';
    const inv = t >= 19.82 && t < 19.905;
    const scene = shoot([
      { svg: sky, k: .15 }, { svg: ground, k: .6 },
      { svg: `<g filter="url(#silF)">${D.B}${D.R}</g>` + trail + burst, k: 1 },
      { svg: embers(t, { n: 30, x0: 0, x1: 1080, y0: 1900, rise: 160, seed: 6 }), k: 1.5 },
    ], { x: lerp(520, 600, seg(t, 18.6, 19.7)) + 20 * seg(t, 19.9, 20.8), y: lerp(1080, 1000, seg(t, 18.6, 19.7)) - 90 * seg(t, 19.9, 20.8), zoom: lerp(1.0, 1.15, seg(t, 18.6, 19.7)) + .2 * ease(seg(t, 19.9, 20.8)), roll: lerp(-2, 2, seg(t, 18.6, 20.8)), sx, sy });
    s += scene + (inv ? `<rect width="1080" height="1920" fill="#ff8a2a" opacity=".55" style="mix-blend-mode:screen"/>` : '');
    s += `<rect width="1080" height="1920" fill="#fff" opacity="${f(.9 * Math.max(0, 1 - Math.abs(t - 19.92) / .05))}"/>`;
  } else {
    // S10 Brahma bows: shoulders and arms sink through the joints, the head lowers, eyes close; the light softens
    grade = 'gradeCold';
    const bw = seg(t, 20.9, 21.9), ch = brahma(t, { tilt: 12 * bw, bow: bw, blink: seg(t, 21.0, 21.3) });
    s += shoot([{ svg: backNoBeam, k: .1 }, { svg: `<g opacity=".6">${M.mid}</g>`, k: .3 }, { svg: `<g transform="translate(0,60)">${ch}</g>`, k: 1 }, { svg: M.front, k: 1.2 }], { x: lerp(640, 500, seg(t, 20.8, 22)), y: lerp(820, 900, seg(t, 20.8, 22)), zoom: 1.32 - .12 * seg(t, 20.8, 22), roll: lerp(2, -2, seg(t, 20.8, 22)) });
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${sceneDefs()}${X.fxDefs(t)}${defsExtra}${Wk.silDefs}<defs><linearGradient id="gld2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7c8"/><stop offset=".55" stop-color="#ffc83a"/><stop offset="1" stop-color="#ff8a1a"/></linearGradient><filter id="ds2" x="-10%" y="-30%" width="120%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#000" flood-opacity=".8"/></filter><linearGradient id="botShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></linearGradient></defs><g filter="url(#${grade})">${s}</g>${X.post(t)}</svg>`;
}
module.exports = { frame };
