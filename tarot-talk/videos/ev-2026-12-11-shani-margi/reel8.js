// Shani margi reel v8.1 (insight-rules cut, 43 s). Builds on reel.js shots. Guide voice: audio/guide_v8.wav (Sakshi records the final).
// Rules applied: bright cold open with the hook on screen in frame 1 and Shani within 1 s; 43 s; earth-shake on "seedhe";
// CTA sticker from ~18 s; follow card at the end; Anton gold text inside Instagram safe zones.
// Render: DRAW_FPS=24 DUR=43 node ../../cartoon-puppet/render.js reel8.js out/v8.mp4
const R = require('./reel').K;
const { A, T, title, shotS4, shotPause, shotS6a, shotS6b, shotS7, bahi, cellPos, centreTile, GS, CARDS, SS } = R;
const W = 1080, H = 1920, INK = '#14110f';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const easeOut = x => { x = clamp(x); return 1 - (1 - x) ** 3; };
const backOut = x => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const lerp = (a, b, k) => a + (b - a) * k;
const hover = (t, a = 1) => ({ x: a * (6 * Math.sin(t * 0.37) + 3 * Math.sin(t * 0.83 + 1)), y: a * (5 * Math.sin(t * 0.29 + 2) + 2 * Math.sin(t * 0.71)) });

// word times in the guide (faster-whisper small): the cues Sakshi's cue sheet repeats
const WORD = { upaay: 26.54, kadam2: 28.76, shanivaar: 29.94, diya: 32.44, hanuman2: 33.5, mehnatkash: 35.3, dost2: 37.76, interview: 2.78, payment: 4.52, dhandha: 5.48, rishta: 7.10, visa: 8.00, promotion: 8.80, sab: 9.74, saza: 14.86, seedhe: 20.82, kadam: 28.76, hanuman: 33.5, dost: 37.76 }; // Heena take 1 (ElevenLabs), faster-whisper word times after placement
const pill = (x, y, s, size = 40, fill = '#c4121f') => { const w = s.length * size * 0.52 + 60; return `<g transform="translate(${x} ${y})"><rect x="${-w / 2}" y="${-size * 0.85}" width="${w}" height="${size * 1.5}" rx="${size * 0.75}" fill="${fill}" stroke="#000" stroke-width="5"/>${A(0, size * 0.32, s, size, '#fff')}</g>`; };
const punch = (x, y, s, size) => { const w = s.length * size * 0.5 + 70; return `<g transform="translate(${x} ${y}) rotate(-3) skewX(-10)"><rect x="${-w / 2}" y="${-size * 0.95}" width="${w}" height="${size * 1.35}" fill="#c4121f" stroke="#000" stroke-width="6"/>${A(0, size * 0.2, s, size, '#fff')}</g>`; };

// ---------- S1 cold open 0-3.2: bright stuck grid, three stamps slam in a burst, Shani reading his bahi below, hook on screen from frame 1 ----------
const BURST = [0.12, 0.38, 0.64]; // cards 1, 3, 6 take their stamps in the first second
const BURSTC = [1, 3, 6];
function grid(t, stampOf, dim = 0, cid = 'g') {
  let o = centreTile(t, 8, false, 1);
  for (let i = 0; i < 8; i++) { const [gx, gy] = cellPos(i); o += `<g transform="translate(${gx} ${gy}) scale(${GS}) translate(-450 -350)">${CARDS.card(i, { stamp: stampOf(i), short: true, dim, cid })}</g>`; }
  return o;
}
function shotS1(t) {
  const hv = hover(t, 0.8);
  let hit = 0; for (const b of BURST) { const d = t - b - 0.12; if (d >= 0 && d < 0.3) hit = Math.max(hit, Math.exp(-d * 14)); }
  const sh = 12 * hit, push = 1 + 0.035 * ease(t / 3.2);
  let o = `<rect width="${W}" height="${H}" fill="#f4e2bc"/><circle cx="540" cy="900" r="900" fill="#fff6dc" opacity="0.7"/>`;
  for (let k = 0; k < 16; k++) { const a = k / 16 * 6.283 + t * 0.15; o += `<path d="M540 960 L${540 + 1700 * Math.cos(a - 0.05)} ${960 + 1700 * Math.sin(a - 0.05)} L${540 + 1700 * Math.cos(a + 0.05)} ${960 + 1700 * Math.sin(a + 0.05)}Z" fill="#e8c88a" opacity="0.35"/>`; }
  o += `<g transform="translate(${540 + hv.x + sh * Math.sin(t * 93)} ${960 + hv.y + sh * Math.cos(t * 71)}) scale(${push}) translate(-540 -960)">`;
  o += grid(t, (i) => { const b = BURSTC.indexOf(i); return b < 0 ? 1 : clamp((t - BURST[b]) / 0.12); });
  // Shani below the grid: calm, eyes lowered to his open bahi, face in warm gold light; never looking at the lens
  o += `<circle cx="540" cy="1640" r="320" fill="#ffd58a" opacity="0.32"/>`;
  o += `<image href="${R.artURI('shani_2_reading')}" x="${200 + hv.x * 0.5}" y="${1296 + hv.y * 0.5}" width="680" height="1020"/>`; // GPT still: Shani reading his bahi (no character motion; camera only)
  o += '</g>';
  if (hit > 0.05) o += `<rect width="${W}" height="${H}" fill="#fff" opacity="${0.25 * hit}"/>`;
  // hook block, tilted ~3 deg, inside the top safe area, on screen from frame 1
  o += `<g transform="translate(540 400) scale(${1.06 - 0.06 * easeOut(t / 0.5)}) translate(-540 -400) rotate(-3 540 380)">${pill(540, 268, '11 DEC · SHANI MARGI', 36)}${A(540, 385, 'JULY SE KAAM', 104, 'url(#gold)')}${punch(540, 498, 'ATKA HAI?', 88)}</g>`;
  return o;
}

