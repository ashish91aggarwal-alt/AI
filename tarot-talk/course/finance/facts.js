// Tables of the finance course. Every number comes from people.json through charts.py, score.py and more.py, so prose and tables can be checked against one source.
const fs=require("fs"),read=f=>JSON.parse(fs.readFileSync(__dirname+"/"+f));
const EN=require("./words-en"),HI=(()=>{try{return require("./words-hi")}catch(e){return null}})();
// make(folder) gives the tables of the people in that folder: "en" for the course, "practice" for the practice sheet book.
const make=dir=>{const X=read(dir+"/more.json"),SC=read(dir+"/score.json");return M=>{const hi=M.P.Sun!=="Sun",T=hi?HI:EN,P=M.P,R=M.R,SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" "),row=a=>"| "+a.join(" | ")+" |",sg=v=>v>0?`+${v}`:v<0?`−${-v}`:"0";
 const tr=x=>(Math.floor(x*10+1e-9)/10).toFixed(1);const list=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+T.and+a[a.length-1],pl=a=>list(a.map(p=>P[p])),D={},pls=n=>Object.fromEntries(SC[n].planets.map(p=>[p.p,p]));
 const day=d=>{const [y,m,x]=d.split("-");return `${+x} ${T.months[m-1]} ${y}`;},LORD=M.SW;
 const strength=p=>T.res[p.res]+` (${sg(p.total)})`,SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split(" ");
 for(const n in X){if(n[0]==="_")continue;const m=X[n],s=SC[n],Q=pls(n),L=m.rising,house=g=>(g-L+12)%12+1;
  D["money_"+n]=()=>[row(T.moneyHead),...[2,11,5,9,4,6,8,12].map(h=>{const lo=s.houses[h-1].lord,p=Q[lo];return row([`${h} (${T.topic[h]})`,P[lo],`${T.house} ${p.house}, ${R[p.sign]}`,strength(p),T.dig[m.votes[h].g9]]);})];
  for(const key in m.votes){const v=m.votes[key],h=v.h,lo=Q[v.lord],ka=Q[v.kar],yn=x=>T.yn[x];
   D[`vote_${n}_${key}`]=()=>[row(T.voteHead),
    row([`${T.house} ${h}`,T.vHouse(R[s.houses[h-1].sign],pl(v.helps),pl(v.hurts),v),yn(v.house)]),
    row([T.lordOf(h),T.vLord(P[v.lord],T.res0[lo.res],sg(lo.total),lo.house,v.ex.includes(v.lord)),yn(v.lordok)]),
    row([T.nat,T.vLord(P[v.kar],T.res0[ka.res],sg(ka.total),ka.house,v.ex.includes(v.kar)),yn(v.karok)]),
    row([`**${T.v1}**`,T.v1t([v.house,v.lordok,v.karok].filter(x=>x==="yes").length),`**${yn(v.v1?"yes":"no")}**`]),
    row([`**${T.v2}**`,T.v2t(P[v.lord],R[v.d9],v.g9),`**${yn(v.v2?"yes":"no")}**`]),
    row([T.dasha,T.vDasha(P[v.md],P[v.ad],v.mdl,v.adl,h),yn(v.mdl.length||v.adl.length?"yes":"no")]),
    row([T.transit,T.vTr(v.j,v.st),yn(v.tr?"yes":"no")]),
    row([`**${T.v3}**`,T.v3t,`**${yn(v.v3?"yes":"no")}**`]),
    row([`**${T.total}**`,T.votes(v.n),`**${T.scale[v.n]}**`])];}
  const lev=x=>x>30?T.lev[2]:x>=25?T.lev[1]:T.lev[0];
  D["sav_"+n]=()=>[row(T.savHead),...[...Array(12)].map((_,i)=>row([`${i+1} (${M.HOUSE[i][0]})`,R[(L+i)%12],m.sav[(L+i)%12],lev(m.sav[(L+i)%12])]))];
  D["hora_"+n]=()=>[row(T.horaHead),...SEVEN.map(p=>row([P[p],`${R[m.sign[p]]} ${tr(m.deg[p])}°`,m.sign[p]%2?T.even:T.odd,m.deg[p]<15?T.first:T.second,`**${T.horaOf(P[m.hora[p]])}**`]))];
  D["dfour_"+n]=()=>[row(T.d4Head),row([T.risingPoint,`${R[L]} ${tr(m.ladeg)}°`,T.q[Math.floor(m.ladeg/7.5)],R[m.d4.lagna],1]),...Object.keys(P).map(p=>row([P[p],`${R[m.sign[p]]} ${tr(m.deg[p])}°`,T.q[Math.floor(m.deg[p]/7.5)],R[m.d4.planets[p]],(m.d4.planets[p]-m.d4.lagna+12)%12+1]))];
  D["pada_"+n]=()=>[row(T.padaHead),...[1,2,11].map(h=>{const g=(L+h-1)%12,lo=LORD[g],ls=m.sign[lo],c=(ls-g+12)%12+1,raw=(ls+c-1)%12,pd=m.pada[h];return row([`${h}, ${R[g]}`,`${P[lo]}, ${R[ls]}`,c,R[raw],raw===pd?T.stays:raw===g?T.move10:T.move4,`**${R[pd]}**`]);})];
  // Consultations (Chapters 32 and 33): the first and the present dasha by hand, and one calendar that joins dasha, label and transits.
  const YR={Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17},real=b=>b==="Rahu"||b==="Ketu"?Q[b].lord:b,NOW="2026-12-22";
  const label=b=>{const p=Q[real(b)],node=real(b)!==b,own=p.owns,at=node?[p.house,Q[b].house]:[p.house],has=l=>l.some(h=>own.includes(h)||at.includes(h)),out=!at.some(h=>[6,8,12].includes(h));
   return (p.res==="strong"||(p.res==="middle"&&out))&&has([2,5,9,11])?0:p.res==="weak"&&has([6,8,12])?2:1;};
  const ym=y=>{let mo=Math.round(y*12);return T.ym(Math.floor(mo/12),mo%12);},skyAt=(p,d)=>SG.indexOf(X._ingress.filter(x=>x[0]===p&&(x[2]==="start"||x[2]<=d)).pop()[1]),fromMoon=g=>(g-m.sign.Moon+12)%12+1;
  D["start_"+n]=()=>{const lon=m.sign.Moon*30+m.deg.Moon,w=40/3,lo=m.dasha[0][0],past=lon%w/w,cur=m.dasha.find(x=>x[2]<=NOW&&NOW<x[3]),[a,b]=cur;
   return [row(T.startHead),row([T.st1,T.st1t(tr(m.deg.Moon),R[m.sign.Moon],T.naks[Math.floor(lon/w)],P[lo],YR[lo])]),row([T.st2,T.st2t(Math.round(past*100),P[lo],ym(YR[lo]*(1-past)))]),row([T.st3,T.st3t(P[a],YR[a],P[b],YR[b],ym(YR[a]*YR[b]/120))])];};
  D["time_"+n]=()=>{const end="2028-12-26",sub=m.dasha.filter(x=>x[3]>NOW&&x[2]<end),cut=[...new Set([NOW,...sub.map(x=>x[2]),...X._ingress.filter(x=>x[0]!=="Rahu").map(x=>x[2])].filter(d=>d!=="start"&&d>=NOW&&d<end))].sort(),out=[];
   cut.forEach((d,i)=>{const s=m.dasha.find(x=>x[2]<=d&&d<x[3]),up=[2,5,7,9,11].includes(fromMoon(skyAt("Jupiter",d)))||[3,6,11].includes(fromMoon(skyAt("Saturn",d))),l=out[out.length-1],to=cut[i+1]||end;if(l&&l.up===up&&l.s===s)l.to=to;else out.push({d,to,s,up});});
   return [row(T.timeHead),...out.map(x=>row([`${day(x.d)} ${T.to} ${day(x.to)}`,`${P[x.s[0]]}, ${P[x.s[1]]}`,`**${T.labels[label(x.s[1])]}**`,x.up?T.skyUp:T.quiet]))];};
  D["indu_"+n]=()=>{const u=m.indu,a=(L+8)%12,b=(m.sign.Moon+8)%12;return [row(T.induHead),row([T.indu1,`${R[a]}, ${P[u.a]}`,u.ra]),row([T.indu2,`${R[b]}, ${P[u.m]}`,u.rm]),row([T.indu3,`${u.ra} + ${u.rm}`,u.total]),row([T.indu4,T.divide(u.total),u.rem]),row([T.indu5,T.countM(u.rem,R[m.sign.Moon]),`**${R[u.sign]}**`])];};
  D["kp_"+n]=()=>{const kh=Object.fromEntries(m.kp.planets.map(x=>[x[0],x[1]]));return [row(T.kpHead),...m.kp.planets.map(([p,h,st,su])=>{const o=x=>m.kp.owns[x]||[],hs=[...new Set([kh[st],...o(st),h,...o(p)])];return row([P[p],P[st],[...new Set([kh[st],...o(st)])].join(", "),[...new Set([h,...o(p)])].join(", "),P[su]]);})];};
  D["kpc_"+n]=()=>[row(T.kpcHead),...m.kp.cusps.filter(c=>[2,4,5,6,8,10,11,12].includes(c[0])).map(c=>row([c[0],R[SG.indexOf(c[1])],P[c[3]],P[c[4]]]))];
  D["periods_"+n]=()=>[row(T.perHead),...m.dasha.filter(x=>x[3]>"2026-12-22").slice(0,6).map(([a,b,f,t])=>{const p=Q[b],mo=p.owns.filter(h=>[2,5,9,11].includes(h)),ca=p.owns.filter(h=>[6,8,12].includes(h));return row([`${P[a]}, ${P[b]}`,`${day(f)} ${T.to} ${day(t)}`,p.owns.join(", ")||T.none,p.house,(p.res?T.res[p.res]:T.asLord(P[p.lord]))]);})];
  D["jup_"+n]=()=>{const moon=m.sign.Moon,ev=X._ingress.filter(x=>x[0]==="Jupiter"&&x[2]>="2026-11"&&x[2]<"2030-10");return [row(T.trHead),...ev.map(([_,g,d],i)=>{const k=(SG.indexOf(g)-moon+12)%12+1;return row([`${day(d)}`,R[SG.indexOf(g)],k,house(SG.indexOf(g)),[2,5,7,9,11].includes(k)?`**${T.helps}**`:T.quiet]);})];};
 }
 const sky=p=>X._ingress.filter(x=>x[0]===p&&x[2]!=="start"&&x[2]>="2026-10").map(([_,g,d])=>row([day(d),R[SG.indexOf(g)]]));
 D.jupiter_sky=()=>[row(T.skyHead(P.Jupiter)),...sky("Jupiter")];D.saturn_sky=()=>[row(T.skyHead(P.Saturn)),...sky("Saturn")];
 // Both planets side by side, for the quick notes.
 D.sky_quick=()=>{const g=p=>X._ingress.filter(x=>x[0]===p&&x[2]!=="start"&&x[2]>="2026-10"&&x[2]<"2032-07").map(([_,s,d])=>[day(d),R[SG.indexOf(s)]]),j=g("Jupiter"),s=g("Saturn");return [row([...T.skyHead(P.Jupiter),...T.skyHead(P.Saturn)]),...j.map((x,i)=>row([...x,...(s[i]||["",""])]))];};
 // The same changes until the end of 2030 in three pairs of columns, so that the table stays short.
 D.sky_three=()=>{const g=p=>X._ingress.filter(x=>x[0]===p&&x[2]!=="start"&&x[2]>="2026-12-22"&&x[2]<"2030-12-31").map(([_,s,d])=>[day(d),R[SG.indexOf(s)]]),j=g("Jupiter"),s=g("Saturn"),n=Math.ceil(j.length/2);return [row([...T.skyHead(P.Jupiter),...T.skyHead(P.Jupiter),...T.skyHead(P.Saturn)]),...[...Array(Math.max(n,s.length)).keys()].map(i=>row([...(j[i]&&i<n?j[i]:["",""]),...(j[i+n]||["",""]),...(s[i]||["",""])]))];};
 D.moneylords=()=>[row(T.riseHead),...R.map((r,i)=>row([`${i+1} ${r}`,...[2,11,5,9,6,8,12].map(h=>P[LORD[(i+h-1)%12]])]))];
 // Hora by two methods. Planets of the Sun's hora in the second method: Jupiter, Sun, Mars. Of the Moon's hora: Moon, Venus, Saturn. Mercury works in both.
 for(const n in X){if(n[0]==="_")continue;const m=X[n];
  D["horaboth_"+n]=()=>[row(T.hbHead),...SEVEN.map(p=>{const h=m.hora[p],odd=m.sign[p]%2===0,mal=["Sun","Mars","Saturn"].includes(p),ok=mal===(h==="Sun"),one=!ok?2:(h==="Sun")===odd?0:1,
   home=p==="Mercury"?h:["Jupiter","Sun","Mars"].includes(p)?"Sun":"Moon",two=home!==h?2:(h==="Sun")===odd?0:1;return row([P[p],T.horaOf(P[h]),odd?T.odd:T.even,T.hb1[one],T.hb2[two]]);})];
  // Dates on which Jupiter and Saturn both sit in a house or look at it.
  for(const h of [2,4,11,12])D[`double_${n}_${h}`]=()=>{const g=(m.rising+h-1)%12,LOOK={Jupiter:[1,5,7,9],Saturn:[1,3,7,10]},from="2026-12-22",end="2030-12-31";
   const cut=[...new Set([from,...X._ingress.map(x=>x[2]).filter(d=>d!=="start"&&d>from&&d<end)])].sort(),at=(p,d)=>SG.indexOf(X._ingress.filter(x=>x[0]===p&&(x[2]==="start"||x[2]<=d)).pop()[1]),out=[];
   cut.forEach((d,i)=>{const s=["Jupiter","Saturn"].map(p=>at(p,d));if(["Jupiter","Saturn"].every((p,k)=>LOOK[p].includes((g-s[k]+12)%12+1))){const l=out[out.length-1],to=cut[i+1]||end;if(l&&l.to===d&&l.s+""===s+"")l.to=to;else out.push({d,to,s});}});
   return [row(T.dbHead),...out.map(x=>row([`${day(x.d)} ${T.to} ${day(x.to)}`,R[x.s[0]],R[x.s[1]]]))];};}
 D.lords_hard=()=>[row(T.lhHead),...T.lhard.map(x=>row(x))];
 const LG={lord2:[2,T.lord2],lord11:[11,T.lord11],lord12:[12,T.lord12],lord6:[6,T.lord6]};for(const k in LG)D[k]=()=>[row([T.lordIn(LG[k][0]),T.means,T.verse]),...LG[k][1].map((x,i)=>row([`${T.house} ${i+1}`,x[0],x[1]]))];
 const AK=["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Lagna"],an=p=>p==="Lagna"?T.risingSign:P[p];
 D.av_jupiter=()=>[row(T.avHead),...AK.map(p=>row([an(p),X._av.Jupiter[p].join(", ")]))];
 const hand=n=>{const m=X[n],s=p=>p==="Lagna"?m.rising:m.sign[p];return [row(T.avHandHead),...AK.map(p=>row([an(p),R[s(p)],X._av.Jupiter[p].map(n=>R[(s(p)+n-1)%12]).join(", ")]))];};
 const total=(n,head)=>{const m=X[n];return [row(head),...m.bav.Jupiter.map((v,i)=>row([R[i],(i-m.rising+12)%12+1,v]))];};
 for(const n in X)if(n[0]!=="_"){D["avhand_"+n]=()=>hand(n);D["avtotal_"+n]=()=>total(n,T.avTotAny);}
 D.av_hand=()=>hand("asha");D.av_total=()=>total("asha",T.avTotHead);
 D.av_all=()=>[row(T.avAllHead),...SEVEN.map(p=>row([P[p],...AK.map(q=>X._av[p][q].join(" "))]))];
 return D;};};
module.exports=make("en");module.exports.make=make;
