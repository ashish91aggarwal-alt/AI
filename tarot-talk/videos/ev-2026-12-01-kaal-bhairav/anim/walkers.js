// Cast silhouettes that walk through their joints: Bhairav (his own model, walking toward camera, weary, eyes on the stuck skull)
// and his dog (front view, a tired trot at his side). Drawn black with an orange rim from the low sun.
const B = require('../bhairav6');
const { f } = require('./fx');
const inner = svg => svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '');
const STEP = 1.25;   // seconds per full stride (two steps), slow and heavy

function bhairavWalkPose(t) {
  const p = B.pose(); p.t = t;
  const ph = t * Math.PI * 2 / STEP, L = Math.max(0, Math.sin(ph)) ** 1.3, R = Math.max(0, -Math.sin(ph)) ** 1.3;
  // the swing leg bends at the knee and the foot lifts and comes toward the camera (lower on screen); the stance leg stays straight
  p.legL = [[494, 1060], [470 - 14 * L, 1300 - 95 * L], [458, 1556 - 130 * L]];
  p.legR = [[592, 1030], [620 + 14 * R, 1286 - 95 * R], [618, 1560 - 130 * R]];
  // burdened: head bowed toward the skull on his left lower palm, held in front of the chest; shoulders sink a little
  p.head = [548 + 6 * Math.sin(ph), 576]; p.tilt = 3 * Math.sin(ph); p.look = -4; p.blink = .45;
  p.lR = [[652, 778], [720, 880], [640, 880]]; p.lRAng = 160;
  const arm = (q, sw) => [q[0], [q[1][0] + sw * 18, q[1][1] + 6 - 10 * sw], [q[2][0] + sw * 30, q[2][1] + 10 - 18 * sw]];
  p.uL = arm(p.uL, Math.sin(ph)); p.uR = arm(p.uR, -Math.sin(ph) * .5); p.lL = arm(p.lL, -Math.sin(ph));
  p.damTw = 6 * Math.sin(ph); p.beadSw = 24 * Math.sin(ph - .8);
  return { p, bob: 14 * Math.abs(Math.cos(ph)) };   // the body rises over the straight stance leg
}
function bhairavWalker(t, x, y, s) {
  const { p, bob } = bhairavWalkPose(t), svg = inner(B.build(p, { noBg: true, noKapala: false }));
  const g = `<g transform="translate(${f(x - 548 * s)},${f(y - 1600 * s - bob * s)}) scale(${s})">${svg}</g>`;
  return `<g filter="url(#silS)">${g}</g><g filter="url(#rimTop)" opacity=".8">${g}</g>`;
}
// dog, front view, trotting: diagonal pairs move together (near-fore with far-hind), head low and swaying with each step
function dogFront(t, x, y, s) {
  const ph = t * Math.PI * 2 / (STEP * .5), a = Math.sin(ph), b = -a;
  const leg = (lx, up, w, len) => { const lift = Math.max(0, up) * 34; return `<path d="M${lx - w / 2},${-len} L${lx + w / 2},${-len} L${lx + w * .4},${-lift - 8} C${lx + w * .5},${-lift} ${lx - w * .5},${-lift} ${lx - w * .4},${-lift - 8} Z"/>`; };
  const hx = 8 * a, hy = -96 + 8 * Math.abs(a);
  let d = '';
  d += leg(-30, b, 16, 70) + leg(30, a, 16, 70);                         // hind legs, behind and wider
  d += `<path d="M-46,-74 C-50,-120 50,-120 46,-74 C40,-60 -40,-60 -46,-74 Z"/>`;   // rump/back seen beyond the chest
  d += `<path d="M${-8 + 10 * b},-80 C${-30 + 14 * b},-66 ${-40 + 14 * b},-52 ${-44 + 16 * b},-40" stroke="#000" stroke-width="9" fill="none" stroke-linecap="round"/>`;   // low tail
  d += `<path d="M-30,-60 C-36,-110 -22,-128 0,-128 C22,-128 36,-110 30,-60 C20,-40 -20,-40 -30,-60 Z"/>`;   // chest
  d += leg(-16, a, 15, 66) + leg(16, b, 15, 66);                          // forelegs, near
  d += `<g transform="translate(${f(hx)},${f(hy - 40)})"><path d="M-26,-6 C-28,-30 28,-30 26,-6 C22,14 10,34 0,40 C-10,34 -22,14 -26,-6 Z"/><path d="M-24,-14 L-30,-52 L-8,-24 Z"/><path d="M24,-14 L30,-52 L8,-24 Z"/></g>`;
  const g = `<g transform="translate(${f(x)},${f(y)}) scale(${s})" fill="#000">${d}</g>`;
  return `<g filter="url(#silS)">${g}</g><g filter="url(#rimTop)" opacity=".7">${g}</g>`;
}
const silDefs = `<defs><filter id="silS"><feComponentTransfer in="SourceAlpha" result="A"><feFuncA type="discrete" tableValues="0 0 1 1"/></feComponentTransfer><feFlood flood-color="#0a0508"/><feComposite in2="A" operator="in"/></filter></defs>`;
module.exports = { bhairavWalker, dogFront, silDefs, STEP };