// ---------- S2 3.2-10.0: each card pops out of the grid on its word, takes a fresh stamp, and goes back; the light drains ----------
const POP = [['interview', [0]], ['payment', [1]], ['dhandha', [2]], ['rishta', [3]], ['visa', [4]], ['promotion', [5]], ['sab', [6, 7]]];
function shotS2(t) {
  const hv = hover(t, 0.8), drain = ease((t - 10.5) / 0.8);
  let o = `<rect width="${W}" height="${H}" fill="${drain > 0.5 ? '#1a2030' : '#f4e2bc'}"/><rect width="${W}" height="${H}" fill="#1a2030" opacity="${drain}"/>`;
  const active = []; let hit = 0;
  POP.forEach(([w, ids], k) => { const t0 = WORD[w], t1 = k < POP.length - 1 ? WORD[POP[k + 1][0]] - 0.12 : 10.6; if (t >= t0 - 0.2 && t < t1 + 0.25) active.push([ids, t0, t1]); const d = t - t0 - 0.14; if (d >= 0 && d < 0.3) hit = Math.max(hit, Math.exp(-d * 14)); });
  const busy = new Set(active.flatMap(a => a[0]));
  o += `<g transform="translate(${hv.x + 8 * hit * Math.sin(t * 90)} ${hv.y + 8 * hit * Math.cos(t * 70)})">`;
  o += centreTile(t, 8, false, 1);
  for (let i = 0; i < 8; i++) if (!busy.has(i)) { const [gx, gy] = cellPos(i); o += `<g transform="translate(${gx} ${gy}) scale(${GS}) translate(-450 -350)">${CARDS.card(i, { stamp: 1, short: true, dim: 0.25 + 0.4 * drain, cid: 'g' })}</g>`; }
  for (const [ids, t0, t1] of active) ids.forEach((i, j) => {
    const up = easeOut((t - t0 + 0.2) / 0.2), down = ease((t - t1) / 0.25), k = up * (1 - down);
    const [gx, gy] = cellPos(i), big = ids.length > 1 ? 0.62 : 0.98, bx = 540, by = ids.length > 1 ? 720 + j * 470 : 900;
    const x = lerp(gx, bx, k), y = lerp(gy, by, k), s = lerp(GS, big, k);
    o += `<g transform="translate(${x} ${y}) rotate(${(i % 2 ? 1.5 : -1.5) * k}) scale(${s}) translate(-450 -350)">${CARDS.card(i, { stamp: clamp((t - t0 - 0.02) / 0.12), short: k < 0.5, cid: 'b' + j })}</g>`;
  });
  o += '</g>';
  if (hit > 0.05) o += `<rect width="${W}" height="${H}" fill="#fff" opacity="${0.2 * hit}"/>`;
  o += pill(540, 268, '11 DEC · SHANI MARGI', 34);
  return o;
}

