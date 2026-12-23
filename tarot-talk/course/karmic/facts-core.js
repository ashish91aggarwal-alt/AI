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
  }
  const gf=path.join(__dirname,dir,"gochar.json");if(!fs.existsSync(gf))continue; // the client cases: dashas and transits of the day of the reading
  const G=JSON.parse(fs.readFileSync(gf)),EN=require("../kit/lang").en.signs,MON="January February March April May June July August September October November December".split(" "),day=x=>{const [y,m,d]=x.split("-");return `${+d} ${MON[m-1]} ${y}`;},sg=x=>SG[EN.indexOf(x)],SLOW=["Saturn","Jupiter","Rahu","Ketu"];
  for(const k in G.people){const o=G.people[k],b=JSON.parse(fs.readFileSync(path.join(__dirname,dir,"people.json")))[k],age=x=>{const [y,m,d]=x.split("-").map(Number),a=y-b[0]-(m<b[1]||m===b[1]&&d<b[2]?1:0);return a<0?0:a;},now=x=>x[1]<=G.today&&G.today<x[2];
   const list=(L,h)=>[row(h),...L.map(x=>{const c=[P[x[0]],day(x[1]),day(x[2]),x[1]<b.slice(0,3).map(n=>String(n).padStart(2,"0")).join("-")?X.birth:age(x[1])];return row(now(x)?c.map(v=>`**${v}**`):c);})];
   T["maha_"+k]=()=>list(o.mds.filter(x=>age(x[1])<90),X.mahah);
   T["antar_"+k]=()=>list(o.ads,X.antarh);
   T["gochar_"+k]=()=>[row(X.gocharh),...SLOW.map(p=>row([P[p],sg(G.sky[p][0]),o.today[p][0],o.today[p][1]]))];
   T["moves_"+k]=()=>[row(X.movesh),...o.next.filter(x=>x[2]<"2028-07"&&x[0]!=="Ketu").map(x=>row([day(x[2]),P[x[0]],sg(x[1]),x[3],x[4]]))];
   T["west_"+k]=()=>{const l=K[k].lon,H=Object.fromEntries(C[k].planets.map(p=>[p.name,p.house])),abs=x=>{const d=Math.floor(x+1e-9),m=Math.floor((x-d)*60+1e-6);return `${d}° ${String(m).padStart(2,"0")}′`;};return [row(X.westh),...["Lagna","Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"].map(p=>row([p==="Lagna"?X.rising:P[p],abs((l[p]+o.aya)%360),abs(l[p]),dm(l[p]%30)+" "+SG[Math.floor(l[p]/30)],p==="Lagna"?1:H[p]]))];};
  }}
 return T;};
module.exports.NAMES=D60;module.exports.HARD=HARD;
