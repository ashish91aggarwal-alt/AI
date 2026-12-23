// Own tables of the karmic course: soul planet order, D60 names and parts, karma star. Used by en/facts.js and hi/facts.js.
const fs=require("fs"),path=require("path");
const D60="Ghora,Rakshasa,Deva,Kubera,Yaksha,Kinnara,Bhrashta,Kulaghna,Garala,Vahni,Maya,Purishaka,Apampati,Marutwan,Kala,Sarpa,Amrita,Indu,Mridu,Komala,Heramba,Brahma,Vishnu,Maheshwara,Deva,Ardra,Kalinasha,Kshitishwara,Kamalakara,Gulika,Mrityu,Kala,Davagni,Ghora,Yama,Kantaka,Sudha,Amrita,Purnachandra,Vishadagdha,Kulanasha,Vamshakshaya,Utpata,Kala,Saumya,Komala,Sheetala,Karaladamshtra,Chandramukhi,Praveena,Kalapavaka,Dandayudha,Nirmala,Saumya,Krura,Atisheetala,Amrita,Payodhi,Bhramana,Chandrarekha".split(",");
const HARD=new Set([1,2,7,8,9,10,11,12,15,16,30,31,32,33,34,35,36,40,41,42,43,44,48,51,52,55,59]);
const LONG={Kulaghna:"Kula ghna"};
module.exports=(lang,X)=>{const W=require(fs.existsSync(__dirname+"/../kit/lang.js")?"../kit/lang":"./lang")[lang],P=W.planets,SG=W.signs,T={};
 const row=a=>"| "+a.join(" | ")+" |",dm=x=>{const d=Math.floor(x+1e-9),m=Math.floor((x-d)*60+1e-6);return `${d}° ${String(m).padStart(2,"0")}′`;};
 T.d60names=()=>[row(X.namesh),...Array.from({length:15},(_,r)=>row([`${r*4+1} ${X.to} ${r*4+4}`,...Array.from({length:4},(_,c)=>{const i=r*4+c;return HARD.has(i+1)?`**${D60[i]}**`:D60[i];})]))];
 for(const dir of ["data","practice"]){const f=path.join(__dirname,dir,"karmic.json");if(!fs.existsSync(f))continue;const K=JSON.parse(fs.readFileSync(f)),C=JSON.parse(fs.readFileSync(path.join(__dirname,dir,"charts.json")));
  for(const k in K){const o=K[k],c=C[k],H=Object.fromEntries(c.planets.map(p=>[p.name,p.house]));
   const deg=p=>dm(o.lon[p]%30),sign=p=>SG[Math.floor(o.lon[p]/30)];
   T["soul_"+k]=()=>[row(X.soulh),...o.karakas.map(([p],i)=>row([i+1,P[p],deg(p)+" "+sign(p),H[p],SG[require("../kit/lang").en.signs.indexOf(c.D9.planets[p][0])]]))];
   T["degrees_"+k]=()=>[row(X.degh),...["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn"].map(p=>row([P[p],sign(p),deg(p)]))];
   T["d60_"+k]=()=>[row(X.d60h),...["Lagna","Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"].map(p=>{const [n,name,s,h]=o.d60[p];return row([p==="Lagna"?X.rising:P[p],deg(p)+" "+sign(p),n,D60[name-1],HARD.has(name)?X.hard:X.soft,SG[require("../kit/lang").en.signs.indexOf(s)],h]);})];
   T["stars_"+k]=()=>[row(X.starh),...["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"].map(p=>row([P[p],sign(p),o.nak[p][0],o.nak[p][1]]))];
  }}
 return T;};
module.exports.NAMES=D60;module.exports.HARD=HARD;
