// Continuous, joint-driven life for the characters (never whole-picture moves):
// breathing through the shoulders, secondary sway at elbows and wrists, head drift and tilt,
// and in 'tandav' energy the damaru is played by a wrist twist, the trishul pumps on the beat, the knee lifts.
const { noise, lerp } = require('./fx');
const add = (q, dx, dy) => [q[0] + dx, q[1] + dy];
const BEAT = 60 / 150;
function liveBhairav(p, t, energy = 0) {
  // smooth, designed arcs only (sines with offset phases = overlapping action); no random noise, so nothing twitches
  const S = (f, ph) => Math.sin(t * Math.PI * 2 * f + ph);
  const br = S(1 / 3.6, 0);
  const arm = (key, ph, a) => { const q = p[key]; p[key] = [add(q[0], 0, -3 * br), add(q[1], a * .5 * S(.18, ph), -4 * br + a * .4 * S(.15, ph + 1)), add(q[2], a * S(.18, ph + .6), -6 * br + a * .7 * S(.15, ph + 1.7))]; };
  const a = 7 + 10 * energy;
  arm('uL', 0, a); arm('uR', 2.1, a * .8); arm('lL', 4.2, a * .8); arm('lR', 1.3, a * .4);
  p.head = add(p.head, 4 * S(.12, .5), 3 * br);
  p.tilt = (p.tilt ?? -4) + 1.6 * S(.1, 1.1);
  if (energy > 0) {
    // tandav choreography on the 150 bpm grid (bar = 4 beats = 1.6 s):
    // damaru played continuously by a 4 Hz wrist twist, the bead cords lag behind and strike the heads;
    // beat 1: trishul thrusts down; beat 3: the sword sweeps out; the head nods on every beat; the knee lifts every second bar
    const bar = BEAT * 4, ph = (t % bar) / BEAT, pulse = (c, w = .22) => Math.exp(-Math.pow((ph - c) / w, 2)) + Math.exp(-Math.pow((ph - c - 4) / w, 2));
    const p1 = pulse(.25), p3 = pulse(2.3, .35), nod = Math.max(0, Math.sin(Math.PI * (ph % 1))) ** 2, sway = S(1 / (bar * 2), 0);
    p.damTw = 24 * S(4, 0) * energy; p.beadSw = 60 * S(4, -1.1) * energy;
    p.uL = [p.uL[0], add(p.uL[1], -14 * energy + 18 * sway * energy, -30 * energy), add(p.uL[2], 40 * sway * energy, -70 * energy)];
    p.uR = [p.uR[0], add(p.uR[1], 0, 22 * p1 * energy), add(p.uR[2], 0, 40 * p1 * energy)]; p.triAng = 3 * p1 * energy;
    p.lL = [p.lL[0], add(p.lL[1], -20 * p3 * energy, -24 * p3 * energy), add(p.lL[2], -50 * p3 * energy, -70 * p3 * energy)]; p.swAng = -28 * p3 * energy;
    const lift = (Math.floor(t / bar) % 2 ? 0 : 1) * Math.sin(Math.PI * Math.min(1, ph / 4)) ** 2 * energy;
    p.legL = [p.legL[0], add(p.legL[1], -40 * lift, -70 * lift), add(p.legL[2], -30 * lift, -130 * lift)];
    p.head = add(p.head, 0, 5 * nod * energy); p.tilt += 3 * sway * energy;
  } else { p.damTw = 3 * S(.2, 0); p.beadSw = 8 * S(.5, 0); }
  return p;
}
function liveBrahma(p, t) {
  const br = Math.sin(t * Math.PI * 2 / 3.6);
  ['uL', 'uR', 'lL', 'lR'].forEach((k, i) => { if (!p[k]) return; p[k] = p[k].map((q, j) => j === 0 ? add(q, 0, -2 * br) : add(q, 5 * j * Math.sin(t * .9 + i * 1.7 + j), 4 * j * Math.sin(t * .8 + i * 2.3 + j) - 3 * br)); });
  p.tilt = (p.tilt ?? 0) + 1.5 * Math.sin(t * .7);
  const bl = (t % 3.7) / 3.7; if (!p.blink) p.blink = bl > .96 ? Math.sin((bl - .96) / .04 * Math.PI) : 0;
  return p;
}
// natural periodic blink for Bhairav
const blinkAt = t => { const u = (t % 4.3) / 4.3; return u > .965 ? Math.sin((u - .965) / .035 * Math.PI) : 0; };
module.exports = { liveBhairav, liveBrahma, blinkAt, BEAT };
