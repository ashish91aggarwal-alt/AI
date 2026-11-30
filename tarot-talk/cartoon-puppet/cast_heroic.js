// Gate 2 options: heroic (non-chibi) Shani + Hanuman in 3 render styles, one style per sheet.
const HR = require('./heroic');
const DUR = 3, STYLES = [['ink', 'A · Indian comic ink'], ['flat', 'B · Silkscreen poster (no outlines)'], ['rim', 'C · Cinematic rim light']];
function svg(t) {
  const [st, label] = STYLES[Math.round(t) % 3];
  const bg = st === 'rim' ? `<rect width="1080" height="1920" fill="#2a0f08"/><circle cx="900" cy="520" r="420" fill="#ff8a2a" opacity="0.55"/><circle cx="900" cy="520" r="250" fill="#ffd27a" opacity="0.7"/>`
    : st === 'flat' ? `<rect width="1080" height="1920" fill="#f3d9a4"/><rect y="0" width="1080" height="380" fill="#e99a4b"/><rect y="380" width="1080" height="260" fill="#f0b968"/><circle cx="540" cy="520" r="300" fill="#f7e3b4"/>`
    : `<rect width="1080" height="1920" fill="#1d2440"/><rect y="1600" width="1080" height="320" fill="#141a30"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${bg}
  <rect y="1745" width="1080" height="175" fill="${st === 'flat' ? '#b8743a' : '#0c0a10'}"/>
  <g transform="translate(300 1745) scale(0.62) translate(-540 -1745)">${HR.render('hanuman', st, { lookX: 7, armR: { S: [723, 610], E: [790, 790], W: [690, 900], fist: 1 } })}</g>
  <g transform="translate(790 1745) scale(0.6) translate(-540 -1745)">${HR.render('shani', st, { lookX: -7 })}</g>
  <text x="540" y="1830" font-family="sans-serif" font-weight="700" font-size="50" text-anchor="middle" fill="#fff" stroke="#000" stroke-width="1.5">${label}</text>
  <text x="540" y="1890" font-family="sans-serif" font-size="32" text-anchor="middle" fill="#f3c33a">Hanuman ji and Shani dev, heroic proportions</text></svg>`;
}
module.exports = { DUR, svg };
