// Dumps the answers of the sum drills as JSON, so that check.py can work them out again with the astro engine.  node check.js | python3 check.py
const kit=__dirname+"/../../kit/",fs=require("fs"),lg=JSON.parse(fs.readFileSync(__dirname+"/../en/book.json"));
const SW="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" "),SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" "),P=Object.fromEntries("Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split(" ").map(p=>[p,p]));
const D=require("./drills.js")({P,R:SG,SW,row:a=>a,score:{}},{lang:"en",charts:JSON.parse(fs.readFileSync(__dirname+"/charts.json"))}),out={};
for(const [n,o] of [["fifth",{n:12}],["lordplace",{n:40}],["d7",{n:200}],["putra",{n:40}],["touch",{n:12}],["star",{n:60}],["ceremony",{n:60}]])out[n]=[1,2,3].flatMap(seed=>D[n]({...o,seed}).a.slice(1));
out.man=D.point({n:60,seed:5,who:"man"}).a.slice(1);out.woman=D.point({n:60,seed:5,who:"woman"}).a.slice(1);
console.log(JSON.stringify(out));
