// Every exact date in the text must be a calculated one: a dasha of a chart, a sign change of a slow planet, or a birthday.
// node src/check_dates.js en   (a list of dates that nothing calculates; dates of examples without a chart are listed too)
const fs=require("fs"),path=require("path"),L=require("../lib.js"),R=path.join(__dirname,".."),dir=process.argv[2]||"en",MON="January February March April May June July August September October November December".split(" ");
const ok=new Map(),add=(d,w)=>ok.set(d,(ok.get(d)||new Set()).add(w)),two=x=>String(x).padStart(2,"0"),today="2026-12-23";add(today,"today");
for(const s of Object.values(L.sky()).flat())s.slice(1).forEach(d=>add(d,"sky"));
for(const f of ["charts.json","practice/charts.json"]){const C=JSON.parse(fs.readFileSync(path.join(R,f)));for(const k in C){const c=C[k];if(!c.mds)continue;const [y,m,d]=L.birth(c);for(let i=0;i<90;i++)add(`${y+i}-${two(m)}-${two(d)}`,k);
 c.mds.forEach((x,i)=>{add(x[1],k);});const G=L.running(c,today);G.S.forEach(s=>{add(s[1],k);add(s[2],k);});(c.ad||[]).forEach(a=>{add(a[1],k);add(a[2],k);});}}
for(const n of fs.readdirSync(path.join(R,dir)).filter(x=>/^\d\d\.txt$/.test(x)))fs.readFileSync(path.join(R,dir,n),"utf8").split("\n").forEach((l,i)=>{for(const m of l.matchAll(/(\d{1,2}) ([A-Z][a-z]+) (20\d\d|19\d\d)/g)){const k=MON.indexOf(m[2]);if(k<0)continue;const d=`${m[3]}-${two(k+1)}-${two(m[1])}`;if(!ok.has(d))console.log(`${n}:${i+1} ${m[0]} | ${l.slice(0,110)}`);}});