// ---------- S4a turn with an earth-shake on "seedhe" (no RGB split: Shani is on screen) ----------
function shotTurn(t) {
  const T0 = WORD.seedhe - 2.5, u = t - WORD.seedhe; // shotS6a turns at its u = 2.5
  const k = u >= 0 ? Math.exp(-u * 2.2) : 0, sh = 46 * k, roll = 2.2 * k * Math.sin(u * 23);
  const zoom = 1 + 0.1 * clamp(k * 3);
  let o = `<g transform="translate(${540 + sh * Math.sin(t * 61)} ${960 + sh * Math.cos(t * 47)}) rotate(${roll}) scale(${zoom}) translate(-540 -960)">` + shotS6a(t, T0) + '</g>';
  if (u >= 0 && u < 2.2) {
    const [px, py] = R.ARC(0.29 + 0.5 * ease(u / 2.3)), r = 1400 * easeOut(u / 1.2);
    o += `<ellipse cx="${px}" cy="${py}" rx="${r}" ry="${r * 0.6}" fill="none" stroke="#fff2c0" stroke-width="${40 * (1 - clamp(u / 1.2))}" opacity="${0.8 * (1 - clamp(u / 1.2))}"/>`; // dome shockwave
    o += `<rect x="${px - 60 * (1 - clamp(u / 1.6))}" y="${py}" width="${120 * (1 - clamp(u / 1.6))}" height="${H}" fill="#fff6d0" opacity="${0.75 * (1 - clamp(u / 1.6))}"/>`; // light column down from the planet
    for (let c = 0; c < 9; c++) { const a = -0.2 + c / 8 * (Math.PI + 0.4), len = 1300 * easeOut(u / 0.6); let d = `M${px} ${py}`; for (let s = 1; s <= 6; s++) { const q = len * s / 6; d += ` L${px + Math.cos(a) * q + 30 * Math.sin(s * 7 + c)} ${py + Math.sin(a) * q * 0.9 + 30 * Math.cos(s * 5 + c)}`; } o += `<path d="${d}" fill="none" stroke="#ffe7a0" stroke-width="${7 * (1 - clamp(u / 1.8))}" opacity="${0.9 * (1 - clamp(u / 1.8))}"/>`; } // light cracks racing out
    if (u < 0.08 || (u > 0.32 && u < 0.38)) o += `<rect width="${W}" height="${H}" fill="#fff" opacity="0.5"/>`; // lightning flashes
  }
  return o;
}

