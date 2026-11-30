// Hanuman ji mature design: 0 = full figure, 1 = beside heroic Shani, 2 = head close-up
const HM = require('./hanuman_mature'), HR = require('./heroic');
const DUR = 3;
const BG = `<rect width="1080" height="1920" fill="#1d2440"/><circle cx="540" cy="560" r="440" fill="#2a3360"/><rect y="1745" width="1080" height="175" fill="#0e1124"/>`;
function svg(t) {
  const i = Math.round(t) % 3;
  const body = i === 0 ? HM.draw()
    : i === 1 ? `<g transform="translate(320 1745) scale(0.64) translate(-540 -1745)">${HM.draw()}</g><g transform="translate(800 1745) scale(0.6) translate(-540 -1745)">${HR.shani()}</g>`
    : `<g transform="translate(540 700) scale(2.1) translate(-540 -300)">${HM.draw()}</g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${HM.DEFS}</defs>${BG}${body}</svg>`;
}
module.exports = { DUR, svg };
