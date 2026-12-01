// Gate 2 options for the scripture-based Shani: A four arms + vulture (Matsya Purana), B two arms + crow, C four arms + crow, D head close-up
const SS = require('./shani_scripture'), HM = require('./hanuman_mature');
const DUR = 4;
const BG = `<rect width="1080" height="1920" fill="#2a2440"/><circle cx="540" cy="560" r="460" fill="#4a3a5a"/><rect y="1745" width="1080" height="175" fill="#0a0d1c"/>`;
const LBL = ['A · Matsya Purana: four arms, vulture', 'B · Two arms, crow (simplest to animate)', 'C · Four arms, crow (popular form)', 'Face close-up'];
function svg(t) {
  const i = Math.round(t) % 4;
  const body = i === 0 ? `<g transform="translate(560 1745) scale(0.92) translate(-540 -1745)">${SS.draw({ vahana: 'vulture' })}</g>`
    : i === 1 ? SS.draw({ arms: 2, vahana: 'crow' })
    : i === 2 ? SS.draw({ vahana: 'crow' })
    : `<g transform="translate(540 760) scale(2.2) translate(-540 -300)">${SS.draw({ arms: 2 })}</g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${SS.DEFS}${HM.DEFS}</defs>${BG}${body}
  <text x="540" y="1850" font-family="sans-serif" font-weight="700" font-size="44" text-anchor="middle" fill="#fff">${LBL[i]}</text></svg>`;
}
module.exports = { DUR, svg };
