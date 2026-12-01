const SS = require('./shani_scripture'), HM = require('./hanuman_mature');
const DUR = 3;
function svg(t) { const i = Math.round(t) % 3;
  const body = SS.drawSeated(i === 0 ? { lid: 1 } : i === 1 ? { lid: 1, chains: 1 } : { lid: 0.32, k: 1 });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${SS.DEFS}</defs><rect width="1080" height="1920" fill="#2a2440"/><rect y="1390" width="1080" height="530" fill="#14121e"/><g transform="translate(0 200)">${body}</g></svg>`; }
module.exports = { DUR, svg };
