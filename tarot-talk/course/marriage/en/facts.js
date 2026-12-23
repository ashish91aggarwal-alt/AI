// Tables of the marriage course, printed with "%data <name>". Every number comes from data/marriage.json, so a page can never disagree with a chart.
const F=require("fs");
const MON={en:"January February March April May June July August September October November December".split(" ")};MON.hi=MON.en;
const T={en:{pl:"Planet",deg:"Place in its sign",part:"Part",nav:"Navamsha sign",nh:"Navamsha house",note:"Condition there",cond:{debilitated:"Debilitated",exalted:"Exalted",own:"Own sign",vargottama:"Vargottama",other:"Ordinary"},
  line:"Line",found:"What the chart shows",mark:"Mark",s:["Needs care","Mixed","Supports"],l:["1. House 7","2. Lord of house 7","3. Venus","4. Jupiter","5. House 7 from the Moon","6. Navamsha","7. House 2 from the Upapada"],
  sit:"Inside",see:"Looking",none:"none",house:"house",r:{"-1":"weak",0:"middle",1:"strong"},birthlord:"Lord of birth house 7",navlord:"Lord of Navamsha house 7",
  period:"Mahadasha and antardasha",from:"From",to:"To",jup:"Jupiter passes",why:"Why Jupiter counts",sgn:"This is a trine from the lord's birth sign.",ngn:"This is a trine from the lord's Navamsha sign.",both:"Both reasons are present.",
  count:"Counted from",h:"House of Mars",dosha:"Mangal dosha",yes:"Yes",no:"No",cf:{rising:"Rising sign",Moon:"Moon",Venus:"Venus"},
  role:"Links with marriage",
  order:"Order",degree:"Degrees in its sign",name:"Role",vote:"Vote",votes:["Birth chart","Navamsha","Time"],ans:"Answer",sign:"Sign",year:"Dates",jtr:"Jupiter in",person:"Person",lord:"Lord",step:"Step"},
 hi:{pl:"Planet",deg:"Sign mein kitne degree par",part:"Hissa",nav:"Navamsha sign",nh:"Navamsha house",note:"Wahan ki haalat",cond:{debilitated:"Debilitated",exalted:"Exalted",own:"Own sign",vargottama:"Vargottama",other:"Normal"},
  line:"Line",found:"Chart mein kya mila",mark:"Mark",s:["Dhyan chahiye","Mixed","Support"],l:["1. House 7","2. House 7 ka lord","3. Shukra","4. Guru","5. Chandra se house 7","6. Navamsha","7. Upapada se house 2"],
  sit:"Andar",see:"Nazar",none:"koi nahi",house:"house",r:{"-1":"weak",0:"middle",1:"strong"},birthlord:"Kundli ke house 7 ka lord",navlord:"Navamsha ke house 7 ka lord",
  period:"Mahadasha aur antardasha",from:"Kab se",to:"Kab tak",jup:"Guru ka transit",why:"Guru kyun gina gaya",sgn:"Yeh lord ke kundli wale sign se trine hai.",ngn:"Yeh lord ke Navamsha sign se trine hai.",both:"Dono reason maujood hain.",
  count:"Kahan se gina",h:"Mangal ka house",dosha:"Mangal dosha",yes:"Haan",no:"Nahi",cf:{rising:"Lagna",Moon:"Chandra",Venus:"Shukra"},
  role:"Shaadi se link",
  order:"Number",degree:"Sign mein degree",name:"Role",vote:"Vote",votes:["Kundli","Navamsha","Time"],ans:"Answer",sign:"Sign",year:"Dates",jtr:"Guru kahan",person:"Naam",lord:"Lord",step:"Step"}};
