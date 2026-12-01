// Cast sheet: three looks for the ordinary person (A man, B woman, C elder), each in two poses (head in hands, looking up).
const P = require('./person');
const W = 1080, H = 1920;
function frame(look, k) {
  return `<rect width="${W}" height="${H}" fill="#1a1d2e"/><circle cx="820" cy="420" r="160" fill="#2c3352"/>` + P.draw(look, { k, smile: k > 0.5 ? 0.3 : 0 });
}
module.exports.svg = (t) => {
  const looks = ['A', 'B', 'C'], i = Math.floor(t) % 6, look = looks[Math.floor(i / 2)], k = i % 2;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${P.DEFS}</defs>${frame(look, k)}</svg>`;
};
