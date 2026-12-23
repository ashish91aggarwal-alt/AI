// Tables of the children course, printed with "%data <name>". Every number comes from data/child.json, so a page can never disagree with a chart.
const F=require("fs"),MON="January February March April May June July August September October November December".split(" ");
const SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split(" "),LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" ");
const FR={Sun:"Moon Mars Jupiter",Moon:"Sun Mercury",Mars:"Sun Moon Jupiter",Mercury:"Sun Venus",Jupiter:"Sun Moon Mars",Venus:"Mercury Saturn",Saturn:"Mercury Venus"};
const EN={Sun:"Venus Saturn",Moon:"",Mars:"Mercury",Mercury:"Moon",Jupiter:"Mercury Venus",Venus:"Sun Moon",Saturn:"Sun Moon Mars"};
const NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",");
const T={en:{pl:"Planet",deg:"Place in its sign",part:"Part",from:"Counting starts from",sg:"D7 sign",h:"D7 house",cond:"Condition there",rise:"Rising sign",st:{exalted:"Exalted",own:"Own sign",debilitated:"Debilitated",other:"Ordinary"},
 line:"Line",found:"What the chart shows",mark:"Mark",w:"Weight",pts:"Points",total:"Total",l:["1. Lord of house 5","2. House 5","3. Jupiter","4. House 5 from the Moon"],z:["1. D7 rising sign","2. Its lord","3. House 5 of D7","4. Its lord"],
 vote:"Vote",yes:"Yes",no:"No",period:"Mahadasha and antardasha",a:"From",b:"To",role:"Link with children",jup:"Jupiter passes",why:"What Jupiter touches",sat:"Saturn also touches",
 order:"Order",name:"Role",roles:["Atmakaraka","Amatyakaraka","Bhratrikaraka","Matrikaraka","Putrakaraka","Gnatikaraka","Darakaraka"],d:"Degrees in its sign",
 h5:"House 5",l5:"The lord of house 5",both:"Both of them",test:"What we compare",res:"What we find",line2:"Difficult line",pc:"Out of 100 charts"},
hi:{pl:"Planet",deg:"Sign mein kitne degree par",part:"Hissa",from:"Ginti kahan se",sg:"D7 sign",h:"D7 house",cond:"Wahan ki haalat",rise:"Lagna",st:{exalted:"Exalted",own:"Own sign",debilitated:"Debilitated",other:"Normal"},
 line:"Line",found:"Chart mein kya mila",mark:"Mark",w:"Weight",pts:"Points",total:"Total",l:["1. House 5 ka lord","2. House 5","3. Guru","4. Chandra se house 5"],z:["1. D7 ka Lagna","2. Uska lord","3. D7 ka house 5","4. Uska lord"],
 vote:"Vote",yes:"Yes",no:"No",period:"Mahadasha aur antardasha",a:"Kab se",b:"Kab tak",role:"Bachche ke topic se link",jup:"Guru ka transit",why:"Guru kise dekhta hai",sat:"Shani bhi dekhta hai",
 order:"Number",name:"Role",roles:["Atmakaraka","Amatyakaraka","Bhratrikaraka","Matrikaraka","Putrakaraka","Gnatikaraka","Darakaraka"],d:"Sign mein degree",
 h5:"House 5",l5:"House 5 ka lord",both:"Dono ko",test:"Kya compare kiya",res:"Kya mila",line2:"Mushkil line",pc:"100 charts mein se"}};
