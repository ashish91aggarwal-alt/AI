// The eight "stuck since July" cards for the Shani margi reel: a different hand-drawn actor, attire and setting per card,
// a paper card frame, a label strip and a red rubber stamp. card(i, o) draws one card at (0,0), size 900 x 700.
// o.stamp: 0..1 stamp landing; o.t: seconds for idle motion (breath, blink); o.dim: darken for the pile.
const { actor, DEFS: ADEFS, shade, L, S, cm } = require('./actors');
const E = require('./engine');
const { fill, catmull } = E;
const INK = E.INK;
const W = 900, H = 700, SH = 560; // scene height above the label strip
const FONT = 'Poppins, Montserrat, Arial, sans-serif';
const txt = (x, y, s, size, col, o = '') => `<text x="${x}" y="${y}" font-family="${FONT}" font-weight="700" font-size="${size}" fill="${col}" ${o}>${s}</text>`;
const rect = (x, y, w, h, f, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${extra}/>`;
const inkRect = (x, y, w, h, f, r = 6, sw = 4) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${INK}" stroke-width="${sw}"/>`;
const place = (x, y, s, inner) => `<g transform="translate(${x} ${y}) scale(${s})">${inner}</g>`;

const SKIN = { a: '#c98a5e', b: '#d49a6c', c: '#b97a50', d: '#a86d45', e: '#dca57a' };
const CARDS = [
  { label: 'INTERVIEW DIYA · CALL NAHI AAYA', stamp: 'NO REPLY', scene: (o) => {
      let g = rect(0, 0, W, SH, '#24324e') + rect(560, 60, 250, 230, '#0f1830', `stroke="${INK}" stroke-width="6"`) + `<circle cx="720" cy="130" r="34" fill="#e8e2c4"/>` + rect(683, 60, 6, 230, INK) + rect(560, 172, 250, 6, INK);
      g += rect(80, 90, 120, 160, '#3c4c70', `stroke="${INK}" stroke-width="4"`) + txt(98, 180, 'GOALS', 28, '#c9d3ea');
      g += rect(0, 470, W, 90, '#5a3a22') + rect(0, 470, W, 14, '#7a5232');
      const phone = `<g transform="translate(30 120) rotate(-8)">${inkRect(-62, -110, 124, 210, '#111', 16, 5)}${rect(-52, -96, 104, 178, '#e9edf3')}${rect(-52, -96, 104, 30, '#3d5a80')}${txt(-40, -74, 'HR Team', 15, '#fff')}<rect x="-6" y="-52" width="50" height="30" rx="8" fill="#cfe8c9"/>${txt(0, -32, 'Sir?', 13, '#333')}${txt(-4, -8, 'Seen ✓✓', 13, '#3d7bd8')}</g>`;
      return g + place(450, 330, 0.62, actor({ skin: SKIN.a, hair: 'side', attire: 'shirt', c1: '#e9eef6', tie: '#2f4f8a', moustache: false }, { pose: 'phone', eye: 0.55, worry: 0.9, lookY: 4, look: 4, headRot: 6, prop: phone, t: o.t }));
    } },
  { label: 'PAYMENT PENDING', stamp: 'PENDING', scene: (o) => {
      let g = rect(0, 0, W, SH, '#d8c9a6');
      for (let r = 0; r < 3; r++) { g += rect(560, 70 + r * 120, 300, 10, '#6b4a2a'); for (let k = 0; k < 7; k++) g += rect(570 + k * 40, 70 + r * 120 - 70 - (k % 3) * 8, 30, 70 + (k % 3) * 8, ['#8a2f2f', '#2f5a8a', '#c9a24a', '#3d7a4f'][(k + r) % 4], `stroke="${INK}" stroke-width="3"`); }
      g += rect(60, 70, 150, 110, '#fff', `stroke="${INK}" stroke-width="4"`) + txt(76, 120, 'JULY', 34, '#b3122a') + txt(76, 160, '2026', 26, '#333');
      g += rect(0, 480, W, 80, '#4a2e1a');
      const inv = `<g transform="translate(0 160) rotate(-4)">${inkRect(-120, -80, 240, 170, '#fffdf4', 4, 4)}${txt(-104, -46, 'INVOICE', 26, '#222')}${txt(-104, -8, '₹ 2,40,000', 28, '#222')}${rect(-104, 10, 200, 3, '#999')}${txt(-104, 52, 'DUE: 90 DIN SE', 20, '#b3122a')}</g>`;
      return g + place(450, 330, 0.62, actor({ skin: SKIN.c, hair: 'short', attire: 'nehru', c1: '#efe7d2', c2: '#5a3a5e', moustache: true, age: 'mid', bareForearm: false, sleeve: '#efe7d2' }, { pose: 'hold', pt: [0, 160], eye: 0.8, worry: 0.8, lookY: 6, prop: inv }));
    } },
  { label: 'DHANDHA DHEEMA · ORDERS SLOW', stamp: 'SLOW', scene: (o) => {
      let g = rect(0, 0, W, SH, '#e9c98a');
      for (let r = 0; r < 3; r++) { g += rect(40, 90 + r * 110, 820, 12, '#7a4a22'); for (let k = 0; k < 14; k++) { const x = 60 + k * 58, h = 50 + (k * 7 % 20); g += `<rect x="${x}" y="${90 + r * 110 - h}" width="40" height="${h}" rx="8" fill="${['#c94a2a', '#e3b13a', '#5a8a3a', '#d87a2a'][(k + r) % 4]}" stroke="${INK}" stroke-width="3"/>`; } }
      g += `<g transform="translate(720 40) rotate(4)">${inkRect(-60, -24, 120, 44, '#fff', 4, 3)}${txt(-46, 8, 'OPEN', 26, '#2f7a3a')}</g>`;
      const counter = rect(0, 450, W, 110, '#8a5a2a', `stroke="${INK}" stroke-width="5"`) + rect(0, 450, W, 18, '#a8743a') + `<g transform="translate(200 500)">${inkRect(-50, -30, 100, 70, '#ddd', 6, 3)}${rect(-38, -20, 76, 18, '#9fc39a')}${txt(-30, -5, '0', 16, '#222')}</g>`;
      return g + place(450, 330, 0.62, actor({ skin: SKIN.d, hair: 'elder', grey: true, attire: 'kurta', c1: '#f3efe2', glasses: true, moustache: true, age: 'mid' }, { pose: 'chin', eye: 0.75, worry: 0.7, look: -6, headRot: -6 })) + counter;
    } },
  { label: 'SHAADI KI BAAT RUKI', stamp: 'ON HOLD', scene: (o) => {
      let g = rect(0, 0, W, SH, '#f0d9c4') + rect(0, 420, W, 140, '#c9a27a');
      for (let k = 0; k < 18; k++) g += `<circle cx="${60 + k * 46}" cy="${40 + 22 * Math.sin(k / 17 * Math.PI)}" r="15" fill="${k % 2 ? '#f08a1a' : '#f6c21a'}" stroke="${INK}" stroke-width="2"/>`;
      g += `<path d="M60 40 Q450 ${40 + 60} 840 40" fill="none" stroke="#3a7a2a" stroke-width="4"/>`;
      g += `<g transform="translate(450 190)">${inkRect(-90, -60, 180, 120, '#fff', 4, 4)}${txt(-74, -20, 'DECEMBER', 20, '#b3122a')}${txt(-30, 34, '?', 56, '#222')}<line x1="-70" y1="-50" x2="70" y2="50" stroke="#b3122a" stroke-width="6"/></g>`;
      const man = place(260, 360, 0.56, actor({ skin: SKIN.a, hair: 'short', attire: 'kurta', c1: '#f6e7b8', trim: '#c9902a' }, { pose: 'side', eye: 0.8, worry: 0.7, look: -8, headRot: -8 }));
      const woman = place(640, 370, 0.54, actor({ skin: SKIN.e, female: true, hair: 'long', bindi: true, attire: 'salwar', c1: '#2f7a7a', c2: '#e88aa8', trim: '#e3b13a', sleeve: '#2f7a7a' }, { pose: 'clasp', eye: 0.7, worry: 0.8, look: 8, headRot: 8 }));
      return g + man + woman;
    } },
  { label: 'VISA IN PROCESS', stamp: 'WAITING', scene: (o) => {
      let g = rect(0, 0, W, SH, '#131c33');
      for (let k = 0; k < 12; k++) { const x = 40 + k * 72, h = 120 + (k * 53 % 140); g += rect(x, 330 - h, 56, h, '#1f2c4a'); for (let j = 0; j < h / 30 - 1; j++) g += rect(x + 10, 330 - h + 14 + j * 30, 12, 10, j % 3 ? '#2c3a5c' : '#e8c66a') + rect(x + 32, 330 - h + 14 + j * 30, 12, 10, (j + k) % 4 ? '#2c3a5c' : '#e8c66a'); }
      g += rect(30, 30, 840, 310, 'none', `stroke="${INK}" stroke-width="8"`) + rect(0, 440, W, 120, '#3a3f4a');
      const lap = `<g transform="translate(0 240)">${inkRect(-150, -150, 300, 170, '#2a2e36', 10, 5)}${rect(-136, -138, 272, 146, '#eaf0fa')}${txt(-120, -100, 'VISA STATUS', 22, '#2a4a80')}${inkRect(-120, -84, 240, 44, '#fff4d6', 6, 3)}${txt(-108, -52, 'IN PROCESS ⏳', 24, '#c07a10')}${txt(-120, -12, 'Day 132', 18, '#777')}${inkRect(-180, 20, 360, 22, '#3a3e46', 6, 4)}</g>` +
        `<g transform="translate(220 250) rotate(12)">${inkRect(-40, -54, 80, 108, '#5a1a2a', 6, 3)}${txt(-28, 2, 'PASS', 18, '#e3b13a')}${txt(-28, 24, 'PORT', 18, '#e3b13a')}</g>`;
      return g + place(450, 330, 0.62, actor({ skin: SKIN.b, hair: 'side', attire: 'hoodie', c1: '#4a5a7a', lanyard: '#2f6bff', beard: true, hairC: '#1a120c' }, { pose: 'desk', eye: 0.6, worry: 0.8, lookY: 6, headDrop: 6, prop: lap }));
    } },
  { label: 'PROMOTION · SALARY HIKE NAHI', stamp: 'ON HOLD', scene: (o) => {
      let g = rect(0, 0, W, SH, '#cfd8e0') + rect(0, 0, W, 60, '#b8c4ce');
      for (let k = 0; k < 6; k++) g += rect(20 + k * 150, 90, 120, 200, '#a9b7c4', `stroke="${INK}" stroke-width="3"`);
      g += rect(0, 300, W, 30, '#7a8a9a') + rect(0, 470, W, 90, '#e6e2d8') + `<circle cx="790" cy="400" r="40" fill="#3d7a4f" stroke="${INK}" stroke-width="3"/>` + rect(778, 430, 24, 50, '#7a4a22');
      const letter = `<g transform="translate(0 160) rotate(3)">${inkRect(-120, -86, 240, 176, '#ffffff', 4, 4)}${txt(-104, -50, 'APPRAISAL 2026', 20, '#2a4a80')}${rect(-104, -38, 200, 3, '#bbb')}${txt(-104, 0, 'Increment:', 22, '#222')}${txt(-104, 40, 'ON HOLD', 30, '#b3122a')}</g>`;
      return g + place(450, 330, 0.62, actor({ skin: SKIN.e, female: true, hair: 'bun', bindi: true, attire: 'blazer', c1: '#2a3550', c2: '#f3f3f3', lanyard: '#b3122a', sleeve: '#2a3550' }, { pose: 'hold', pt: [0, 160], eye: 0.75, worry: 0.85, lookY: 6, prop: letter }));
    } },
  { label: 'FLAT POSSESSION DELAYED', stamp: 'DELAYED', scene: (o) => {
      let g = rect(0, 0, W, SH, '#9fc3dc') + rect(0, 380, W, 180, '#b89a6a');
      g += rect(470, 60, 280, 340, '#9a9a9a', `stroke="${INK}" stroke-width="5"`); for (let r = 0; r < 6; r++) for (let k = 0; k < 4; k++) g += rect(490 + k * 66, 80 + r * 54, 44, 34, r < 2 ? '#7a7a7a' : '#3a3a3a');
      g += `<path d="M770 400 L770 30 L600 30" fill="none" stroke="#e3b13a" stroke-width="12"/><path d="M770 30 L860 30" stroke="#e3b13a" stroke-width="12"/><line x1="640" y1="30" x2="640" y2="120" stroke="${INK}" stroke-width="3"/>`;
      for (let k = 0; k < 7; k++) g += `<line x1="${470 + k * 46}" y1="60" x2="${470 + k * 46}" y2="0" stroke="#7a5a2a" stroke-width="5"/>`;
      g += `<g transform="translate(170 250)">${inkRect(-90, -40, 180, 80, '#fff', 4, 3)}${txt(-76, -6, 'POSSESSION', 20, '#222')}${txt(-76, 26, 'DEC 2025', 20, '#b3122a')}<line x1="-80" y1="22" x2="20" y2="14" stroke="#b3122a" stroke-width="5"/></g>`;
      const folder = `<g transform="translate(150 170)">${inkRect(-80, -60, 160, 110, '#e3b13a', 6, 4)}${txt(-66, 0, 'FLAT', 22, '#5a3a0a')}${txt(-66, 28, 'FILE', 22, '#5a3a0a')}</g>`;
      const man = place(320, 380, 0.54, actor({ skin: SKIN.c, hair: 'short', attire: 'shirt', c1: '#9bb8d6', moustache: true }, { pose: 'hold', pt: [150, 170], hw: 82, eye: 0.8, worry: 0.8, look: 10, headRot: 6, prop: folder }));
      const wife = place(560, 395, 0.52, actor({ skin: SKIN.b, female: true, hair: 'long', bindi: true, attire: 'saree', c1: '#c9902a', c2: '#2a6a5a', trim: '#e3b13a', sleeve: '#c9902a' }, { pose: 'clasp', eye: 0.7, worry: 0.9, look: -8, headRot: -6 }));
      return g + wife + man;
    } },
  { label: 'TAAREEKH PE TAAREEKH', stamp: 'ADJOURNED', scene: (o) => {
      let g = rect(0, 0, W, SH, '#e8dcc4') + `<path d="M120 150 L450 40 L780 150Z" fill="#d6c6a6" stroke="${INK}" stroke-width="5"/>` + rect(120, 150, 660, 24, '#c9b896', `stroke="${INK}" stroke-width="4"`) + txt(330, 140, 'NYAYALAYA', 30, '#5a4a2a');
      for (let k = 0; k < 6; k++) g += rect(150 + k * 116, 174, 44, 280, '#f3ead6', `stroke="${INK}" stroke-width="4"`);
      g += rect(0, 454, W, 106, '#b8a888');
      g += `<g transform="translate(800 300)">${inkRect(-70, -60, 140, 120, '#fff', 4, 3)}${txt(-58, -24, 'NEXT DATE', 18, '#222')}${txt(-50, 24, '? ? ?', 34, '#b3122a')}</g>`;
      const file = `<g transform="translate(0 160) rotate(-3)">${inkRect(-110, -70, 220, 150, '#c9a06a', 4, 4)}${rect(-110, -70, 220, 26, '#a8804a')}${txt(-92, 4, 'CASE NO. 1147', 22, '#3a2a10')}${txt(-92, 40, 'Hearing: 14th', 18, '#3a2a10')}</g>`;
      return g + place(450, 330, 0.62, actor({ skin: SKIN.d, hair: 'short', grey: true, attire: 'shirt', c1: '#f2f2ea', moustache: true, age: 'mid', glasses: false }, { pose: 'hold', pt: [0, 160], eye: 0.65, worry: 1, lookY: 4, headRot: -4, prop: file }));
    } },
];

function stamp(text, k) { // rubber stamp landing: scale from 1.6 to 1, opacity in, slight rotation
  if (k <= 0) return '';
  const s = 1 + 0.6 * Math.max(0, 1 - k * 1.4), a = Math.min(1, k * 2.2);
  const w = 40 + text.length * 30;
  return `<g transform="translate(${W - 40 - w / 2} 120) rotate(-12) scale(${s})" opacity="${a}"><rect x="${-w / 2}" y="-44" width="${w}" height="88" rx="10" fill="none" stroke="#c4121f" stroke-width="9"/><rect x="${-w / 2 + 10}" y="-34" width="${w - 20}" height="68" rx="6" fill="none" stroke="#c4121f" stroke-width="3"/>${txt(0, 18, text, 46, '#c4121f', 'text-anchor="middle" letter-spacing="2"')}</g>`;
}
function card(i, o = {}) {
  const c = CARDS[i], id = `cardclip${i}`;
  let g = `<g filter="url(#cardShadow)">${inkRect(0, 0, W, H, '#f6eedb', 22, 6)}</g>`;
  g += `<clipPath id="${id}"><rect x="18" y="18" width="${W - 36}" height="${SH - 18}" rx="12"/></clipPath><g clip-path="url(#${id})">${c.scene(o)}</g>`;
  g += `<rect x="18" y="18" width="${W - 36}" height="${SH - 18}" rx="12" fill="none" stroke="${INK}" stroke-width="5"/>`;
  const fs = c.label.length > 24 ? 40 : 48;
  g += txt(W / 2, SH + 88, c.label, fs, '#1a1410', `text-anchor="middle" letter-spacing="1"`);
  g += stamp(c.stamp, o.stamp ?? 1);
  if (o.dim) g += `<rect width="${W}" height="${H}" rx="22" fill="#000" opacity="${o.dim}"/>`;
  return g;
}
const DEFS = ADEFS + `<filter id="cardShadow" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000" flood-opacity="0.45"/></filter>`;
module.exports = { card, DEFS, CARDS, W, H };
