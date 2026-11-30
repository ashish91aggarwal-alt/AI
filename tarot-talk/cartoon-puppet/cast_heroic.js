// Gate 2 sheet: heroic cast in the owner's style A (Indian comic ink). 0 = both on a night plate, 1 = Hanuman full, 2 = Shani full.
const HR = require('./heroic');
const DUR = 3;
const BG = `<rect width="1080" height="1920" fill="#1d2440"/><circle cx="540" cy="560" r="420" fill="#2a3360"/><rect y="1745" width="1080" height="175" fill="#0e1124"/>`;
function svg(t) {
  const i = Math.round(t) % 3;
  const body = i === 0 ? `<g transform="translate(300 1745) scale(0.66) translate(-540 -1745)">${HR.hanuman()}</g><g transform="translate(790 1745) scale(0.62) translate(-540 -1745)">${HR.shani()}</g>`
    : i === 1 ? `<g transform="translate(540 1745) scale(1.0) translate(-540 -1745)">${HR.hanuman()}</g>` : `<g transform="translate(540 1745) scale(1.0) translate(-540 -1745)">${HR.shani()}</g>`;
  const label = ['Hanuman ji and Shani dev · style A', 'Hanuman ji', 'Shani dev'][i];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${BG}${body}
  <text x="540" y="1850" font-family="sans-serif" font-weight="700" font-size="50" text-anchor="middle" fill="#fff">${label}</text></svg>`;
}
module.exports = { DUR, svg };
