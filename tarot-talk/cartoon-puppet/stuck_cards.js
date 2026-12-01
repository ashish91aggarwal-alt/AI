// The eight "stuck since July" cards for the Shani margi reel: a different hand-drawn actor, attire and setting per card,
// a paper card frame, a label strip and a red rubber stamp. card(i, o) draws one card at (0,0), size 900 x 700.
// v2 (owner 12:20 IST + art review): detailed backgrounds that tell the story at a glance, stamps always readable
// (cream paper patch behind, placed on a calm area, own angle per card), actors 15% bigger.
// o.stamp: 0..1 stamp landing; o.dim: darken for the pile.
const { actor, DEFS: ADEFS } = require('./actors');
const E = require('./engine');
const INK = E.INK;
const W = 900, H = 700, SH = 560;
const FONT = 'Poppins, Montserrat, Arial, sans-serif';
const txt = (x, y, s, size, col, o = '') => `<text x="${x}" y="${y}" font-family="${FONT}" font-weight="700" font-size="${size}" fill="${col}" ${o}>${s}</text>`;
const rect = (x, y, w, h, f, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${extra}/>`;
const box = (x, y, w, h, f, r = 6, sw = 4) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${INK}" stroke-width="${sw}"/>`;
const place = (x, y, s, inner) => `<g transform="translate(${x} ${y}) scale(${s})">${inner}</g>`;
const hatch = (x, y, w, h, col, gap = 14, op = 0.25) => { let g = `<g opacity="${op}" stroke="${col}" stroke-width="2">`; for (let k = 0; k < w + h; k += gap) { const x0 = x + Math.min(k, w), y0 = y + Math.max(0, k - w), x1 = x + Math.max(0, k - h), y1 = y + Math.min(k, h); g += `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}"/>`; } return g + '</g>'; };
const lamp = (x, y, r, col = '#ffd98a', op = 0.35) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${col}" opacity="${op}"/>`;
const clock = (x, y, r, hh, mm) => { const a = (hh % 12 + mm / 60) / 12 * 2 * Math.PI, b = mm / 60 * 2 * Math.PI; return `<circle cx="${x}" cy="${y}" r="${r}" fill="#f6f1e4" stroke="${INK}" stroke-width="4"/>` + [0, 3, 6, 9].map(k => `<circle cx="${x + Math.sin(k / 12 * 2 * Math.PI) * r * 0.78}" cy="${y - Math.cos(k / 12 * 2 * Math.PI) * r * 0.78}" r="2.6" fill="${INK}"/>`).join('') + `<line x1="${x}" y1="${y}" x2="${x + Math.sin(a) * r * 0.5}" y2="${y - Math.cos(a) * r * 0.5}" stroke="${INK}" stroke-width="4"/><line x1="${x}" y1="${y}" x2="${x + Math.sin(b) * r * 0.75}" y2="${y - Math.cos(b) * r * 0.75}" stroke="${INK}" stroke-width="3"/>`; };
const mood = (o, b) => o && o.up ? { ...b, eye: 1, worry: 0, smile: 0.95, lookY: -2, look: 0, headRot: b.headRot ? b.headRot * 0.3 : 0, headDrop: -6 } : b; // after 11 Dec: eyes open, brows relaxed, a real smile, head up
const SHORT = ['CALL NAHI AAYA', 'PAYMENT PENDING', 'ORDERS SLOW', 'SHAADI RUKI', 'VISA WAITING', 'HIKE NAHI', 'FLAT DELAYED', 'TAAREEKH PE TAAREEKH'];
const UP = ['FOLLOW-UP BHEJA', 'REMINDER BHEJA', 'NAYA OFFER LAGAYA', 'PARIVAAR SE BAAT', 'DOCS UPDATE KIYE', 'MANAGER SE BAAT', 'BUILDER SE MILE', 'TAYYARI POORI'];
const SKIN = { a: '#c98a5e', b: '#d49a6c', c: '#b97a50', d: '#a86d45', e: '#dca57a' };
const AS = 0.72, AY = 318; // actor scale and shoulder line in the card

const CARDS = [
  { label: 'INTERVIEW DIYA · CALL NAHI AAYA', stamp: 'NO REPLY', sp: [200, 230, -9], scene: (o) => { // late night at home after the interview
      let g = rect(0, 0, W, SH, o && o.up ? '#6f9cc4' : '#2a3654') + hatch(0, 0, W, SH, o && o.up ? '#5a86ae' : '#1a2238', 18, 0.35) + lamp(140, 330, 210, '#ffcf7a', 0.16);
      g += rect(600, 50, 240, 200, o && o.up ? '#bfe3ff' : '#0d152b', `stroke="${INK}" stroke-width="6"`) + `<circle cx="770" cy="105" r="24" fill="${o && o.up ? '#ffd23a' : '#e8e2c4'}"/>` + rect(717, 50, 6, 200, INK) + rect(600, 148, 240, 6, INK);
      for (let k = 0; k < 5; k++) g += `<circle cx="${630 + k * 40}" cy="${80 + (k * 37 % 50)}" r="2" fill="#fff"/>`;
      g += clock(290, 70, 34, o && o.up ? 9 : 1, o && o.up ? 15 : 40) + txt(248, 130, o && o.up ? '9:15 AM' : '1:40 AM', 16, '#e9eef8');
      g += `<g transform="translate(50 50)">${box(0, 0, 150, 100, '#f3ead2', 3, 4)}${txt(16, 36, 'B.TECH', 24, '#2a3a5a')}${rect(16, 48, 118, 3, '#999')}${txt(16, 80, 'DEGREE', 18, '#7a5a2a')}</g>`;
      g += `<g transform="translate(740 290)"><path d="M0 -10 L-44 24 L44 24Z" fill="none" stroke="${INK}" stroke-width="4"/>${box(-54, 24, 108, 150, '#2a3550', 10, 4)}<path d="M-20 24 L0 90 L20 24" fill="#e9eef6" stroke="${INK}" stroke-width="3"/><path d="M-20 24 L-6 70 L-30 40Z M20 24 L6 70 L30 40Z" fill="#3a4a6a" stroke="${INK}" stroke-width="2.5"/><circle cx="0" cy="120" r="5" fill="#8aa0c8"/><circle cx="0" cy="146" r="5" fill="#8aa0c8"/></g>`;
      g += rect(0, 476, W, 84, '#5a3a22') + rect(0, 476, W, 14, '#7a5232');
      g += `<g transform="translate(150 500) rotate(-4)">${box(-70, -26, 140, 40, '#fbf8ef', 2, 3)}${rect(-60, -18, 22, 24, '#9bb3d8')}${[0, 1, 2].map(k => rect(-30, -16 + k * 9, 86, 4, '#999')).join('')}</g>`;
      const phone = `<g transform="translate(70 130) rotate(-10)">${box(-74, -126, 148, 244, '#111', 18, 5)}${rect(-64, -112, 128, 212, '#e9edf3')}${rect(-64, -112, 128, 38, '#3d5a80')}${txt(-52, -86, 'HR · Infotech', 16, '#fff')}<rect x="-58" y="-62" width="116" height="36" rx="8" fill="#cfe8c9" stroke="#8aaa86"/>${txt(-50, -38, 'Sir, any update?', 14, '#222')}${o && o.up ? `<rect x="-58" y="-16" width="116" height="40" rx="8" fill="#d6f0d0"/>${txt(-50, 2, 'Portfolio link', 13, '#222')}${txt(-6, 18, 'Sent ✓✓', 16, '#2f6bd8')}` : txt(-10, -4, 'Seen ✓✓', 20, '#2f6bd8')}</g>`;
      return g + place(450, AY, AS, actor({ skin: SKIN.a, hair: 'side', attire: 'shirt', c1: '#eef2f8', tie: '#2f4f8a', longSleeve: true }, mood(o, { pose: 'phone', eye: 0.6, worry: 1, lookY: 5, look: 3, headRot: 7, headDrop: 6, prop: phone })));
    } },
  { label: 'PAYMENT PENDING', stamp: 'PENDING', sp: [170, 330, -8], scene: (o) => { // trader's office: red bahi-khata ledgers, unpaid invoice
      let g = rect(0, 0, W, SH, '#dccba4') + hatch(0, 0, W, SH, '#b8a37a', 22, 0.3);
      g += `<g transform="translate(450 38)">${box(-96, 0, 192, 44, '#b3122a', 4, 3)}${txt(-74, 32, 'SHUBH LABH', 24, '#f6d26a')}</g>`;
      for (let r = 0; r < 3; r++) { g += rect(610, 150 + r * 104, 270, 12, '#6b4a2a', `stroke="${INK}" stroke-width="2"`); for (let k = 0; k < 7; k++) g += box(620 + k * 37, 150 + r * 104 - 76, 29, 76, k % 3 ? '#a8182a' : '#c94a2a', 3, 3) + rect(625 + k * 37, 150 + r * 104 - 58, 18, 4, '#f6d26a'); }
      g += `<g transform="translate(60 60)">${box(0, 0, 210, 170, '#fff', 3, 4)}${rect(0, 0, 210, 40, '#b3122a')}${txt(46, 30, o && o.up ? 'DEC 2026' : 'JULY 2026', 22, '#fff')}`;
      for (let r = 0; r < 4; r++) for (let k = 0; k < 6; k++) { const red = (r * 6 + k) % 4 === 1; g += `<circle cx="${24 + k * 32}" cy="${64 + r * 28}" r="9" fill="none" stroke="${red ? '#c4121f' : '#ccc'}" stroke-width="${red ? 3 : 1.5}"/>`; }
      g += `</g>` + rect(0, 486, W, 74, '#4a2e1a') + rect(0, 486, W, 12, '#6a4428');
      g += `<g transform="translate(780 466) rotate(-8)">${box(-30, -50, 60, 100, '#222', 10, 3)}${rect(-24, -42, 48, 80, '#2f8a4a')}<circle cx="0" cy="-14" r="12" fill="#fff"/><path d="M-12 16 q12 -12 24 0" stroke="#fff" stroke-width="4" fill="none"/><circle cx="30" cy="-58" r="16" fill="#c4121f" stroke="${INK}" stroke-width="2"/>${txt(24, -51, '9', 18, '#fff')}</g>`;
      const inv = `<g transform="translate(0 200) rotate(-3)">${box(-110, -84, 220, 170, '#fffdf4', 4, 4)}${txt(-94, -50, 'INVOICE #318', 20, '#222')}${txt(-74, -12, '₹ 2,40,000', 28, '#222')}${rect(-94, 2, 188, 3, '#999')}${o && o.up ? txt(-94, 40, 'REMINDER SENT ✓', 20, '#1f8a3a') : txt(-94, 40, 'DUE: 90 DIN SE', 20, '#b3122a')}</g>`;
      return g + place(450, AY, AS, actor({ skin: SKIN.c, hair: 'short', attire: 'nehru', c1: '#efe7d2', c2: '#5a3a5e', moustache: true, age: 'mid', sleeve: '#efe7d2', longSleeve: true }, mood(o, { pose: 'hold', pt: [0, 200], hw: 110, eye: 0.85, worry: 1, lookY: 4, prop: inv })));
    } },
  { label: 'DHANDHA DHEEMA · ORDERS SLOW', stamp: 'SLOW', sp: [170, 506, -6], scene: (o) => { // kirana full of stock, empty street outside, zero on the calculator
      let g = rect(0, 0, W, SH, '#e9c98a');
      for (let r = 0; r < 3; r++) { g += rect(30, 110 + r * 106, 520, 12, '#7a4a22', `stroke="${INK}" stroke-width="2"`); for (let k = 0; k < 9; k++) { const x = 44 + k * 56, h = 54 + (k * 7 % 20); g += `<rect x="${x}" y="${110 + r * 106 - h}" width="42" height="${h}" rx="9" fill="${['#c94a2a', '#e3b13a', '#5a8a3a', '#d87a2a'][(k + r) % 4]}" stroke="${INK}" stroke-width="3"/>` + rect(x + 6, 110 + r * 106 - h + 14, 30, 10, '#fff8e6'); } }
      g += rect(580, 40, 300, 410, '#9fc3dc', `stroke="${INK}" stroke-width="6"`) + rect(580, 330, 300, 120, '#b8b0a0') + rect(620, 200, 70, 130, '#8a7a6a', `stroke="${INK}" stroke-width="3"`) + rect(740, 170, 110, 160, '#a89a8a', `stroke="${INK}" stroke-width="3"`);
      for (let k = 0; k < 4; k++) g += rect(752 + (k % 2) * 50, 186 + Math.floor(k / 2) * 50, 34, 30, '#cfe0ea');
      g += `<path d="M580 40 Q730 96 880 40" fill="none" stroke="#3a7a2a" stroke-width="3"/>` + [0, 1, 2, 3, 4, 5].map(k => `<circle cx="${600 + k * 52}" cy="${56 + 12 * Math.sin(k / 5 * Math.PI)}" r="9" fill="#f6c21a" stroke="${INK}" stroke-width="2"/>`).join('');
      g += `<g transform="translate(730 120) rotate(-5)">${box(-62, -26, 124, 48, '#fff', 4, 3)}${o && o.up ? txt(-54, 8, 'NEW OFFER', 22, '#c4121f') : txt(-46, 8, 'OPEN', 28, '#2f7a3a')}</g>`;
      const counter = rect(0, 440, W, 120, '#8a5a2a', `stroke="${INK}" stroke-width="5"`) + rect(0, 440, W, 18, '#a8743a') + hatch(0, 458, W, 102, '#5a3a1a', 16, 0.3) +
        `<g transform="translate(760 476)">${box(-56, -34, 112, 74, '#ddd', 8, 3)}${box(-44, -24, 88, 22, '#9fc39a', 3, 2)}${txt(14, -7, '0', 18, '#222')}</g>` + `<g transform="translate(600 476) rotate(6)">${box(-66, -28, 132, 56, '#b3122a', 3, 3)}${box(-58, -22, 116, 44, '#fbf3de', 2, 2)}${[0, 1, 2, 3].map(k => rect(-52, -14 + k * 10, 104, 2, '#c9b89a')).join('')}${rect(-20, -22, 2, 44, '#c4121f')}</g>`;
      return g + place(330, AY, AS, actor({ skin: SKIN.d, hair: 'short', grey: true, attire: 'kurta', c1: '#f3efe2', glasses: true, moustache: true, age: 'mid', longSleeve: true }, mood(o, { pose: 'chin', eye: 0.7, worry: 0.9, look: 8, headRot: -5 }))) + counter;
    } },
  { label: 'SHAADI KI BAAT RUKI', stamp: 'ON HOLD', sp: [450, 80, -5], scene: (o) => { // living room: marigold toran, unsent wedding cards, kundli
      let g = rect(0, 0, W, SH, '#f0d9c4') + hatch(0, 0, W, SH, '#d8b89a', 26, 0.3) + rect(0, 420, W, 140, '#b8865a');
      for (let k = 0; k < 18; k++) g += `<circle cx="${40 + k * 48}" cy="${160 + 26 * Math.sin(k / 17 * Math.PI)}" r="15" fill="${k % 2 ? '#f08a1a' : '#f6c21a'}" stroke="${INK}" stroke-width="2"/>`;
      g += `<path d="M40 160 Q450 224 860 160" fill="none" stroke="#3a7a2a" stroke-width="4"/>`;
      g += `<g transform="translate(120 300)">${box(-80, -64, 160, 116, '#c9a06a', 4, 4)}${rect(-68, -52, 136, 92, '#cfe0ea')}${rect(-68, 10, 136, 30, '#b8a07a')}${[-40, -12, 16, 42].map((x, k) => `<circle cx="${x}" cy="${-16 + (k % 2) * 6}" r="10" fill="#a86d45"/><rect x="${x - 12}" y="${-6 + (k % 2) * 6}" width="24" height="30" rx="8" fill="${['#c94a2a', '#2f6b8a', '#e3b13a', '#5a8a3a'][k]}"/>`).join('')}</g>`;
      g += `<g transform="translate(780 300)">${box(-60, -54, 120, 104, '#fff', 3, 3)}${rect(-60, -54, 120, 28, '#b3122a')}${txt(-48, -33, 'MUHURAT', 16, '#fff')}${o && o.up ? txt(-52, 26, 'BAAT SHURU', 20, '#1f8a3a') : txt(-12, 30, '?', 44, '#222')}</g>`;
      g += `<g transform="translate(450 500)">${box(-96, -22, 192, 58, '#b3122a', 6, 4)}${txt(-80, 16, 'SHAADI CARDS', 18, '#f6d26a')}</g>` + `<g transform="translate(800 500) rotate(-8)">${box(-40, -40, 80, 80, '#fff8e6', 3, 3)}<path d="M-32 -32 L32 32 M32 -32 L-32 32 M0 -32 L32 0 L0 32 L-32 0Z" fill="none" stroke="#b3122a" stroke-width="2.5"/></g>`;
      const man = place(340, 330, 0.62, actor({ skin: SKIN.a, hair: 'short', attire: 'kurta', c1: '#f6e7b8', trim: '#c9902a', longSleeve: true }, mood(o, { pose: 'side', eye: 0.75, worry: 0.9, look: 7, headRot: 4 })));
      const woman = place(570, 340, 0.6, actor({ skin: SKIN.e, female: true, hair: 'braid', bindi: true, attire: 'salwar', c1: '#2f7a7a', c2: '#e88aa8', trim: '#e3b13a', sleeve: '#2f7a7a' }, mood(o, { pose: 'clasp', eye: 0.7, worry: 1, look: -7, headRot: -4 })));
      return g + man + woman;
    } },
  { label: 'VISA IN PROCESS', stamp: 'WAITING', sp: [176, 430, -6], scene: (o) => { // IT professional at night: laptop status, passport in hand, flight poster
      let g = rect(0, 0, W, SH, '#141d34');
      for (let k = 0; k < 9; k++) { const x = 330 + k * 62, h = 110 + (k * 53 % 130); g += rect(x, 300 - h, 50, h, '#1f2c4a'); for (let j = 0; j < h / 28 - 1; j++) g += rect(x + 8, 300 - h + 12 + j * 28, 12, 10, (j + k) % 3 ? '#2c3a5c' : '#e8c66a') + rect(x + 28, 300 - h + 12 + j * 28, 12, 10, (j + k) % 4 ? '#2c3a5c' : '#e8c66a'); }
      g += rect(320, 30, 560, 280, 'none', `stroke="${INK}" stroke-width="8"`);
      g += `<g transform="translate(150 140) rotate(-3)">${box(-110, -90, 220, 180, '#f3ead2', 4, 4)}${rect(-110, -90, 220, 70, '#2f6bff')}<path d="M-60 -50 L40 -66 L60 -60 L-50 -40Z" fill="#fff"/>${txt(-90, 20, 'DREAM JOB', 22, '#1a3a7a')}${txt(-90, 56, 'ABROAD ✈', 22, '#1a3a7a')}</g>`;
      g += `<g transform="translate(50 250)">${box(0, 0, 76, 64, '#f6e36a', 2, 2)}${txt(10, 40, 'VFS', 20, '#333')}</g><g transform="translate(150 262) rotate(6)">${box(0, 0, 76, 64, '#9fe3c4', 2, 2)}${txt(8, 40, 'DOCS', 18, '#333')}</g>`;
      g += rect(0, 440, W, 120, '#3a3f4a') + `<g transform="translate(820 470)">${box(-26, -44, 52, 60, '#f6f1e4', 6, 3)}${rect(-20, -38, 40, 10, '#5a2a1a')}<path d="M-10 -60 q8 -10 0 -20 M8 -60 q8 -10 0 -20" stroke="#bbb" stroke-width="3" fill="none"/></g>`;
      const lap = `<g transform="translate(-20 256)">${box(-150, -150, 300, 170, '#2a2e36', 10, 5)}${rect(-136, -138, 272, 146, '#eaf0fa')}${txt(-120, -104, 'VISA STATUS', 20, '#2a4a80')}${box(-120, -90, 240, 44, '#fff4d6', 6, 3)}${o && o.up ? txt(-108, -60, 'DOCS UPLOADED ✓', 22, '#1f8a3a') + txt(-120, -18, 'Next: biometrics', 16, '#555') : txt(-108, -60, 'IN PROCESS ⏳', 24, '#c07a10') + txt(-120, -18, 'Day 132 · 0 updates', 16, '#777')}${box(-180, 20, 360, 22, '#3a3e46', 6, 4)}</g>`;
      const pass = `<g transform="translate(236 216) rotate(10)">${box(-44, -60, 88, 120, '#5a1a2a', 6, 4)}<circle cx="0" cy="-10" r="20" fill="none" stroke="#e3b13a" stroke-width="3"/>${rect(-26, 26, 52, 4, '#e3b13a')}</g>`;
      return g + place(520, AY, AS, actor({ skin: SKIN.b, hair: 'side', attire: 'hoodie', c1: '#4a5a7a', lanyard: '#2f6bff', beard: true, hairC: '#1a120c', longSleeve: true }, mood(o, { pose: 'deskHold', pt: [180, 210], eye: 0.6, worry: 1, lookY: 5, look: 4, headDrop: 6, prop: lap + pass })));
    } },
  { label: 'PROMOTION · SALARY HIKE NAHI', stamp: 'ON HOLD', sp: [180, 110, -7], scene: (o) => { // open office: cubicle partitions, HR portal on the monitor, sticky notes
      let g = rect(0, 0, W, SH, '#d7dee6') + rect(0, 0, W, 50, '#b8c4ce');
      for (let k = 0; k < 7; k++) g += rect(20 + k * 130, 10, 90, 22, '#f6f8fa');
      g += rect(0, 220, W, 170, '#8a9bb0', `stroke="${INK}" stroke-width="4"`) + hatch(0, 220, W, 170, '#6a7b90', 12, 0.35);
      for (let k = 0; k < 5; k++) g += box(40 + k * 34, 250 + (k % 2) * 30, 28, 28, ['#f6e36a', '#f6a6c4', '#9fe3c4'][k % 3], 2, 1.5);
      g += `<g transform="translate(760 300)">${box(-110, -90, 220, 150, '#222', 8, 5)}${rect(-98, -78, 196, 124, '#eaf0fa')}${txt(-86, -48, 'HR PORTAL', 18, '#2a4a80')}${txt(-86, -12, 'Appraisal 2026', 16, '#333')}${o && o.up ? box(-86, 2, 172, 30, '#e0ffe6', 4, 2) + txt(-78, 24, 'Meet: Mon 10 AM', 16, '#1f8a3a') : box(-86, 2, 172, 30, '#ffe0e0', 4, 2) + txt(-78, 24, 'Status: ON HOLD', 16, '#b3122a')}${rect(-16, 60, 32, 30, '#444')}</g>`;
      g += rect(0, 470, W, 90, '#e6e2d8', `stroke="${INK}" stroke-width="4"`) + `<g transform="translate(150 500)">${box(-70, -14, 140, 22, '#333', 4, 2)}</g>` + `<g transform="translate(80 470)"><circle cx="0" cy="-30" r="26" fill="#3d7a4f" stroke="${INK}" stroke-width="3"/>${box(-16, -10, 32, 30, '#b8743a', 3, 3)}</g>`;
      const letter = `<g transform="translate(0 200) rotate(3)">${box(-110, -86, 220, 172, '#ffffff', 4, 4)}${txt(-94, -52, 'APPRAISAL 2026', 18, '#2a4a80')}${rect(-94, -40, 188, 3, '#bbb')}${o && o.up ? txt(-94, 0, 'My wins 2026:', 20, '#222') + txt(-94, 42, 'READY ✓', 30, '#1f8a3a') : txt(-94, 0, 'Increment:', 22, '#222') + txt(-94, 42, 'ON HOLD', 30, '#b3122a')}</g>`;
      return g + place(420, AY, AS, actor({ skin: SKIN.e, female: true, hair: 'bun', bindi: true, attire: 'blazer', c1: '#2a3550', c2: '#f3f3f3', lanyard: '#b3122a', sleeve: '#2a3550', longSleeve: true }, mood(o, { pose: 'hold', pt: [0, 200], hw: 110, eye: 0.75, worry: 1, lookY: 4, prop: letter })));
    } },
  { label: 'FLAT POSSESSION DELAYED', stamp: 'DELAYED', sp: [700, 474, -5], scene: (o) => { // half-built tower, crane, builder's hoarding with the missed date
      let g = rect(0, 0, W, SH, '#a7c8df') + rect(0, 390, W, 170, '#b89a6a') + hatch(0, 390, W, 170, '#8a6a3a', 18, 0.3);
      g += rect(500, 110, 250, 300, '#a0a0a0', `stroke="${INK}" stroke-width="5"`); for (let r = 0; r < 6; r++) for (let k = 0; k < 4; k++) g += rect(516 + k * 60, 126 + r * 46, 40, 28, r < 2 ? '#7a7a7a' : '#3a3a3a');
      for (let k = 0; k < 7; k++) g += `<line x1="${500 + k * 41}" y1="110" x2="${500 + k * 41}" y2="66" stroke="#7a5a2a" stroke-width="5"/>`;
      g += `<path d="M800 410 L800 80 L630 80 M800 80 L866 80" fill="none" stroke="#e3b13a" stroke-width="12"/><line x1="670" y1="80" x2="670" y2="170" stroke="${INK}" stroke-width="3"/>${box(656, 170, 28, 20, '#7a7a7a', 2, 2)}<path d="M800 80 L760 40 L800 40Z" fill="#e3b13a" stroke="${INK}" stroke-width="2"/>`;
      g += `<g transform="translate(200 110)">${box(-160, -70, 320, 140, '#fff', 4, 4)}${rect(-160, -70, 320, 36, '#1a5a8a')}${txt(-144, -44, 'SKYLINE HEIGHTS', 20, '#fff')}${o && o.up ? txt(-144, -6, 'Buyers meet:', 18, '#222') + txt(-144, 40, 'SITE VISIT ✓', 26, '#1f8a3a') : txt(-144, -6, 'Possession:', 18, '#222') + txt(-144, 40, 'DEC 2025', 26, '#222') + `<line x1="-148" y1="30" x2="-10" y2="20" stroke="#c4121f" stroke-width="6"/>` + txt(4, 40, '2027?', 26, '#c4121f')}</g>`;
            const folder = `<g transform="translate(0 200)">${box(-84, -60, 168, 116, '#e3b13a', 6, 4)}${txt(-48, 6, 'FLAT', 34, '#5a3a0a')}<path d="M30 -30 L56 -30 L56 -50 L43 -62 L30 -50Z" fill="#fff" stroke="${INK}" stroke-width="2"/></g>`;
      const man = place(320, 330, 0.62, actor({ skin: SKIN.c, hair: 'short', attire: 'shirt', c1: '#9bb8d6', moustache: true, longSleeve: true }, mood(o, { pose: 'hold', pt: [0, 200], hw: 98, eye: 0.8, worry: 0.9, look: 8, headRot: 5, prop: folder })));
      const wife = place(600, 345, 0.6, actor({ skin: SKIN.b, female: true, hair: 'bun', bindi: true, attire: 'saree', c1: '#c9902a', c2: '#2a6a5a', trim: '#e3b13a', sleeve: '#c9902a' }, mood(o, { pose: 'clasp', eye: 0.7, worry: 1, look: -8, headRot: -5 })));
      return g + wife + man;
    } },
  { label: 'TAAREEKH PE TAAREEKH', stamp: 'ADJOURNED', sp: [200, 190, -6], scene: (o) => { // Indian district court: red-brick colonial block with arches, lawyers' tables under umbrellas, black coats and white bands
      let g = rect(0, 0, W, SH, '#f1dcb4') + rect(0, 40, W, 360, '#a8452a', `stroke="${INK}" stroke-width="5"`) + hatch(0, 40, W, 360, '#7a2a1a', 10, 0.35);
      g += rect(0, 40, W, 34, '#e9dcc0', `stroke="${INK}" stroke-width="4"`) + txt(500, 66, 'ZILA NYAYALAYA', 22, '#7a2a1a');
      for (let k = 0; k < 7; k++) { const x = 30 + k * 124; g += `<path d="M${x} 330 L${x} 160 Q${x + 40} 108 ${x + 80} 160 L${x + 80} 330Z" fill="#3a2418" stroke="#e9dcc0" stroke-width="8"/>`; }
      g += rect(0, 330, W, 70, '#e9dcc0', `stroke="${INK}" stroke-width="4"`) + rect(0, 400, W, 160, '#c9b08a') + [0, 1, 2].map(k => rect(0, 400 + k * 40, W, 4, '#a8906a')).join('');
      const lawyer = (x, y, sk) => `<g transform="translate(${x} ${y})"><path d="M-30 -10 L30 -10 L36 80 L-36 80Z" fill="#141414" stroke="${INK}" stroke-width="3"/><circle cx="0" cy="-34" r="20" fill="${sk}" stroke="${INK}" stroke-width="3"/><path d="M-20 -44 Q0 -64 20 -44 L20 -38 L-20 -38Z" fill="#1a120c"/><circle cx="-7" cy="-34" r="2.4" fill="${INK}"/><circle cx="7" cy="-34" r="2.4" fill="${INK}"/><path d="M-8 -22 L8 -22" stroke="${INK}" stroke-width="2"/><path d="M-12 -10 L0 22 L12 -10Z" fill="#fff"/><rect x="-9" y="-6" width="7" height="22" fill="#fff" stroke="${INK}" stroke-width="1.5"/><rect x="2" y="-6" width="7" height="22" fill="#fff" stroke="${INK}" stroke-width="1.5"/></g>`;
      const table = (x, y, c) => `<g transform="translate(${x} ${y})"><path d="M-90 -110 Q0 -170 90 -110Z" fill="${c}" stroke="${INK}" stroke-width="4"/><line x1="0" y1="-140" x2="0" y2="0" stroke="${INK}" stroke-width="4"/>${box(-70, 0, 140, 16, '#7a4a22', 2, 3)}<line x1="-60" y1="16" x2="-60" y2="70" stroke="${INK}" stroke-width="4"/><line x1="60" y1="16" x2="60" y2="70" stroke="${INK}" stroke-width="4"/>${box(-40, -18, 60, 18, '#f3ead2', 2, 2)}</g>`;
      g += table(110, 420, '#2f6b8a') + lawyer(40, 420, '#b97a50') + table(800, 430, '#c94a2a') + lawyer(860, 430, '#a86d45');
      g += `<g transform="translate(250 336)">${box(-84, -64, 168, 128, '#1e2a1e', 4, 4)}${txt(-70, -34, 'CAUSE LIST', 17, '#f3ead6')}${[0, 1, 2].map(k => rect(-70, -18 + k * 20, 140, 6, '#8aa08a')).join('')}${txt(-70, 54, o && o.up ? 'NEXT: 18 DEC' : 'NEXT: ???', 19, '#ffcf4a')}</g>`;
      const file = `<g transform="translate(0 200) rotate(-3)">${box(-104, -72, 208, 150, '#c9a06a', 4, 4)}${rect(-104, -72, 208, 26, '#a8804a')}${txt(0, 4, 'CASE 1147', 22, '#3a2a10', 'text-anchor="middle"')}${txt(0, 40, o && o.up ? 'Papers ready ✓' : 'Hearing #14', 18, o && o.up ? '#1f6a2a' : '#3a2a10', 'text-anchor="middle"')}</g>`;
      return g + place(560, AY, AS, actor({ skin: SKIN.d, hair: 'short', grey: true, attire: 'shirt', c1: '#f2f2ea', moustache: true, age: 'mid', longSleeve: true }, mood(o, { pose: 'hold', pt: [0, 200], hw: 104, eye: 0.65, worry: 1, lookY: 4, headRot: -4, prop: file })));
    } },
];

function stamp(text, k, [x, y, r]) { // rubber stamp landing on a cream paper patch so it always reads
  if (k <= 0) return '';
  const s = 1 + 0.6 * Math.max(0, 1 - k * 1.4), a = Math.min(1, k * 2.2), w = 50 + text.length * 31;
  return `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})" opacity="${a}"><rect x="${-w / 2 - 8}" y="-54" width="${w + 16}" height="108" rx="12" fill="#fff6e4" opacity="0.93" stroke="#000" stroke-opacity="0.25" stroke-width="2"/><rect x="${-w / 2}" y="-46" width="${w}" height="92" rx="10" fill="none" stroke="#c4121f" stroke-width="10"/><rect x="${-w / 2 + 11}" y="-35" width="${w - 22}" height="70" rx="6" fill="none" stroke="#c4121f" stroke-width="3"/>${txt(0, 18, text, 48, '#c4121f', 'text-anchor="middle" letter-spacing="2"')}</g>`;
}
function stampUp(k, [x, y, r]) { // after 11 Dec: a green CHAL PADA stamp in the same calm spot
  if (k <= 0) return '';
  const s = 1 + 0.6 * Math.max(0, 1 - k * 1.4), a = Math.min(1, k * 2.2), w = 50 + 10 * 31;
  return `<g transform="translate(${x} ${y}) rotate(${-r}) scale(${s})" opacity="${a}"><rect x="${-w / 2 - 8}" y="-54" width="${w + 16}" height="108" rx="12" fill="#f2fff2" opacity="0.95"/><rect x="${-w / 2}" y="-46" width="${w}" height="92" rx="10" fill="none" stroke="#1f8a3a" stroke-width="10"/>${txt(0, 18, 'PHIR SHURU', 50, '#1f8a3a', 'text-anchor="middle" letter-spacing="2"')}</g>`;
}
function card(i, o = {}) {
  const c = CARDS[i], id = `cardclip${i}${o.up ? 'u' : ''}${o.short ? 's' : ''}${o.cid || ''}`;
  let g = `<g filter="url(#cardShadow)">${box(0, 0, W, H, '#f6eedb', 22, 6)}</g>`;
  g += `<clipPath id="${id}"><rect x="18" y="18" width="${W - 36}" height="${SH - 18}" rx="12"/></clipPath><g clip-path="url(#${id})">${c.scene(o)}</g>`;
  g += `<rect x="18" y="18" width="${W - 36}" height="${SH - 18}" rx="12" fill="none" stroke="${INK}" stroke-width="5"/>`;
  const label = o.up ? UP[i] : o.short ? SHORT[i] : c.label;
  const fs = o.short || o.up ? (label.length > 16 ? 62 : 74) : (label.length > 24 ? 40 : 48);
  if (o.up) g += `<rect x="18" y="${SH + 6}" width="${W - 36}" height="${H - SH - 24}" rx="14" fill="#1f7a3a"/>`;
  g += txt(W / 2, SH + (o.short || o.up ? 96 : 88), label, fs, o.up ? '#ffffff' : '#1a1410', `text-anchor="middle" letter-spacing="1"`);
  if (o.up) { g += `<rect x="18" y="18" width="${W - 36}" height="${SH - 18}" rx="12" fill="#ffd27a" opacity="0.16"/>`; g += stampUp(o.stamp ?? 1, c.sp); }
  else g += stamp(c.stamp, o.stamp ?? 1, c.sp);
  if (o.dim) g += `<rect width="${W}" height="${H}" rx="22" fill="#000" opacity="${o.dim}"/>`;
  return g;
}
const DEFS = ADEFS + `<filter id="cardShadow" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000" flood-opacity="0.45"/></filter>`;
module.exports = { card, DEFS, CARDS, W, H };
