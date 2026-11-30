// Gate 2 options sheet for Hanuman ji: 3 looks, each standing next to the approved Shani at the same scale.
const H = require('./char_hanuman'), S = require('./char_shani');
const DUR = 3;
const KEYS = Object.keys(H.LOOKS);
function svg(t) {
  const k = KEYS[Math.round(t) % KEYS.length];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <defs><radialGradient id="shaniHalo"><stop offset="0" stop-color="#ffe9a8"/><stop offset="0.55" stop-color="#e9b934" stop-opacity="0.5"/><stop offset="1" stop-color="#e9b934" stop-opacity="0"/></radialGradient>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1208"/><stop offset="1" stop-color="#6a2a10"/></linearGradient></defs>
  <rect width="1080" height="1920" fill="url(#bg)"/><rect y="1560" width="1080" height="360" fill="#3a170a"/>
  <g transform="translate(300 1560) scale(0.6) translate(-540 -1740)">${H.draw({ look: k })}</g>
  <g transform="translate(850 1560) scale(0.56) translate(-540 -1730)">${S.draw({ standing: true, breath: 0, eyeMood: 'warm', lid: 0.42, lookX: -40 })}</g>
  <text x="540" y="1700" font-family="sans-serif" font-weight="700" font-size="50" text-anchor="middle" fill="#fff">${H.LOOKS[k].label}</text>
  <text x="540" y="1770" font-family="sans-serif" font-size="34" text-anchor="middle" fill="#f3c33a">Hanuman ji with Shani dev (same scale)</text></svg>`;
}
module.exports = { DUR, svg };
