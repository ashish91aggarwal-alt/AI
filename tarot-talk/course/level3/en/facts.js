// Tables worked out by ../facts_gen.py and drawings from ../draw.js, printed with %data name. Long cells get a capital letter and a full stop.
const RD=f=>JSON.parse(require("fs").readFileSync(__dirname+"/../"+f)),T={...RD("facts.json").T,...RD("consult/facts.json")};
const cell=x=>{const w=x.split(/\s+/).filter(y=>/[A-Za-z]/.test(y)).length;return w>=4&&!/^[+−\d]/.test(x)&&!/[.?!]$/.test(x)?x[0].toUpperCase()+x.slice(1)+".":x;};
module.exports=()=>Object.assign(Object.fromEntries(Object.entries(T).map(([k,r])=>[k,()=>r.map((c,i)=>"| "+c.map(x=>i?cell(x):x).join(" | ")+" |")])),require("../draw.js")());