// ---------- remedies (owner 15:02 IST: "Give remedies. No link.") ----------
function remedyCard(n, l1, l2, k, col, icon = '', note = '', o_sweep = 0) { // pops in with a back-out; Anton title, tradition line, optional safety note
  const s = 0.6 + 0.4 * backOut(k), a = clamp(k * 3);
  let g = `<g opacity="${a}" transform="scale(${s * 0.97} ${s})">`;
  g += `<rect x="-400" y="-150" width="800" height="${note ? 410 : 350}" rx="28" fill="#000" opacity="0.3" transform="translate(10 14)"/><rect x="-400" y="-150" width="800" height="${note ? 410 : 350}" rx="28" fill="#fff6e4" stroke="#000" stroke-width="8"/>`;
  g += `<rect x="-400" y="-150" width="800" height="80" rx="28" fill="${col}"/><rect x="-400" y="-100" width="800" height="30" fill="${col}"/>`;
  g += A(0, -92, `UPAAY ${n}`, 54, '#fff') + A(0, 2, l1, 58, 'url(#gold)') + T(0, 80, l2, l2.length > 26 ? 38 : 46, '#1a1410');
  g += T(0, 142, 'PARAMPARA SE MAANA JAATA HAI', 34, '#6a4a2a');
  if (note) g += `<rect x="-330" y="166" width="660" height="52" rx="10" fill="#fff0e0" stroke="#b3122a" stroke-width="3"/>` + T(0, 204, note, 34, '#9a0f1a');
  const sw = clamp((k - 1) * 0 + (o_sweep || 0)); if (sw > 0 && sw < 1) g += `<clipPath id="rc${n}"><rect x="-400" y="-150" width="800" height="${note ? 410 : 350}" rx="28"/></clipPath><g clip-path="url(#rc${n})"><rect x="${-560 + 1120 * sw}" y="-170" width="130" height="600" fill="#fff" opacity="0.4" transform="skewX(-20)"/></g>`;
  return g + icon + '</g>';
}
const diyaIcon = (t) => `<g transform="translate(320 -10)"><path d="M-44 10 Q0 50 44 10 Z" fill="#b8602a" stroke="#000" stroke-width="4"/><path d="M0 ${-50 - 4 * Math.sin(t * 9)} Q16 -20 0 6 Q-16 -20 0 ${-50 - 4 * Math.sin(t * 9)}Z" fill="#ffb21a" stroke="#c46a12" stroke-width="2"/><circle cx="0" cy="-30" r="${40 + 4 * Math.sin(t * 7)}" fill="#ffd58a" opacity="0.35"/></g>`;
const flagIcon = `<g transform="translate(330 -20)"><line x1="0" y1="-60" x2="0" y2="50" stroke="#5a3a1a" stroke-width="6"/><path d="M0 -60 L60 -40 L0 -18Z" fill="#f08a1a" stroke="#000" stroke-width="3"/></g>`;
const namasteIcon = `<g transform="translate(330 -10)"><path d="M-6 50 L-24 -10 Q-26 -40 -8 -56 L-2 -10Z M6 50 L24 -10 Q26 -40 8 -56 L2 -10Z" fill="#c98a5e" stroke="#000" stroke-width="4"/></g>`;
function shotRemedy1(t) { // 25.2-33.4: he takes the step (follow-up) in warm light; UPAAY 1 and 2 pop on their words
  let o = shotS7(t, WORD.hanuman - 5.6, true);
  const k1 = ease((t - (WORD.upaay - 0.1)) / 0.35) * (1 - ease((t - (WORD.shanivaar - 0.25)) / 0.25));
  const k2 = ease((t - (WORD.shanivaar - 0.1)) / 0.35);
  if (k1 > 0) o += `<g transform="translate(540 560)">${remedyCard(1, 'ATKE KAAM KA', 'EK KADAM UTHAIYE', k1, '#1f7a3a', '', '', (t - WORD.upaay - 0.6) / 0.6)}</g>`;
  if (k2 > 0) o += `<g transform="translate(540 560)">${remedyCard(2, 'SHANIVAAR SHAAM', 'PEEPAL TALE SARSON TEL KA DIYA', k2, '#c46a12', diyaIcon(t), 'DIYA KO AKELA NA CHHODEIN', (t - WORD.shanivaar - 0.6) / 0.6)}</g>`;
  return o;
}
function shotRemedy2(t) { // 33.4-40.5: UPAAY 3 and 4 on a warm sky; sunrise Shani low in frame; planet travels; 7% push; motes; card sweeps; share on "dost"
  const u = t - 33.3, hv = hover(t, 0.8), push = 1 + 0.07 * ease(u / 7.2);
  let o = `<defs>${R.sunrise(1)}</defs><rect width="${W}" height="${H}" fill="url(#sr)"/><g transform="translate(540 1000) scale(${push}) translate(-540 -1000)">`;
  o += `<g transform="translate(${hv.x * 0.4} ${hv.y * 0.4 - 160})">${R.orbit(0.08 + 0.84 * clamp(u / 7.1), 0.14, 1, '', '', t)}</g>`;
  o += `<circle cx="540" cy="1500" r="520" fill="url(#lampG)"/>` + `<image href="${R.artURI('shani_4_sunrise')}" x="${215 + hv.x * 0.6}" y="${1120 + hv.y * 0.6}" width="650" height="975"/>`;
  for (let q = 0; q < 26; q++) { const x = (q * 151 + u * 70) % W, y = 1700 - ((q * 97 + u * 160) % 1500); o += `<circle cx="${x}" cy="${y}" r="${2.5 + (q % 3)}" fill="#fff3c0" opacity="${0.45 + 0.4 * Math.sin(u * 3 + q)}"/>`; }
  const k3 = ease((t - (WORD.hanuman2 - 0.1)) / 0.35), k4 = ease((t - (WORD.mehnatkash - 0.1)) / 0.35) * (1 - ease((t - (WORD.dost2 - 0.25)) / 0.25)); // card 4 makes way for the share button
  o += `<g transform="translate(540 ${542 + hv.y})">${remedyCard(3, 'SHANIVAAR', 'HANUMAN CHALISA PADHIYE', k3, '#c4121f', flagIcon, '', (t - WORD.hanuman2 - 0.6) / 0.6)}</g>`;
  o += `<g transform="translate(540 ${932 + hv.y})">${remedyCard(4, 'KISI MEHNATKASH KO', 'SHUKRIYA KAHIYE', k4, '#2f6bff', namasteIcon, '', (t - WORD.mehnatkash - 0.6) / 0.6)}</g>`;
  const k2 = ease((t - WORD.dost2) / 0.3), pl = 1 + 0.05 * Math.max(0, Math.sin((t - WORD.dost2) * 5.5)) * (t > WORD.dost2 + 0.5 ? 1 : 0);
  o += `<g opacity="${k2}" transform="translate(540 960) scale(${(0.85 + 0.15 * backOut((t - WORD.dost2) / 0.45)) * pl})"><rect x="-370" y="-66" width="740" height="132" rx="30" fill="#2f6bff" stroke="#000" stroke-width="7"/>${A(-24, 26, '1 DOST KO BHEJIYE', 62, '#fff')}<path d="M300 -26 L346 0 L300 26Z" fill="#fff"/></g>`;
  o += '</g>';
  if (u < 0.125) o += `<rect width="${W}" height="${H}" fill="#2a1a10" opacity="${0.5 * (1 - u / 0.125)}"/>`;
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)" opacity="0.4"/>`;
}
function shotFollow(t) { // reason to follow, inside the safe area; planet glides, slow push, FOLLOW pulses, light sweeps
  const u = t - 40.5, hv = hover(t, 0.6), k = backOut(u / 0.45), push = 1 + 0.03 * ease(u / 3.2), pl = 1 + 0.055 * Math.max(0, Math.sin(u * 5.2));
  let o = `<defs>${R.sunrise(1)}</defs><rect width="${W}" height="${H}" fill="url(#sr)"/>`;
  o += `<g transform="translate(540 960) scale(${push}) translate(-540 -960)"><g transform="translate(${hv.x * 0.4} ${hv.y * 0.4 - 60})">${R.orbit(0.2 + 0.5 * clamp(u / 3.2), 0.12, 1, '', '', t)}</g>`;
  o += `<g opacity="${clamp(u / 0.25)}" transform="translate(540 1000) scale(${0.7 + 0.3 * k}) rotate(-3)">`;
  o += A(0, -120, 'HAR GRAH KI CHAAL', 96, 'url(#gold)') + punch(0, 20, 'KA ASAR', 80) + `<g transform="translate(0 162) scale(${pl}) translate(0 -162)">${A(0, 190, 'FOLLOW', 84, '#fff')}</g>` + A(0, 290, 'TAROT TALK BY SAKSHI', 64, 'url(#gold)');
  const sw = (u % 1.2) / 1.2; o += `<linearGradient id="swG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="fwClip"><rect x="-360" y="230" width="720" height="80"/></clipPath><g clip-path="url(#fwClip)"><rect x="${-460 + 920 * sw}" y="220" width="120" height="100" fill="url(#swG)" transform="skewX(-20)"/></g>`;
  o += '</g></g>';
  return o + `<rect width="${W}" height="${H}" fill="url(#vig)" opacity="0.4"/>`;
}
function sticker(t) { // CTA sticker from ~18 s until the CTA card takes over
  const k = ease((t - 18.0) / 0.3) * (1 - ease((t - (WORD.upaay - 0.2)) / 0.2)), bob = 4 * Math.sin(t * 3); // save ask until the remedies start
  if (k <= 0) return '';
  return `<g opacity="${k}" transform="translate(540 ${1420 + bob}) scale(${0.9 + 0.1 * k})"><rect x="-360" y="-44" width="720" height="88" rx="44" fill="#1f7a3a" stroke="#000" stroke-width="5"/>${A(0, 18, '4 UPAAY AAGE · SAVE KARO', 48, '#fff')}</g>`;
}

const SHOTS = [[0, 2.7, shotS1], [2.7, 11.35, shotS2], [11.35, 18.3, (t) => shotS4(t, WORD.saza - 5.3)], [18.3, 18.9, (t) => shotPause(t, 18.3)],
  [18.9, 22.2, shotTurn], [22.2, 26.4, (t) => shotS6b(t, 22.2)], [26.4, 33.3, shotRemedy1], [33.3, 40.5, shotRemedy2], [40.5, 43.5, shotFollow]];
const DUR = +(process.env.DUR || 43.5);
function svg(t) {
  const s = SHOTS.find(([a, b]) => t >= a && t < b) || SHOTS[SHOTS.length - 1];
  const body = s[2](t) + sticker(t);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${R.DEFS}${CARDS.DEFS}</defs>${body}</svg>`;
}
module.exports = { DUR, svg };
