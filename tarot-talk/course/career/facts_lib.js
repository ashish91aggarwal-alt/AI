// Career tables made from facts.json (facts.py) and score.json. Used by both editions, so a number can never differ between them.
const F=require("./facts.json"),SN="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" "),SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split(" "),ALL=[...SEVEN,"Rahu","Ketu"];
module.exports=T=>M=>{const {row,P,R,SW,own,role,score}=M,D={},sg=s=>R[SN.indexOf(s)],pl=a=>a.map(p=>P[p]).join(", ")||T.empty,nm=n=>n[0].toUpperCase()+n.slice(1);
 const date=s=>{const [y,m,d]=s.split("-").map(Number);return `${d} ${T.months[m-1]} ${y}`;};
 const typed=(size,lagna,houseOf,hl)=>{const h={};ALL.forEach(p=>(h[houseOf(p)]=h[houseOf(p)]||[]).push(P[p]));return `%kundli s=${size} lagna=${lagna}${hl?" hl="+hl:""} t=${Object.entries(h).map(([k,v])=>k+":"+v.join(",")).join(";")}`;};
 D.navtable=()=>[row([T.sign,...[1,2,3,4,5,6,7,8,9].map(i=>T.part+" "+i)]),...R.map((r,i)=>row([`${i+1} ${r}`,...[...Array(9).keys()].map(k=>(i*9+k)%12+1)]))];
 D.navparts=()=>[row([T.part,T.from,T.to]),...[...Array(9).keys()].map(k=>{const f=x=>`${Math.floor(x/60)}°${String(x%60).padStart(2,"0")}′`;return row([k+1,f(k*200),f(k*200+200)]);})];
 D.d10table=()=>[row([T.sign,...[...Array(10).keys()].map(i=>`${i*3}°`)]),...R.map((r,i)=>row([`${i+1} ${r}`,...[...Array(10).keys()].map(k=>((i%2?i+8:i)+k)%12+1)]))];
 D.rising10=()=>[row([T.rising,T.sign10,T.lord10,T.other,T.lord6,T.lord7]),...R.map((r,i)=>{const L=SW[(i+9)%12],o=own(i,L).filter(x=>x!==10);return row([`${i+1} ${r}`,R[(i+9)%12],P[L],o.length?nm(T.house)+" "+o[0]:T.only,P[SW[(i+5)%12]],P[SW[(i+6)%12]]]);})];
 D.risingrole=()=>[row([T.rising,T.lord10,T.role10,T.sup]),...R.map((r,i)=>{const L=SW[(i+9)%12];return row([`${i+1} ${r}`,P[L],L===SW[i]?T.ownrole:role(i,L),SEVEN.filter(g=>["Supportive","Sup"].includes(role(i,g))||role(i,g)===role(0,"Jupiter")).map(g=>P[g]).join(", ")]);})];
 D.subtable=()=>{const Y=[["Ketu",7],["Venus",20],["Sun",6],["Moon",10],["Mars",7],["Rahu",18],["Jupiter",16],["Saturn",19],["Mercury",17]];return [row([T.planet,T.years,T.subwidth]),...Y.map(([p,y])=>row([P[p],y,`${Math.floor(y*400/3600)}°${String(Math.floor(y*400/60)%60).padStart(2,"0")}′${String(y*400%60).padStart(2,"0")}″`]))];};
 const tr=(p,from)=>{const t=F.transit[p];return [row([T.starts,T.ends,p==="Saturn"?T.saturnIn:p==="Jupiter"?T.jupiterIn:T.rahuIn]),...t.map((x,i)=>[x[1],t[i+1]&&t[i+1][1],x[0]]).filter(x=>x[1]&&x[1]>"2026-12-01").map(x=>row([x[0]<"2026-12-01"?T.before:date(x[0]),date(x[1]),`${sg(x[2])} (${SN.indexOf(x[2])+1})`]))];};
 D.saturn=()=>tr("Saturn");D.jupiter=()=>tr("Jupiter");
 for(const [n,o] of Object.entries(F.people)){const S=score[n],sc=Object.fromEntries(S.planets.map(p=>[p.p,p])),li=SN.indexOf(o.rising),res=p=>sc[p].res?`${T.res[sc[p].res]} (${sc[p].total>0?"+":sc[p].total<0?"−":""}${Math.abs(sc[p].total)})`:"";
  const ref={Rising:[T.rising,o.rising,SW[li]],Moon:[P.Moon,o.sign.Moon,"Moon"],Sun:[P.Sun,o.sign.Sun,"Sun"]};
  D["starts_"+n]=()=>[row([T.start,T.sign,T.judge,T.strength]),...Object.values(ref).map(a=>row([a[0],sg(a[1]),P[a[2]],res(a[2])]))];
  D["tenths_"+n]=()=>[row([T.start,T.tenthsign,T.inside,T.lordof,T.lorddeg,T.navsign,T.live]),...["Rising","Moon","Sun"].map(k=>{const x=o.tenths[k];return row([ref[k][0],sg(x.sign),pl(x.inside),P[x.lord],`${o.deg[x.lord].toFixed(1)}° ${sg(o.sign[x.lord])}`,`${T.part} ${x.part}: ${sg(x.navSign)}`,`**${P[x.work]}**`]);})];
  D["d10_"+n]=()=>[row([T.planet,T.birthpos,T.d10sign,T.d10house]),row([T.rising,`${o.asc.toFixed(1)}° ${sg(o.rising)}`,sg(o.D10asc),1]),...ALL.map(p=>row([P[p],`${o.deg[p].toFixed(1)}° ${sg(o.sign[p])}`,sg(o.D10[p][0]),o.D10[p][1]]))];
  D["ch_d10_"+n]=()=>[typed(280,SN.indexOf(o.D10asc)+1,p=>o.D10[p][1],"10b,2y,11y,6r,7b,3y")];
  for(const [k,b] of [["moon","Moon"],["sun","Sun"]]){const z=SN.indexOf(o.sign[b]);D[`ch_${k}_${n}`]=()=>[typed(280,z+1,p=>(SN.indexOf(o.sign[p])-z+12)%12+1,"10b")];}
  D["sav_"+n]=()=>[row([nm(T.house),...[1,2,3,4,5,6,7,8,9,10,11,12]]),row([T.bindus,...o.sav])];
  D["kar_"+n]=()=>[row([T.order,T.planet,T.degin,T.karname]),...SEVEN.slice().sort((a,b)=>o.deg[b]-o.deg[a]).map((p,i)=>row([i+1,P[p],`${o.deg[p].toFixed(1)}°`,i<2?`**${T.kar[i]}**`:T.kar[i]]))];
  D["kp_"+n]=()=>[row([T.cusp,T.degree,T.sublord,T.substar,T.links]),...["6","7","10"].map(c=>{const x=o.kp[c],s=o.kpsig[x.sub];return row([c,`${x.deg.split("'")[0]}′ ${sg(x.sign)}`,`**${P[x.sub]}**`,P[o.kpstar[x.sub]],`${T.strong}: ${s.strong.join(", ")}${s.weak.length?`. ${T.weak}: ${s.weak.join(", ")}`:""}.`]);})];
  D["sig_"+n]=()=>[row([T.planet,T.starlord,T.strong,T.weak]),...ALL.map(p=>row([P[p],P[o.kpstar[p]],o.kpsig[p].strong.join(", ")||T.only,o.kpsig[p].weak.join(", ")||T.only]))];
  D["ch_kk_"+n]=()=>[typed(280,SN.indexOf(o.karakamsha)+1,p=>(SN.indexOf(o.D9[p])-SN.indexOf(o.karakamsha)+12)%12+1,"1g,10b")];
  D["ch_d9_"+n]=()=>[row([T.planet,...ALL.map(p=>P[p])]),row([T.navs,...ALL.map(p=>sg(o.D9[p]))])];
  D["bav_"+n]=()=>[row([T.sign,...SN.map((_,i)=>i+1)]),...["Jupiter","Saturn"].map(p=>row([P[p],...o.bav[p]]))];
  for(const [k,p] of [["trsat","Saturn"],["trjup","Jupiter"]])D[k+"_"+n]=()=>[row([T.starts,T.ends,T.sign,T.fromrising,T.frommoon,T.bindus]),...F.transit[p].map((x,i,t)=>[x[1],t[i+1]&&t[i+1][1],x[0]]).filter(x=>x[1]&&x[1]>"2026-12-22"&&x[0]<"2028-08-01").map(x=>{const z=SN.indexOf(x[2]);return row([x[0]<"2026-12-01"?T.before:date(x[0]),date(x[1]),sg(x[2]),(z-li+12)%12+1,(z-SN.indexOf(o.sign.Moon)+12)%12+1,o.bav[p][z]]);})];
  D["dasha_"+n]=()=>[row([T.maha,T.antar,T.starts,T.ends]),...o.dasha.flatMap(m=>m[3].map(x=>[m[0],...x])).filter(x=>x[3]>"2026-12-22"&&x[2]<"2031-01-01").map(x=>row([P[x[0]],P[x[1]],date(x[2]),date(x[3])]))];
  D["short_"+n]=()=>[row([T.look,T.found]),row([T.sign10,`${sg(o.tenths.Rising.sign)}; ${T.inside}: ${pl(o.tenths.Rising.inside)}`]),row([T.lord10,`${P[o.tenths.Rising.lord]}, ${T.house} ${sc[o.tenths.Rising.lord].house}, ${res(o.tenths.Rising.lord)}`]),row([T.lord6,`${P[SW[(li+5)%12]]}, ${T.house} ${sc[SW[(li+5)%12]].house}, ${res(SW[(li+5)%12])}`]),row([T.lord7,`${P[SW[(li+6)%12]]}, ${T.house} ${sc[SW[(li+6)%12]].house}, ${res(SW[(li+6)%12])}`]),row([T.four,["Sun","Mercury","Jupiter","Saturn"].map(p=>`${P[p]} ${res(p)}`).join(", ")]),row([T.live3,["Rising","Moon","Sun"].map(k=>`${ref[k][0]}: ${P[o.tenths[k].work]}`).join(", ")]),row([T.d10stable,o.D10ok.every(Boolean)?T.yes:T.no])];
 }
 for(const [kind,set] of [["year",F.year],["moment",F.moment]])for(const [k,o] of Object.entries(set)){const li=SN.indexOf(o.rising),H=p=>(SN.indexOf(o.sign[p])-li+12)%12+1;
  D[`ch_${kind}_${k}`]=()=>[typed(280,li+1,H,"10b,1g,6r")];
  D[`pos_${kind}_${k}`]=()=>[row([T.planet,T.sign,T.degree,nm(T.house)]),...ALL.map(p=>row([P[p],sg(o.sign[p]),`${o.deg[p].toFixed(1)}°`,H(p)]))];}
 return D;};
