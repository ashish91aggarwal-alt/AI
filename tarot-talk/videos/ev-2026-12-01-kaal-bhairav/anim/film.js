// whole reel: part 1 (0-22 s) then part 2 (22-59.5 s)
const A = require('./film1'), Bp = require('./film2');
module.exports = { frame: t => (t < 22 ? A : Bp).frame(t) };