module.exports=(M,file=__dirname+"/../data/marriage.json")=>{const J=JSON.parse(F.readFileSync(file)),hi=M.P.Sun==="Surya",L=hi?"hi":"en",t=T[L],P=M.P,R=M.R,row=M.row,D={};
 const dt=s=>{const [y,m,d]=s.split("-").map(Number);return `${d} ${MON[L][m-1]} ${y}`;},cap=s=>s[0].toUpperCase()+s.slice(1);
 const DM=x=>{const d=Math.floor(x),m=Math.floor((x-d)*60+1e-6);return `${d}° ${String(m).padStart(2,"0")}′`;};
 const mk=v=>`**${t.s[v+1]}**`,ls=a=>a.length?a.map(p=>P[p]).join(", "):t.none,and=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+(hi?" aur ":" and ")+a[a.length-1],nm=a=>and(a.map(p=>P[p])),
 look=h=>hi?`Sign ${R[h.sign]} hai. ${h.sit.length?`Andar ${nm(h.sit)} ${h.sit.length>1?"hain":"hai"}.`:"Andar koi planet nahi hai."} ${h.see.length?`${nm(h.see)} ki nazar hai.`:"Kisi planet ki nazar nahi hai."}`
  :`The sign is ${R[h.sign]}. ${h.sit.length?`${nm(h.sit)} ${h.sit.length>1?"sit":"sits"} here.`:"No planet sits here."} ${h.see.length?`${nm(h.see)} ${h.see.length>1?"look":"looks"} at it.`:"No planet looks at it."}`;
 const cond=(n,x,so)=>{const G={Sun:[[4],0],Moon:[[3],1],Mars:[[0,7],9],Mercury:[[2,5],5],Jupiter:[[8,11],3],Venus:[[1,6],11],Saturn:[[9,10],6]}[n],a=[];if(G){if(G[1]===x)a.push(t.cond.exalted);else if((G[1]+6)%12===x)a.push(t.cond.debilitated);else if(G[0].includes(x))a.push(t.cond.own);}if(so===x)a.push(t.cond.vargottama);return a.join(", ")||t.cond.other;};
 const V={"7th lord":"is the lord of house 7","in 7":"sits in house 7","sees 7":"looks at house 7",ruler:"is a natural ruler","2nd lord":"is the lord of house 2","sign lord of 7L":"owns the birth sign that holds the lord of house 7","D9 sign lord of 7L":"owns the Navamsha sign that holds the lord of house 7","with 7L":"sits with the lord of house 7"};
 const VH={"7th lord":"house 7 ka lord hai","in 7":"house 7 mein baitha hai","sees 7":"house 7 ko dekhta hai",ruler:"natural ruler hai","2nd lord":"house 2 ka lord hai","sign lord of 7L":"us sign ka lord hai jahan house 7 ka lord baitha hai","D9 sign lord of 7L":"house 7 ke lord ke Navamsha sign ka lord hai","with 7L":"house 7 ke lord ke saath baitha hai"};
 const sen=a=>hi?"Yeh "+and(a.map(x=>VH[x]))+".":"It "+and(a.map(x=>V[x]))+".";
 for(const [k,v] of Object.entries(J)){if(k[0]==="_")continue;const S=M.score[k];const so=Object.fromEntries(S.planets.map(p=>[p.p,p]));
  D["nav_"+k]=()=>[row([t.pl,t.deg,t.part,t.nav,t.nh,t.note]),...S.planets.map(p=>{const n=v.nav[p.p],deg=v.lon[p.p]%30;return row([P[p.p],`${R[p.sign]} ${DM(deg)}`,Math.floor(deg*9/30)+1,R[n[0]],n[1],cond(p.p,n[0],p.sign)]);})];
  const c=v.card,q=v.l7,state=w=>hi?{debilitated:"debilitated hai",exalted:"exalted hai",own:"own sign mein hai",vargottama:"vargottama hai",other:"normal hai"}[w]:{debilitated:"is debilitated",exalted:"is exalted",own:"is in its own sign",vargottama:"is vargottama",other:"is ordinary"}[w],
  d9=hi?`Kundli ke house 7 ka lord ${P[q]} yahan ${R[v.l7nav]} mein ${state(c.d9[0][0])}. Navamsha ke house 7 ka lord ${P[c.d9[1]]} ${R[v.nav[c.d9[1]][0]]} mein ${state(c.d9[2][0])}.`:`${P[q]}, the lord of house 7 at birth, ${state(c.d9[0][0])}. It falls in ${R[v.l7nav]}. ${P[c.d9[1]]}, the lord of house 7 in the Navamsha, ${state(c.d9[2][0])}. It falls in ${R[v.nav[c.d9[1]][0]]}.`;
  const pl=p=>hi?`${P[p]} house ${so[p].house} mein, ${R[so[p].sign]} sign mein hai. Yeh ${so[p].res} hai.`:`${P[p]} sits in house ${so[p].house} in ${R[so[p].sign]}. It is ${so[p].res}.`;
  D["card_"+k]=()=>[row([t.line,t.found,t.mark]),row([t.l[0],look(c.h7),mk(c.h7.v)]),row([t.l[1],pl(q),mk(c.l7[1])]),row([t.l[2],pl("Venus"),mk(c.ven)]),row([t.l[3],pl("Jupiter"),mk(c.jup)]),row([t.l[4],look(c.moon),mk(c.moon.v)]),row([t.l[5],d9,mk(c.d9[3])]),row([t.l[6],look(c.ul2),mk(c.ul2.v)])];
  D["win_"+k]=()=>[row([t.period,t.from,t.to,t.jup,t.why]),...v.win.filter(w=>w[2]<(v.winend||"2032-12-31")).map(w=>row([`${P[w[0]]}, ${P[w[1]]}`,dt(w[2]),dt(w[3]),R[w[5]],w[6]&&w[7]?t.both:w[6]?t.sgn:t.ngn]))];
  D["win3_"+k]=()=>[row([t.period,t.from,t.to,t.jup,t.why]),...v.win.filter(w=>w[2]<"2029-01-01").map(w=>row([`${P[w[0]]}, ${P[w[1]]}`,dt(w[2]),dt(w[3]),R[w[5]],w[6]&&w[7]?t.both:w[6]?t.sgn:t.ngn]))];
  D["rel_"+k]=()=>[row([t.pl,t.role]),...Object.entries(v.rel).map(([p,a])=>row([P[p],sen(a)]))];
  D["ads_"+k]=()=>[row([t.period,t.from,t.to,t.role]),...v.ads.filter(a=>a[3]>"2026-12-22"&&a[2]<"2033-01-01").map(a=>row([`${P[a[0]]}, ${P[a[1]]}`,dt(a[2]),dt(a[3]),v.rel[a[1]]?sen(v.rel[a[1]]):hi?"Koi link nahi hai.":"It has no link."]))];
  D["mars_"+k]=()=>[row([t.count,t.h,t.dosha]),...Object.entries(v.mars.h).map(([f,h])=>row([t.cf[f],h,v.mars.has.includes(f)?t.yes:t.no]))];
  D["dk_"+k]=()=>[row([t.order,t.pl,t.degree]),...v.dkdeg.map((x,i)=>row([i+1,P[x[0]],DM(x[1])]))];}
 // the pratyantar dashas for the client consultations
 for(const [k,v] of Object.entries(J)){if(k[0]==="_"||!v.dasha)continue;D["inner_"+k]=()=>[row(["Antardasha","Pratyantar dasha",t.from,t.to]),...v.dasha.pd.slice(0,8).map(x=>row([P[x[1]],P[x[2]],dt(x[3]),dt(x[4])]))];}
 D.jupiter=()=>[row([t.jtr,t.from,t.to]),...J._go.Jupiter.map(a=>row([R[a[0]],dt(a[1]),dt(a[2])]))];
 D.saturn=()=>[row([hi?"Shani kahan":"Saturn in",t.from,t.to]),...J._go.Saturn.map(a=>row([R[a[0]],dt(a[1]),dt(a[2])]))];
 return D;};
