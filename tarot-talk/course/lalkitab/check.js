// node check.js en : lists every "planet in house N" of the text that does not fit the chart drawn last above it, so that a person can look at each one
const fs=require("fs"),L=require("./lk"),d=process.argv[2]||"en",C={...JSON.parse(fs.readFileSync(__dirname+"/../basic/charts.json")),...require("./consult/facts").charts};
const HI=d==="hi"?{Surya:"Sun",Chandra:"Moon",Mangal:"Mars",Budh:"Mercury",Guru:"Jupiter",Shukra:"Venus",Shani:"Saturn",Rahu:"Rahu",Ketu:"Ketu"}:null,P=HI?Object.keys(HI):L.P9;
const names=Object.keys(C).filter(n=>!/^p\d/.test(n)),cap=n=>n[0].toUpperCase()+n.slice(1);
const re=HI?new RegExp(`(${P.join("|")})[^.|?]{0,22}? (?:house )(\\d+)`,"g"):new RegExp(`(${P.join("|")})[^.|?:]{0,28}? in (?:house )?(\\d+)`,"g");
for(const f of fs.readdirSync(__dirname+"/"+d).filter(x=>/^\d+\.txt$/.test(x))){let who=null,year=0;
 fs.readFileSync(`${__dirname}/${d}/${f}`,"utf8").split("\n").forEach((l,i)=>{
  const m=l.match(/^%(?:teva|pair) .*?who=(\w+)/);if(m){who=m[1];const y=l.match(/year=(\d+)|y2=(\d+)/);year=y?+(y[1]||y[2]):0;}
  const nm=names.filter(n=>l.includes(cap(n)));const w=nm.length===1?nm[0]:nm.length?null:who;if(/^(@ch|%teva t=|%in|!rule|\^)/.test(l)||!w)return;
  const T=L.teva(C[w]),Y=year?L.yearly(T,year):null;
  for(const x of l.matchAll(re)){const p=HI?HI[x[1]]:x[1],h=+x[2];if(T[p]!==h&&!(Y&&Y[p]===h))console.log(f,i+1,w,"|",x[0],"| chart:",T[p],Y?"year:"+Y[p]:"");}});}
