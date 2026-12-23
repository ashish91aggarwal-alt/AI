// Page parts of the nakshatra course: %star 4 (picture and fact table of a nakshatra), %padas 4 (its four padas on the band of signs), %icon, %tarawheel, %gandanta, %balance.
// en/comps.js and hi/comps.js load this file with their language.
const fs=require("fs"),S=JSON.parse(fs.readFileSync(__dirname+"/stars.json"));
const G="#f3e3a4",NIGHT="#1b1750",f1=x=>x.toFixed(1);
const line=(d,w=5)=>`<path d="${d}" fill="none" stroke="${G}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`,fill=(d,o=.22)=>`<path d="${d}" fill="${G}" fill-opacity="${o}" stroke="${G}" stroke-width="4.5" stroke-linejoin="round"/>`,dot=(x,y,r=4,o=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${G}" fill-opacity="${o}"/>`,ring=(x,y,r,w=5)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${G}" stroke-width="${w}"/>`;
const petals=(cx,cy,n,r,a=360,b=0)=>Array.from({length:n},(_,i)=>`<g transform="rotate(${b+(i-(n-1)/2)*(a/n)} ${cx} ${cy})">${fill(`M${cx} ${cy}q-${r*.32} -${r*.55} 0 -${r}q${r*.32} ${r*.45} 0 ${r}`)}</g>`).join("");
// every drawing sits in a field from -60 to 60
const ICON=[
 fill("M-8 -46L2 -32C22 -28 30 -6 34 14C38 30 24 34 18 24C10 14 0 14 -4 10C-8 26 2 34 4 46L-36 46C-40 10 -34 -18 -18 -34Z")+dot(8,-12,3.5)+line("M-24 -22C-34 -8 -36 10 -34 26",3),
 fill("M0 44C-44 20 -48 -34 -20 -40C-8 -42 0 -32 0 -26C0 -32 8 -42 20 -40C48 -34 44 20 0 44Z")+dot(0,-2,11,.9),
 fill("M0 -48C26 -20 32 0 26 20C22 38 8 46 0 46C-8 46 -22 38 -26 20C-28 6 -18 0 -14 -12C-8 -4 -6 0 -4 4C4 -10 6 -28 0 -48Z")+line("M0 40C-10 32 -8 20 0 12C8 20 10 32 0 40",3.5),
 line("M-46 -18L30 -18L40 6L-40 6Z")+ring(-18,24,17)+dot(-18,24,3)+ring(24,24,17)+dot(24,24,3)+line("M-34 -18Q-8 -48 20 -18M38 0L56 -8",4),
 fill("M0 46C-12 40 -18 14 -20 -4L20 -4C18 14 12 40 0 46Z")+line("M-14 -6C-22 -24 -44 -22 -42 -46M-28 -24C-22 -34 -22 -40 -24 -48M14 -6C22 -24 44 -22 42 -46M28 -24C22 -34 22 -40 24 -48",4)+dot(-8,8,3)+dot(8,8,3)+line("M-20 -2L-38 4M20 -2L38 4",4),
 fill("M0 -48C22 -14 32 4 32 18A32 32 0 0 1 -32 18C-32 4 -22 -14 0 -48Z")+line("M-14 20A16 16 0 0 0 0 34",4),
 line("M-14 -10L-14 40Q0 50 14 40L14 -10Z")+line("M-8 -12L-16 -46M0 -12L0 -50M8 -12L16 -46",4)+line("M-22 -40L-17 -48L-10 -42M-6 -43L0 -52L6 -43M10 -42L17 -48L22 -40M-14 4L14 4M-14 26L14 26",3.5),
 fill("M-44 -22C-40 20 -20 26 0 26C20 26 40 20 44 -22Z")+line("M-24 24L-26 40M-8 28L-9 44M9 28L10 44M25 24L27 40",6)+dot(-26,52,2.5)+dot(10,54,2.5),
 line("M4 2C-4 -4 -14 6 -6 14C6 24 24 10 20 -6C14 -28 -24 -26 -32 0C-40 30 -8 46 18 38C40 30 48 6 42 -16C38 -30 30 -40 22 -44",7)+dot(19,-46,7),
 line("M-24 -44L-24 44M24 -44L24 44M-24 10L24 10M-24 28L24 28M-34 44L-14 44M14 44L34 44")+fill("M-24 -34Q0 -54 24 -34L24 -2L-24 -2Z")+dot(0,-22,5),
 line("M-44 -26L-44 40M44 -10L44 40M-44 12L44 12")+fill("M-44 -2L44 -2L44 14L-44 14Z")+fill("M-40 -16L-14 -16L-14 -2L-40 -2Z")+dot(20,-34,4)+dot(32,-44,3),
 line("M-44 -10L-44 40M44 -28L44 40M-44 12L44 12")+fill("M-44 -2L44 -2L44 14L-44 14Z")+line("M-30 40L-30 16M30 40L30 16",4)+ring(-8,-28,8,4)+ring(6,-28,8,4),
 fill("M-18 46L-22 14C-42 -4 -38 -12 -32 -12C-28 -12 -22 -4 -18 0L-18 -36C-18 -44 -8 -44 -8 -36L-7 -10L-6 -44C-6 -52 5 -52 5 -44L5 -10L8 -40C9 -47 18 -46 18 -38L16 -6L20 -26C22 -33 30 -31 29 -24C26 6 28 24 18 46Z"),
 fill("M0 -40L32 -14L0 44L-32 -14Z")+line("M-32 -14L32 -14M-14 -14L0 -40L14 -14L0 44Z",3.5)+line("M40 -40L40 -28M34 -34L46 -34M-42 26L-42 36M-47 31L-37 31",3.5),
 line("M-6 46C-6 20 -2 0 18 -20")+fill("M16 -18C14 -42 32 -48 48 -44C46 -26 36 -14 16 -18Z")+fill("M-2 12C-18 10 -28 -2 -28 -16C-12 -18 0 -6 -2 12Z")+line("M-50 -34Q-34 -44 -20 -34M-54 -22Q-44 -28 -36 -22M-26 46L18 46",3.5),
 line("M-38 46L-38 -6A38 38 0 0 1 38 -6L38 46M-22 46L-22 -4A22 22 0 0 1 22 -4L22 46M-48 46L48 46")+dot(0,-34,4)+dot(-22,-26,3.5)+dot(22,-26,3.5)+dot(-31,8,3)+dot(31,8,3)+dot(-31,28,3)+dot(31,28,3),
 petals(0,34,5,62,150)+line("M-44 42Q0 56 44 42",4),
 line("M0 -48C10 -48 12 -36 0 -34",4)+ring(0,4,32)+ring(0,4,20,3.5)+dot(0,4,6)+dot(-20,44,4)+dot(0,48,5)+dot(20,44,4),
 line("M0 -46L0 -20M-16 -44L-4 -20M16 -44L4 -20",4)+fill("M-12 -20L12 -20L12 -6L-12 -6Z")+line("M-8 -6C-14 14 -34 18 -40 42M-3 -6C-6 16 -14 26 -16 48M3 -6C6 16 10 28 10 50M8 -6C16 14 34 18 40 40",5),
 fill("M0 40L-46 -14A62 62 0 0 1 46 -14Z")+line("M0 40L-26 -32M0 40L0 -38M0 40L26 -32",3.5)+line("M0 40L0 54",7),
 fill("M-38 36C2 38 34 10 36 -44C46 0 24 48 -38 48Z")+line("M-46 30L-34 54",6),
 line("M-20 14C-34 -20 -18 -48 8 -46C34 -44 40 -14 24 6C14 20 16 40 -2 44C-14 46 -18 36 -16 30")+line("M-6 6C-16 -14 -8 -30 6 -30C20 -30 22 -12 12 -4C6 2 2 6 6 16",4),
 fill("M-38 -34L38 -34L6 0L38 34L-38 34L-6 0Z")+line("M-6 0Q0 -8 6 0Q0 8 -6 0",4)+line("M8 0Q30 6 36 14",3)+dot(39,17,5),
 ring(0,0,40,6)+[...Array(12).keys()].map(i=>dot(f1(52*Math.cos(i*Math.PI/6)),f1(52*Math.sin(i*Math.PI/6)),2.6,.8)).join(""),
 line("M-40 -4L40 -20M-40 -4L-40 40M-24 -8L-24 44M40 -20L40 8",6)+line("M-40 -4L-24 -8",6)+line("M0 -50L-8 -34L4 -36L-4 -22",4),
 line("M-40 -20L40 -4M40 -4L40 40M24 -8L24 44M-40 -20L-40 8",6)+line("M-50 52Q-37 44 -25 52T0 52T25 52T50 52",3.5),
 fill("M-46 0C-24 -34 14 -30 30 0C14 30 -24 34 -46 0Z")+fill("M28 0L50 -22L46 0L50 22Z")+dot(-26,-5,4)+line("M-8 -16Q0 0 -8 16M6 -14Q13 0 6 14",3),
];
const sky=i=>{let r=i*97+13;const n=()=>{r=(r*1103515245+12345)%2147483648;return r/2147483648;};return Array.from({length:22},()=>{const a=n()*6.283,d=70+n()*20;return `<circle cx="${f1(d*Math.cos(a))}" cy="${f1(d*Math.sin(a))}" r="${f1(.6+n()*1.5)}" fill="#fff" fill-opacity="${f1(.4+n()*.6)}"/>`;}).join("");};
const icon=(i,w)=>`<svg viewBox="-100 -100 200 200" width="${w}" height="${w}"><circle r="97" fill="${NIGHT}" stroke="#7f7fa8" stroke-width="4"/>${sky(i)}<g transform="scale(1.08)">${ICON[i]}</g></svg>`;
module.exports=lang=>(K,M,W)=>{const hi=lang==="hi",t=(e,h)=>hi?h:e,P=M.P,R=M.R,L=hi?1:0,cap=s=>s[0].toUpperCase()+s.slice(1);
 const KIND={Fixed:"Fixed",Movable:"Movable",Fierce:"Fierce",Mixed:"Mixed",Light:"Light",Gentle:"Gentle",Sharp:"Sharp"},FACE={Upward:"Upward",Downward:"Downward",Level:"Level"};
 const dm=m=>`${Math.floor(m/60)}°${String(m%60).padStart(2,"0")}′`,span=i=>{const a=i*800,b=a+800,s=Math.floor(a/1800),e=Math.floor((b-1)/1800);return `${R[s]} ${dm(a-s*1800)} ${t("to","se")} ${s===e?"":R[e]+" "}${dm(b-e*1800)}`;};
 const PCOL=["#dfe3fb","#cfd5f7","#bfc6f2","#aeb6ec"];
 return {
  icon:a=>`<div class="kc">${icon(+a-1,150)}</div>`,
  icons:()=>`<div class="nkgrid">${S.nak.map((n,i)=>`<div>${icon(i,86)}<b>${i+1}. ${n}</b><small>${cap(S.symbol[i][L])}</small></div>`).join("")}</div>`,
  star:a=>{const i=+a-1,F=[[t("Place in the signs","Signs mein jagah"),span(i)],[t("Star lord","Star lord"),P[S.lord[i%9]]],[t("Deity","Deity"),cap(S.deity[i][L])],["Symbol",cap(S.symbol[i][L])],[t("Power","Power"),cap(S.power[i][L])],[t("Kind of star","Star ka type"),KIND[S.kind[i]]],[t("Direction of the face","Face ki direction"),FACE[S.face[i]]],["Gana",S.gana[i]],["Yoni",S.yoni[i]],["Nadi",S.nadi[i]],[t("Stars in the group","Group mein stars"),S.count[i]],[t("Bright star","Bright star"),S.bright[i]]];
   return `<div class="nkhead"><div>${icon(i,190)}</div><div class="nkf">${F.map(([a,b])=>`<div><small>${a}</small><b>${b}</b></div>`).join("")}</div></div>`;},
  // four padas on the band of the birth signs, with the Navamsha sign under each
  padas:a=>{const i=+a-1,w=680,x=q=>10+q*w/4,st=i*800;let s=`<svg viewBox="0 0 700 118" width="700" height="118">`;
   for(let q=0;q<4;q++){const sg=Math.floor((st+q*200)/1800),nv=(i*4+q)%12;s+=`<rect x="${x(q)}" y="34" width="${w/4}" height="48" fill="${PCOL[q]}" stroke="#3d3490" stroke-width="1.6"/><text x="${x(q)+w/8}" y="54" text-anchor="middle" font-size="16" font-weight="700" fill="#15113d">Pada ${q+1}</text><text x="${x(q)+w/8}" y="73" text-anchor="middle" font-size="13.5" fill="#15113d">${dm(st+q*200-sg*1800)}</text><text x="${x(q)+w/8}" y="104" text-anchor="middle" font-size="14" fill="#3d3490">${R[nv]}</text>`;}
   // signs above
   let q=0;while(q<4){const sg=Math.floor((st+q*200)/1800);let e=q;while(e<4&&Math.floor((st+e*200)/1800)===sg)e++;s+=`<rect x="${x(q)}" y="4" width="${(e-q)*w/4}" height="26" fill="${sg%2?"#3d3490":"#5b52b0"}"/><text x="${x(q)+(e-q)*w/8}" y="22" text-anchor="middle" font-size="14.5" font-weight="700" fill="#fff">${R[sg]}</text>`;q=e;}
   return `<div class="kc">${s}</svg></div>`;},
  // %tarawheel 14 : the nine taras counted from a birth nakshatra
  tarawheel:a=>{const j=+a-1,N=S.nak,TN=["Birth","Wealth","Trouble","Comfort","Obstacle","Success","Harm","Friend","Best friend"],bad=[2,4,6],r0=112,r1=232;let s=`<svg viewBox="-300 -262 600 524" width="600" height="524">`;
   for(let k=0;k<27;k++){const a0=(-90+k*360/27)*Math.PI/180,a1=(-90+(k+1)*360/27)*Math.PI/180,m=(a0+a1)/2,p=(r,z)=>`${f1(r*Math.cos(z))} ${f1(r*Math.sin(z))}`,c=k%9===0?"#f6eec2":bad.includes(k%9)?"#f3cfc6":"#d5ebd3",d=m*180/Math.PI,fl=((d%360)+360)%360>90&&((d%360)+360)%360<270;
    s+=`<path d="M${p(r0,a0)}L${p(r1,a0)}A${r1} ${r1} 0 0 1 ${p(r1,a1)}L${p(r0,a1)}A${r0} ${r0} 0 0 0 ${p(r0,a0)}" fill="${c}" stroke="#3d3490" stroke-width="${k%9===0?1:1}"/><text transform="translate(${p(r0+8,m)}) rotate(${fl?d+180:d})" text-anchor="${fl?"end":"start"}" dy="4.5" font-size="12.4" fill="#15113d">${N[(j+k)%27].replace("Purva ","P. ").replace("Uttara ","U. ")}</text><text x="${f1(246*Math.cos(m))}" y="${f1(246*Math.sin(m)+5)}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#3d3490">${k%9+1}</text>`;}
   for(let k=0;k<3;k++){const z=(-90+k*120)*Math.PI/180;s+=`<path d="M${f1(40*Math.cos(z))} ${f1(40*Math.sin(z))}L${f1(r1*Math.cos(z))} ${f1(r1*Math.sin(z))}" stroke="#15113d" stroke-width="3"/>`;}
   return `<div class="kc">${s}<text text-anchor="middle" y="-4" font-size="16" font-weight="700" fill="#15113d">${N[j]}</text><text text-anchor="middle" y="16" font-size="12.5" fill="#15113d">${t("count starts at the top","ginti top se shuru")}</text></svg></div>`;},
  // the three joints between a water sign and a fire sign
  gandanta:()=>{const J=[["Pisces","Aries",26,0],["Cancer","Leo",8,9],["Scorpio","Sagittarius",17,18]];return `<div class="gd3">${J.map(([a,b,x,y])=>`<svg viewBox="0 0 226 170" width="226" height="170"><rect x="4" y="30" width="109" height="66" fill="#cfe2f5" stroke="#3d3490"/><rect x="113" y="30" width="109" height="66" fill="#f8d9c4" stroke="#3d3490"/><rect x="77" y="30" width="72" height="66" fill="#c0392b" fill-opacity=".26"/><path d="M113 22L113 104" stroke="#a5331b" stroke-width="3"/><text x="40" y="22" text-anchor="middle" font-size="14" font-weight="700">${a}</text><text x="184" y="22" text-anchor="middle" font-size="14" font-weight="700">${b}</text><text x="42" y="60" text-anchor="middle" font-size="13">${S.nak[x]}</text><text x="184" y="60" text-anchor="middle" font-size="13">${S.nak[y]}</text><text x="94" y="76" text-anchor="middle" font-size="11.5">pada</text><text x="94" y="90" text-anchor="middle" font-size="12.5" font-weight="700">4</text><text x="131" y="76" text-anchor="middle" font-size="11.5">pada</text><text x="131" y="90" text-anchor="middle" font-size="12.5" font-weight="700">1</text><text x="58" y="122" text-anchor="middle" font-size="12.5">${t("from 26°40′","26°40′ se")}</text><text x="168" y="122" text-anchor="middle" font-size="12.5">${t("to 3°20′","3°20′ tak")}</text><text x="113" y="148" text-anchor="middle" font-size="13" fill="#a5331b" font-weight="700">${t("joint","joint")}</text></svg>`).join("")}</div>`;},
  // %balance 0.4 Ketu : how much of a nakshatra is over and how much of the dasha is left
  balance:a=>{const [x,l]=a.split(" "),p=+x;return `<div class="kc"><svg viewBox="0 0 700 92" width="700" height="92"><rect x="10" y="26" width="${680*p}" height="36" fill="#c9c9dd"/><rect x="${10+680*p}" y="26" width="${680*(1-p)}" height="36" fill="#5b52b0"/><circle cx="${10+680*p}" cy="44" r="15" fill="#f3e3a4" stroke="#15113d" stroke-width="2"/><text x="${10+340*p}" y="50" text-anchor="middle" font-size="14">${t("already passed","nikal chuka")}</text><text x="${10+680*p+340*(1-p)}" y="50" text-anchor="middle" font-size="14" fill="#fff">${t("still to come","abhi baaki")}</text><text x="${10+680*p}" y="18" text-anchor="middle" font-size="14" font-weight="700">${P.Moon}</text><text x="10" y="84" font-size="13.5">${t("The star begins here.","Star yahan shuru hota hai.")}</text><text x="690" y="84" text-anchor="end" font-size="13.5">${t("The star ends here.","Star yahan khatam hota hai.")}</text></svg></div>`;},
  // %qcards 1 3 : the cards of nakshatras 1 to 3 for the quick notes (words from cards.json)
  qcards:a=>{const [x,y]=a.split(" ").map(Number),C=JSON.parse(fs.readFileSync(__dirname+"/cards.json"))[lang],at=i=>{const m=i*800,s=Math.floor(m/1800),d=m-s*1800;return `${R[s]} ${Math.floor(d/60)}°${String(d%60).padStart(2,"0")}′`;};
   const Q=t(["Gifts","Care","Benefic","Malefic","Work","Partner","Money","Dasha","Say","Do"],["Gifts","Dhyan","Benefic","Malefic","Kaam","Partner","Paisa","Dasha","Boliye","Kijiye"]),KY="gift care good hard work mate money time say do".split(" ");
   return `<div>${Array.from({length:y-x+1},(_,k)=>{const i=x-1+k,c=C[i];return `<div class="nq"><div class="nqh">${icon(i,60)}<div><b>${i+1}. ${S.nak[i]}</b><span>${at(i)} ${t("to","se")} ${at(i+1>26?0:i+1)}${t(""," tak")} • ${S.letter[i]}</span><span>${P[S.lord[i%9]]} • ${S.kind[i]} • ${S.face[i]} • ${S.gana[i]} • ${S.yoni[i]} • ${S.nadi[i]} • ${cap(S.deity[i][L])}</span></div></div><table>${KY.map((z,j)=>`<tr><th>${Q[j]}</th><td>${c[z]}</td></tr>`).join("")}</table></div>`;}).join("")}</div>`;},
  // %qsteps : one small step for each star
  qsteps:a=>{const [x,y]=a.split(" ").map(Number);const C=JSON.parse(fs.readFileSync(__dirname+"/cards.json"))[lang];return `<table class="gt qst"><thead><tr><th>${t("Birth star","Birth star")}</th><th>${t("One small step","Ek chhota step")}</th></tr></thead><tbody>${C.slice(x-1,y).map((c,k)=>[c,x-1+k]).map(([c,i])=>`<tr><th>${i+1}. ${S.nak[i]}</th><td>${c.do}</td></tr>`).join("")}</tbody></table>`;},
 };};
