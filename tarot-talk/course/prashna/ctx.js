// Everything that can be worked out from one question chart. Used by the pages, the practice book and the checks, so all three always agree.
const SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" ");
const SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split(" "),NINE=[...SEVEN,"Rahu","Ketu"];
const EX={Sun:1,Moon:2,Mars:10,Mercury:6,Jupiter:4,Venus:12,Saturn:7},ORB={Sun:15,Moon:12,Mars:8,Mercury:7,Jupiter:9,Venus:7,Saturn:9};
const FAST=["Moon","Mercury","Venus","Sun","Mars","Jupiter","Saturn"],SEES={Mars:[4,7,8],Jupiter:[5,7,9],Saturn:[3,7,10]};
const w12=n=>((n-1)%12+12)%12+1,HEAD=[3,5,6,7,8,11],BACK=[1,2,4,9,10];
const DIR=["east","east","south-east","south","south","south-west","west","west","north-west","north","north","north-east"]; // Prasna Marga 2.7
const PDIR={Sun:"east",Mars:"south",Mercury:"north",Jupiter:"north-east",Venus:"south-east",Saturn:"west"};              // Prashna Tantra 1.11-17
const MDIR={1:"east",12:"south-east",11:"south-east",10:"south",9:"south-west",8:"south-west",7:"west",6:"north-west",5:"north-west",4:"north",3:"north-east",2:"north-east"};
const num=s=>{const m=s.match(/(\d+)\D+(\d+)\D+(\d+)/);return +m[1]+m[2]/60+m[3]/3600;};
module.exports=(ch,score)=>{
 const L=SG.indexOf(ch.lagna.sign)+1,deg=num(ch.lagna.degree_in_sign),P={},burnt=Object.fromEntries((score?score.planets:[]).map(p=>[p.p,p.burnt<0])),tot=Object.fromEntries((score?score.planets:[]).map(p=>[p.p,p.total]));
 for(const p of ch.planets){const s=SG.indexOf(p.sign)+1;P[p.name]={n:p.name,s,d:num(p.degree_in_sign),h:p.house,r:!!p.retrograde&&SEVEN.includes(p.name),c:!!burnt[p.name],x:EX[p.name]===s?"exalted":EX[p.name]&&w12(EX[p.name]+6)===s?"debilitated":LORD[s-1]===p.name?"own":""};}
 const c={L,deg,P,tot,mode:["movable","fixed","dual"][(L-1)%3],bright:ch.moon==="badhta",phase:ch.moon_phase,nav:SG.indexOf(ch.D9.lagna)+1,navOf:p=>SG.indexOf(ch.D9.planets[p][0])+1};
 c.modeOf=s=>["movable","fixed","dual"][(s-1)%3];
 c.lord=h=>LORD[w12(L+h-1)-1];c.sign=h=>w12(L+h-1);c.h=p=>P[p].h;c.lh=h=>P[c.lord(h)].h;c.owns=p=>[...Array(12).keys()].map(i=>i+1).filter(h=>c.lord(h)===p);
 const bad5=["Sun","Mars","Saturn","Rahu","Ketu"];
 const mates=p=>NINE.filter(q=>q!==p&&P[q].s===P[p].s);
 // Phaladeepika 2.27: Mercury is gentle alone or with a gentle planet, and takes no side here when it sits with a hard planet. The Moon is gentle in the bright half.
 c.ben=["Jupiter","Venus",...(mates("Mercury").some(q=>bad5.includes(q))&&!mates("Mercury").some(q=>["Jupiter","Venus"].includes(q))?[]:["Mercury"]),...(c.bright?["Moon"]:[])];c.mal=bad5;
 c.in=(h,g=NINE)=>[].concat(h).flatMap(x=>g.filter(p=>P[p].h===x));
 c.sees=(p,h)=>!["Rahu","Ketu"].includes(p)&&(SEES[p]||[7]).includes(w12(h-P[p].h+1));
 c.on=(h,g)=>g.filter(p=>P[p].h===h||c.sees(p,h));
 c.with=(p,g)=>g.filter(q=>q!==p&&(P[q].h===P[p].h||c.sees(q,P[p].h)));
 c.angle=p=>[1,4,7,10].includes(P[p].h);c.trine=p=>[1,5,9].includes(P[p].h);c.hard=p=>[6,8,12].includes(P[p].h);
 c.weak=p=>P[p].x==="debilitated"||P[p].c||P[p].r;c.good=p=>["exalted","own"].includes(P[p].x)&&!P[p].c;
 c.count=(a,b)=>w12(P[b].s-P[a].s+1);
 // do two planets meet? Prashna Tantra 4.49-56
 c.link=(a,b)=>{if(a===b||!ORB[a]||!ORB[b])return null;const f=FAST.indexOf(a)<FAST.indexOf(b)?a:b,s=f===a?b:a,n=c.count(f,s),orb=(ORB[a]+ORB[b])/2,gap=Math.abs(P[f].d-P[s].d),see=![2,6,8,12].includes(n);
  const o={f,s,n,orb,gap,see,near:gap<=orb,kind:[3,5,9,11].includes(n)?"friendly":"tense",met:see&&gap<=orb,ahead:P[f].d>P[s].d};
  o.app=o.met&&(P[f].r?!(P[f].d<P[s].d):P[f].d<P[s].d);o.sep=o.met&&!o.app;return o;};
 c.app=(a,b)=>{const k=c.link(a,b);return !!(k&&k.app);};c.sep=(a,b)=>{const k=c.link(a,b);return !!(k&&k.sep);};c.met=(a,b)=>{const k=c.link(a,b);return !!(k&&k.met);};
 c.swap=(a,b)=>a!==b&&LORD[P[a].s-1]===b&&LORD[P[b].s-1]===a;
 // the meeting test between two lords, with the helpers and the spoilers
 c.meet=(a,b)=>{if(a===b)return {t:"same",r:c.weak(a)||c.hard(a)?.5:1};
  if(c.swap(a,b))return {t:"swap",r:1};
  const k=c.link(a,b);
  if(k&&k.met&&k.sep)return {t:"apart",k,r:0};
  if(k&&k.app){const w=[a,b].filter(p=>c.weak(p)),cut=["Mars","Saturn"].filter(m=>m!==a&&m!==b&&(x=>x&&x.met&&x.kind==="tense")(c.link(k.f,m)));
   const moon=a!=="Moon"&&b!=="Moon"&&(c.app("Moon",a)||c.app("Moon",b));return {t:"meet",k,weak:w,cut,moon,r:w.length||cut.length?.5:1};}
  const best=(slow)=>SEVEN.filter(q=>q!==a&&q!==b&&(slow?FAST.indexOf(q)>Math.max(FAST.indexOf(a),FAST.indexOf(b)):FAST.indexOf(q)<Math.min(FAST.indexOf(a),FAST.indexOf(b))));
  for(const q of best(false)){const x=c.link(q,a),y=c.link(q,b);if(x.met&&y.met&&(x.app!==y.app))return {t:"carry",q,from:x.app?b:a,to:x.app?a:b,k,r:1};}
  for(const q of best(true)){if(c.app(a,q)&&c.app(b,q))return {t:"collect",q,k,r:1};}
  return {t:"none",k,r:0};};
 // four tests
 const res=(g,b)=>g>b?1:g<b?0:.5;
 c.t1=()=>{const S=[],l=c.lord(1);if(HEAD.includes(L))S.push(["head",1]);else if(BACK.includes(L))S.push(["back",-1]);else S.push(["both",0]);
  const bi=c.in(1,c.ben),mi=c.in(1,c.mal).filter(p=>p!==l),li=P[l].h===1,bs=c.ben.filter(p=>c.sees(p,1)&&p!==l),ms=c.mal.filter(p=>c.sees(p,1)&&p!==l);
  if(li)S.push(["lordin",1,[l]]);else if(c.sees(l,1))S.push(["lordsees",1,[l]]);if(bi.filter(p=>p!==l).length)S.push(["benin",1,bi.filter(p=>p!==l)]);if(mi.length)S.push(["malin",-1,mi]);if(bs.length)S.push(["bensees",1,bs]);if(ms.length)S.push(["malsees",-1,ms]);return fin(S);};
 const fin=S=>{const g=S.filter(x=>x[1]>0).length,b=S.filter(x=>x[1]<0).length;return {S,g,b,r:res(g,b)};};
 c.t2=()=>{const S=[[c.bright?"bright":"dark",c.bright?1:-1]],h=P.Moon.h;S.push([[6,8,12].includes(h)?"moonhard":h===1?"moonone":"moongood",[6,8,12].includes(h)?-1:h===1?0:1,h]);
  const b=c.with("Moon",c.ben.filter(p=>p!=="Moon")),m=c.with("Moon",c.mal);if(b.length)S.push(["moonben",1,b]);if(m.length)S.push(["moonmal",-1,m]);return fin(S);};
 c.t3=H=>{const S=[],x=c.lord(H),at=P[x].h;if(at===H)S.push(["ownin",1,[x]]);else if(c.sees(x,H))S.push(["ownsees",1,[x]]);
  const b=c.on(H,c.ben).filter(p=>p!==x),m=c.on(H,c.mal).filter(p=>p!==x);if(b.length)S.push(["hben",1,b]);if(m.length)S.push(["hmal",-1,m]);
  if(at!==H){if([6,8,12].includes(at))S.push(["lhard",-1,[x],at]);else if(at!==3)S.push(["lgood",1,[x],at]);else S.push(["lthree",0,[x],at]);}
  if(c.good(x))S.push([P[x].x==="own"?"lown":"lex",1,[x]]);if(P[x].x==="debilitated")S.push(["ldeb",-1,[x]]);if(P[x].c)S.push(["lburnt",-1,[x]]);return fin(S);};
 c.versus=(a,b)=>({a,b,x:tot[a],y:tot[b],same:a===b,r:a===b?.5:tot[a]>tot[b]?1:tot[a]<tot[b]?0:.5});
 // Prasna Marga 14.84-85 with 24.73: from the house of the matter to its lord
 c.time=H=>{const x=c.lord(H),n=w12(P[x].s-c.sign(H)+1),m=c.modeOf(P[x].s),k={movable:1,dual:2,fixed:3}[m];return {x,n,m,k,v:n*k,unit:P[x].h>=7?"days":"months"};};
 // Shatpanchasika 2.14-15, Prashna Tantra 3.22-23: from the rising sign to the strongest planet
 c.back=()=>{const pw=p=>(c.good(p)?3:0)+(c.angle(p)?2:0)+tot[p]-(c.weak(p)?1:0);const p=[...SEVEN].sort((a,b)=>pw(b)-pw(a)||FAST.indexOf(b)-FAST.indexOf(a))[0],m=c.modeOf(P[p].s),k={movable:1,fixed:2,dual:3}[m];return {p,n:P[p].h,m,k,v:P[p].h*k};};
 c.dir=()=>{const a=SEVEN.filter(p=>PDIR[p]&&c.angle(p)).sort((x,y)=>tot[y]-tot[x]);return a.length?{p:a[0],d:PDIR[a[0]]}:{p:null,d:DIR[L-1]};};
 c.moonDir=()=>MDIR[P.Moon.h];c.lordDir=()=>DIR[P[c.lord(1)].s-1];
 return c;};
Object.assign(module.exports,{SG,LORD,SEVEN,NINE,EX,ORB,FAST,HEAD,BACK,DIR,PDIR,MDIR,w12});