module.exports=(M,dir=__dirname+"/../data")=>{const J=JSON.parse(F.readFileSync(dir+"/child.json")),CH=JSON.parse(F.readFileSync(dir+"/charts.json")),hi=M.P.Sun==="Surya",t=T[hi?"hi":"en"],P=M.P,R=M.R,row=M.row,D={};
 const dt=s=>{const [y,m,d]=s.split("-").map(Number);return `${d} ${MON[m-1]} ${y}`;},DM=x=>{const m=Math.floor(x*60+1e-6);return `${Math.floor(m/60)}° ${String(m%60).padStart(2,"0")}′`;};
 const and=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+(hi?" aur ":" and ")+a[a.length-1],nm=a=>and(a.map(p=>P[p])),sg=n=>n>0?"+"+n:n<0?"−"+-n:"0",cap=s=>s[0].toUpperCase()+s.slice(1),the=p=>hi?P[p]:/^(Sun|Moon)$/.test(p)?"the "+P[p]:P[p];
 const look=(h,see=true)=>hi?`Sign ${R[h.sign]} hai. ${h.sit.length?`Andar ${nm(h.sit)} ${h.sit.length>1?"hain":"hai"}.`:"Andar koi planet nahi hai."}${see?h.see.length?` ${nm(h.see)} ki nazar hai.`:" Kisi planet ki nazar nahi hai.":""}`
  :`The sign is ${R[h.sign]}. ${h.sit.length?`${cap(and(h.sit.map(the)))} ${h.sit.length>1?"sit":"sits"} here.`:"No planet sits here."}${see?h.see.length?` ${cap(and(h.see.map(the)))} ${h.see.length>1?"look":"looks"} at it.`:" No planet looks at it.":""}`;
 const V=hi?{lord5:"house 5 ka lord hai",in5:"house 5 mein baitha hai",sees5:"house 5 ko dekhta hai",ruler:"bachchon ka natural ruler hai",d7lord:"D7 ke Lagna ka lord hai",d7lord5:"D7 ke house 5 ka lord hai",d7in5:"D7 ke house 5 mein baitha hai",with5:"house 5 ke lord ke saath baitha hai"}
  :{lord5:"is the lord of house 5",in5:"sits in house 5",sees5:"looks at house 5",ruler:"is the natural ruler of children",d7lord:"is the lord of the D7 rising sign",d7lord5:"is the lord of house 5 in D7",d7in5:"sits in house 5 of D7",with5:"sits with the lord of house 5"};
 const sen=a=>(hi?"Yeh ":"It ")+and(a.map(x=>V[x]))+".";
 for(const [k,v] of Object.entries(J)){if(k[0]==="_")continue;const S=Object.fromEntries(M.score[k].planets.map(p=>[p.p,p])),L0=v.lon.rising;
  const st=(p,s)=>{const G={Sun:[[4],0],Moon:[[3],1],Mars:[[0,7],9],Mercury:[[2,5],5],Jupiter:[[8,11],3],Venus:[[1,6],11],Saturn:[[9,10],6]}[p];return !G?t.st.other:G[1]===s?t.st.exalted:(G[1]+6)%12===s?t.st.debilitated:G[0].includes(s)?t.st.own:t.st.other;};
  const start=s=>s%2===0?s:(s+6)%12,line=(n,l,z,c)=>{const s=Math.floor(l/30),d=l%30;return row([n,`${R[s]} ${DM(d)}`,Math.floor(d*7/30)+1,R[start(s)],R[z],...c]);};
  D["d7_"+k]=()=>[row([t.pl,t.deg,t.part,t.from,t.sg,t.h,t.cond]),line(t.rise,L0,v.zL,[1,""]),...[...SEVEN,"Rahu","Ketu"].map(p=>line(P[p],v.lon[p],v.z[p],[(v.z[p]-v.zL+12)%12+1,st(p,v.z[p])]))];
  const pl=p=>hi?`${P[p]} house ${S[p].house} mein, ${R[S[p].sign]} sign mein hai. Yeh ${S[p].res} hai.`:`${cap(the(p))} sits in house ${S[p].house} in ${R[S[p].sign]}. It is ${S[p].res}.`;
  const zl=q=>hi?`${P[q.p]} ${R[q.sign]} mein, house ${q.house} mein hai. Haalat: ${t.st[q.state].toLowerCase()}.`:`${cap(the(q.p))} is in ${R[q.sign]} in house ${q.house}. ${{exalted:"It is exalted.",own:"It is in its own sign.",debilitated:"It is debilitated.",other:"Its sign is ordinary."}[q.state]}`;
  const tab=(names,rows,tot,yes)=>[row([t.line,t.found,t.mark,t.w,t.pts]),...rows.map((r,i)=>row([names[i],r[0],sg(r[1]),"× "+r[2],sg(r[1]*r[2])])),row([`**${t.total}**`,`**${t.vote}: ${yes?t.yes:t.no}**`,"","",`**${sg(tot)}**`])];
  D["card_"+k]=()=>tab(t.l,[[pl(v.l5),v.l5v,3],[look(v.h5),v.h5.v,2],[pl("Jupiter"),v.jup,2],[look(v.m5),v.m5.v,1]],v.t1,v.v1);
  D["d7card_"+k]=()=>tab(t.z,[[look(v.zr,false),v.zr.v,1],[zl(v.zrl),v.zrl.v,2],[look(v.zf,false),v.zf.v,1],[zl(v.zfl),v.zfl.v,2]],v.t2,v.v2);
  D["ck_"+k]=()=>[row([t.order,t.pl,t.d,t.name]),...v.ck.map((x,i)=>row([i+1,P[x[0]],DM(x[1]),t.roles[i]]))];
  D["rel_"+k]=()=>[row([t.pl,t.role]),...Object.entries(v.rel).map(([p,a])=>row([P[p],sen(a)]))];
  D["ads_"+k]=()=>[row([t.period,t.a,t.b,t.role]),...v.ads.filter(a=>a[3]>"2026-12-22"&&a[2]<"2033-01-01").map(a=>row([`${P[a[0]]}, ${P[a[1]]}`,dt(a[2]),dt(a[3]),v.rel[a[1]]?sen(v.rel[a[1]]):hi?"Koi link nahi hai.":"It has no link."]))];
  D["win_"+k]=()=>[row([t.period,t.a,t.b,t.jup,t.why,t.sat]),...v.win.filter(w=>w[2]<"2030-12-31").map(w=>row([`${P[w[0]]}, ${P[w[1]]}`,dt(w[2]),dt(w[3]),R[w[5]],w[6].length>1?t.both:t[w[6][0]],w[7]?(hi?"Haan":t.yes):hi?"Nahi":t.no]))];
  D["life_"+k]=()=>{const b=CH[k].birth.match(/(\d+)\/(\d+)\/(\d+)/),by=+b[3]+(+b[2]-1)/12;return [row([t.period,t.a,t.b]),...v.ads.filter((a,i,A)=>!i||A[i-1][0]!==a[0]).map((a,i,A)=>row([P[a[0]],dt(a[2]),A[i+1]?dt(A[i+1][2]):""])).filter((r,i)=>i<5)];};
  // Tables for the client chapters: the planets of a birth chart, the birth star and the first dasha, the antardashas by hand, and the sky on the reading date.
  const Y={Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17},DO=Object.keys(Y),ALL=[...SEVEN,"Rahu","Ketu"],
   ymd=y=>{let d=Math.round(y*360);const a=Math.floor(d/360),b=Math.floor(d%360/30);d%=30;return hi?`${a} saal, ${b} mahine, ${d} din`:`${a} ${a===1?"year":"years"}, ${b} ${b===1?"month":"months"}, ${d} ${d===1?"day":"days"}`;},
   Ls=v.lagna,hs=s=>(s-Ls+12)%12+1,sL=p=>Math.floor(v.lon[p]/30),fromMoon=s=>(s-sL("Moon")+12)%12+1;
  D["plan_"+k]=()=>[row([t.pl,t.deg,"House",hi?"Kis house ka lord":"Lord of",hi?"Strength":"Strength"]),row([t.rise,`${R[Ls]} ${DM(L0%30)}`,1,"",""]),...ALL.map(p=>{const own=[...Array(12).keys()].filter(i=>LORD[(Ls+i)%12]===p).map(i=>i+1);return row([P[p],`${R[sL(p)]} ${DM(v.lon[p]%30)}`,hs(sL(p)),own.length?(own.length>1?(hi?"houses ":"houses "):"house ")+and(own):"",S[p]&&S[p].res?S[p].res:""]);})];
  D["star_"+k]=()=>{const a=v.lon.Moon,w=40/3,n=Math.floor(a/w),done=a-n*w,L=DO[n%9],left=(w-done)/w;return [row(hi?["Step","Result"]:["Step","Result"]),
   row([hi?"Chandra ki jagah, Aries ke start se":"Place of the Moon, counted from the start of Aries",`${DM(a)}`]),row([hi?"Birth star, aur uska lord":"Birth star and its lord",`${NAK[n]}, ${P[L]}`]),
   row([hi?"Is star mein Chandra kitna chal chuka hai":"Part of this star that the Moon has crossed",hi?`${DM(done)}, poore 13° 20′ mein se`:`${DM(done)} of 13° 20′`]),row([hi?"Kitna hissa baaki hai":"Part that is left",`${(left*100).toFixed(1)} ${hi?"percent":"per cent"}`]),
   row([hi?`${P[L]} ki dasha poori kitni hoti hai`:`Full dasha of ${P[L]}`,`${Y[L]} ${hi?"saal":"years"}`]),row([hi?"Birth par kitni dasha baaki thi":"Dasha that was left at birth",ymd(Y[L]*left)])];};
  D["antar_"+k]=()=>{const now=v.ads.find(a=>a[2]<="2026-12-22"&&a[3]>"2026-12-22")[0],i=DO.indexOf(now),A=v.ads.filter(a=>a[0]===now);return [row(["Antardasha",hi?"Ginti":"Sum",hi?"Kitni lambi":"Length",t.a]),...A.map(a=>row([P[a[1]],`${Y[now]} × ${Y[a[1]]} ÷ 120`,ymd(Y[now]*Y[a[1]]/120),dt(a[2])]))];};
  const ASP={Mars:[4,7,8],Jupiter:[5,7,9],Saturn:[3,7,10],Rahu:[],Ketu:[]},go=(h,name)=>()=>{const tgt=(Ls+h-1)%12,l=LORD[tgt],ls=sL(l),w=(p,s,to)=>s===to?"in":(ASP[p]||[7]).includes((to-s+12)%12+1)?"see":"";
   return [row([t.pl,hi?"Aasmaan mein kahan":"Place in the sky",hi?"Lagna se house":"House from the rising sign",hi?"Chandra se house":"House from the Moon",hi?"Is question se link":"Link with this question"]),...ALL.map(p=>{const s=Math.floor(J._sky[p]/30),a=w(p,s,tgt),b=w(p,s,ls),x=[];
    if(a)x.push(hi?(a==="in"?`Yeh house ${h} mein hai.`:`Yeh house ${h} ko dekhta hai.`):a==="in"?`It is in house ${h}.`:`It looks at house ${h}.`);
    if(b)x.push(p===l&&b==="in"?(hi?`Yeh house ${h} ka lord hai, aur apni birth wali jagah par hai.`:`It is the lord of house ${h}, back at its birth place.`):hi?(b==="in"?`Yeh birth ke ${P[l]} ke upar hai, jo house ${h} ka lord hai.`:`Yeh birth ke ${P[l]} ko dekhta hai, jo house ${h} ka lord hai.`):b==="in"?`It passes over ${the(l)} of the birth chart, the lord of house ${h}.`:`It looks at ${the(l)} of the birth chart, the lord of house ${h}.`);
    return row([P[p],`${R[s]} ${DM(J._sky[p]%30)}`,hs(s),fromMoon(s),x.join(" ")||(hi?"Koi link nahi hai.":"It has no link.")]);})];};
  D["gochar_"+k]=go(5);D["gochar7_"+k]=go(7);
 }
 const rel=(a,b)=>a===b?0:FR[a].split(" ").includes(b)?1:EN[a].split(" ").includes(b)?-1:0,RW=hi?{1:"friend","-1":"enemy",0:"neutral"}:{1:"friend","-1":"enemy",0:"neutral"};
 D.bond=null;delete D.bond;
 const pair=(a,b)=>{const x=J[a],y=J[b],so=(v,p)=>Math.floor(v.lon[p]/30),n=v=>Math.floor(v.lon.Moon/(360/27)),dist=(p,q)=>(q-p+12)%12+1,sd=(n(y)-n(x)+27)%27+1,l1=LORD[x.lagna],l5=x.l5,A=cap(a),B=cap(b);
  const fr=l1===l5?(hi?`Dono ka ek hi lord hai, ${P[l1]}.`:`One planet, ${P[l1]}, owns both.`):hi?`${P[l1]} ke liye ${P[l5]} ${RW[rel(l1,l5)]} hai, aur ${P[l5]} ke liye ${P[l1]} ${RW[rel(l5,l1)]} hai.`:`For ${P[l1]}, ${P[l5]} is ${rel(l1,l5)?"a "+(rel(l1,l5)>0?"friend":"enemy").replace("enemy","enemy"):"neutral"}. For ${P[l5]}, ${P[l1]} is ${rel(l5,l1)?(rel(l5,l1)>0?"a friend":"an enemy"):"neutral"}.`.replace("a enemy","an enemy");
  return [row([t.test,t.res]),
   row([hi?`${A}: house 1 aur house 5 ke lords`:`${A}: lords of houses 1 and 5`,fr]),
   row([hi?`${A} ke Lagna se ${B} ka Lagna`:`Rising sign of ${B} from ${A}`,hi?`${R[x.lagna]} se ${R[y.lagna]} tak ginti ${dist(x.lagna,y.lagna)} hai.`:`The count from ${R[x.lagna]} to ${R[y.lagna]} is ${dist(x.lagna,y.lagna)}.`]),
   row([hi?`${A} ke Chandra se ${B} ka Chandra`:`Moon sign of ${B} from ${A}`,hi?`${R[so(x,"Moon")]} se ${R[so(y,"Moon")]} tak ginti ${dist(so(x,"Moon"),so(y,"Moon"))} hai.`:`The count from ${R[so(x,"Moon")]} to ${R[so(y,"Moon")]} is ${dist(so(x,"Moon"),so(y,"Moon"))}.`]),
   row([hi?`${A} ke nakshatra se ${B} ka nakshatra`:`Birth star of ${B} from ${A}`,hi?`${NAK[n(x)]} se ${NAK[n(y)]} tak ginti ${sd} hai.`:`The count from ${NAK[n(x)]} to ${NAK[n(y)]} is ${sd}.`])];};
 const K=Object.keys(J).filter(k=>k[0]!=="_");for(const a of K)for(const b of K)if(a!==b)D[`bond_${a}_${b}`]=()=>pair(a,b);
 D.dots=()=>[row([hi?"Naam":"Person",hi?"House 5 mein Guru ke points":"Jupiter's points in house 5",hi?"Guru se paanchve sign mein":"In the fifth sign from Jupiter",hi?"House 5 ka total":"Total of house 5"]),...["pooja","rahul","manoj","farhan","zoya"].filter(k=>J[k]).map(k=>row([cap(k),J[k].jb5,J[k].jbj,J[k].sav5]))];
 D.jupiter=()=>[row([hi?"Guru kahan":"Jupiter in",t.a,t.b]),...J._go.Jupiter.map(a=>row([R[a[0]],dt(a[1]),dt(a[2])]))];
 D.saturn=()=>[row([hi?"Shani kahan":"Saturn in",t.a,t.b]),...J._go.Saturn.map(a=>row([R[a[0]],dt(a[1]),dt(a[2])]))];
 try{const C=JSON.parse(F.readFileSync(__dirname+"/../data/count.json")).percent,Q=hi?
  [["h5_hard_touch","House 5 ko koi hard planet touch karta hai."],["few","House 5 mein Taurus, Leo, Virgo ya Scorpio hai."],["jup_weak","Guru weak hai."],["l5_weak","House 5 ka lord weak hai."],["l5_6812","House 5 ka lord house 6, 8 ya 12 mein hai."],["node5","House 5 mein Rahu ya Ketu hai."],["sat5","Shani house 5 mein hai ya use dekhta hai."],["any_hard","Upar ki pehli paanch lines mein se kam se kam ek hai."]]
  :[["h5_hard_touch","A hard planet touches house 5."],["few","House 5 is Taurus, Leo, Virgo or Scorpio."],["jup_weak","Jupiter is weak."],["l5_weak","The lord of house 5 is weak."],["l5_6812","The lord of house 5 is in house 6, 8 or 12."],["node5","Rahu or Ketu sits in house 5."],["sat5","Saturn sits in house 5 or looks at it."],["any_hard","At least one of the first five lines is present."]];
  D.count=()=>[row([t.line2,t.pc]),...Q.map(([a,b])=>row([b,C[a]]))];}catch(e){}
 return D;};
