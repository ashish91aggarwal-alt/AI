// Sums of the Nadi course, used by facts.lib.js, comps.lib.js and drills.lib.js, so that no table and no answer is typed by hand.
const fs=require("fs"),path=require("path");
const SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const PL="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split(" ");
const LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" ");
const NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",");
const mod=(a,n)=>((a%n)+n)%n,node=p=>p==="Rahu"||p==="Ketu";
const pos=c=>Object.fromEntries(c.planets.map(p=>[p.name,{s:SG.indexOf(p.sign),deg:p.deg,retro:!!p.retrograde&&!node(p.name)}]));
const count=(a,b)=>mod(a-b,12)+1;                                   // the place of sign a counted from sign b, 1 to 12
// how planet x (place n from the planet that is read) acts: S. Ravi, pages 52 and 53. Rahu and Ketu act only in their own direction group and on the sign behind them
const KIND=(n,x)=>n===1?"same":n===5||n===9?"group":n===2?"next":node(x)?"":n===7?"face":n===12?"behind":n===3||n===11?"side":"";
const acts=(c,ref)=>{const P=pos(c);return PL.filter(x=>x!==ref).map(x=>({x,n:count(P[x].s,P[ref].s)})).map(o=>({...o,k:KIND(o.n,o.x)})).filter(o=>o.k);};
// the first sign ahead that holds a planet
const first=(c,ref)=>{const P=pos(c);for(let n=2;n<13;n++){const a=PL.filter(x=>x!==ref&&count(P[x].s,P[ref].s)===n);if(a.length)return {n,a};}return null;};
const swaps=c=>{const P=pos(c),r=[];PL.slice(0,7).forEach((a,i)=>PL.slice(i+1,7).forEach(b=>{if(LORD[P[a].s]===b&&LORD[P[b].s]===a)r.push([a,b]);}));return r;};
const birth=c=>{const [d,m,y]=c.birth.split(" ")[0].split("/").map(Number);return [y,m,d];};
const day=s=>s.split("-").map(Number);
// yearly round of Jupiter: year of life 1 is the birth sign, then one sign for each birthday
const years=(c,today)=>{const [y,m,d]=birth(c),t=day(today);let age=t[0]-y;if(t[1]<m||t[1]===m&&t[2]<d)age--;return age;};
const round=(c,yearOfLife)=>mod(pos(c).Jupiter.s+yearOfLife-1,12);
// nadiamsha, one of 150 parts of a sign (Deva Keralam, third book, verses 5729 and 5730)
const part=deg=>Math.min(Math.floor(deg*60/12+1e-9),149)+1;
const nadiNo=(s,deg)=>{const i=part(deg);return s%3===0?i:s%3===1?151-i:(i+75-1)%150+1;};
// all sub periods of a main period, from its beginning
const YRS={Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17},ORD=Object.keys(YRS);
const iso=x=>new Date(x).toISOString().slice(0,10);
const subs=(lord,start)=>{let t=Date.parse(start);const i=ORD.indexOf(lord);return ORD.map((_,k)=>ORD[(i+k)%9]).map(l=>{const a=t;t+=YRS[lord]*YRS[l]/120*365.25*864e5;return [l,iso(a),iso(t)];});};
const running=(c,today)=>{const i=c.mds.findIndex((m,k)=>m[1]<=today&&(!c.mds[k+1]||c.mds[k+1][1]>today)),m=c.mds[i],S=subs(m[0],m[1]);
 // the chart tables of the kit hold the exact dates of four antardashas from today on, so both tables on a page always agree
 for(const a of c.ad||[]){const k=S.findIndex(s=>s[0]===a[0]);if(k<0||Math.abs(Date.parse(S[k][1])-Date.parse(a[1]))>2*864e5)continue;S[k]=[a[0],a[1],a[2]];if(k)S[k-1][2]=a[1];if(S[k+1])S[k+1][1]=a[2];}
 S[0][1]=m[1];if(c.mds[i+1])S[8][2]=c.mds[i+1][1];
 return {i,md:m[0],from:m[1],to:c.mds[i+1]&&c.mds[i+1][1],S,j:S.findIndex(s=>s[1]<=today&&s[2]>today)};};
const sky=()=>JSON.parse(fs.readFileSync(path.join(__dirname,"sky.json")));
const names=()=>JSON.parse(fs.readFileSync(path.join(__dirname,"nadiamsha.json")));
module.exports={SG,PL,LORD,NAK,YRS,ORD,mod,node,pos,count,KIND,acts,first,swaps,birth,day,years,round,part,nadiNo,subs,running,sky,names};
