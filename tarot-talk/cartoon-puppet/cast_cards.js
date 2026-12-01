const C = require('./stuck_cards');
module.exports.svg = (t) => { const i = Math.floor(t) % 8;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${C.DEFS}</defs><rect width="1080" height="1920" fill="#20242e"/><g transform="translate(90 600)">${C.card(i, { stamp: 1 })}</g></svg>`; };