// a restless leap through the joints: crouch (knees bend), spring (legs extend), tuck in the air (knees up), land and absorb
function bhairavLeap(t, u, x0, x1, gy, s, H = 260) {
  const p = B.pose(); p.t = t;
  const crouch = u < .18 ? Math.sin(Math.PI * u / .18) : u > .78 ? Math.sin(Math.PI * Math.min(1, (u - .78) / .22)) : 0;
  const a = Math.min(1, Math.max(0, (u - .18) / .6)), air = u > .18 && u < .78, tuck = air ? Math.sin(Math.PI * a) : 0;
  const kb = 60 * crouch, tk = 120 * tuck;
  p.legL = [[494, 1060], [430 - kb * .6, 1300 - kb - tk], [462, 1556 - kb * 1.4 - tk * 1.4]];
  p.legR = [[592, 1030], [660 + kb * .6, 1286 - kb - tk], [614, 1560 - kb * 1.4 - tk * 1.4]];
  const up = air ? 1 : crouch * .3;
  p.uL = [p.uL[0], [p.uL[1][0] - 30 * up, p.uL[1][1] - 60 * up], [p.uL[2][0] - 20 * up, p.uL[2][1] - 120 * up]];
  p.uR = [p.uR[0], [p.uR[1][0] + 20 * up, p.uR[1][1] - 40 * up], [p.uR[2][0] + 10 * up, p.uR[2][1] - 60 * up]];
  p.tilt = (x1 > x0 ? 1 : -1) * 8 * tuck; p.damTw = 20 * Math.sin(t * 25); p.beadSw = 50 * Math.sin(t * 25 - 1);
  const e = a < .5 ? 2 * a * a : 1 - Math.pow(-2 * a + 2, 2) / 2;
  const x = x0 + (x1 - x0) * e, y = gy - (air ? H * 4 * a * (1 - a) : 0) + kb * s * .9;
  const svg = inner(B.build(p, { noBg: true, noKapala: false }));
  const g = `<g transform="translate(${f(x - 548 * s)},${f(y - 1600 * s)}) scale(${s})">${svg}</g>`;
  return `<g filter="url(#silS)">${g}</g><g filter="url(#rimTop)" opacity=".85">${g}</g>`;
}
function bhairavSil(t, x, y, s, energy = 0) {
  const { liveBhairav } = require('./live'); const p = B.pose(); p.t = t; p.blink = 0; liveBhairav(p, t, energy);
  const svg = inner(B.build(p, { noBg: true, noKapala: true }));
  const g = `<g transform="translate(${f(x - 548 * s)},${f(y - 1600 * s)}) scale(${s})">${svg}</g>`;
  return { sil: `<g filter="url(#silS)">${g}</g>`, rim: `<g filter="url(#rimTop)">${g}</g>`, eyes: [[x - 29 * s, y - (1600 - 546) * s], [x + 29 * s, y - (1600 - 546) * s]] };
}
module.exports.bhairavLeap = bhairavLeap; module.exports.bhairavSil = bhairavSil;
