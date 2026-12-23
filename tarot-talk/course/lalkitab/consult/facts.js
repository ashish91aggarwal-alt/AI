// Tables for the client consultations, all worked out from the birth details in people.json: making the chart, planet of fortune, periods, transits.
// words.js adds them to %data:  made_sunita  fortune_sunita  periods_sunita  transits_sunita  years_sunita_3
const fs=require("fs"),path=require("path"),L=require("../lk"),J=f=>JSON.parse(fs.readFileSync(path.join(__dirname,f)));
const people=J("people.json"),charts=J("charts.json"),now=J("now.json"),TODAY=people._today;delete people._today;
const SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const MO="January February March April May June July August September October November December".split(" ");
// houses from the Moon: basic course, chapter on transits (Kalaprakasika 36; Rahu follows Saturn, Phaladeepika 26)
const KIND={Jupiter:n=>[2,5,7,9,11].includes(n)?"good":"mild",Saturn:n=>[3,6,11].includes(n)?"good":[1,2,12].includes(n)?"long":[4,8].includes(n)?"care":"middle",Rahu:n=>[3,6,11].includes(n)?"good":"middle"};
const T={en:{house:"House",sign:"Sign in the birth chart",planets:"Planets with their degrees",none:"Empty",tested:"Tested planet",cond:"Condition",foes:"Enemies near it",clean:"Clean?",yes:"Yes",no:"No",nobody:"None",
  clock:"Clock",planet:"Planet",time:"Time",birthp:"At birth it sits in",main35:"35 year cycle, main period",in35:"35 year cycle, inner part",throne:"Throne of the running year",month:"Month of the result",maind:"Main dasha of the basic course",ind:"Inner dasha of the basic course",
  yr:(a,b)=>a===b?`Running year ${a}`:`Running years ${a} to ${b}`,to:"to",emptyThrone:"House 1 is empty",hs:n=>`House ${n}`,now:"Sign today",moon:"House from the Moon",asc:"House from the rising sign",mean:"What the basic course says",until:"Next change of sign",
  k:{good:{Jupiter:"It supports money, learning and relationships.",Saturn:"Hard work gives a good result.",Rahu:"New ways bring a gain."},mild:"It is a mild period that needs effort.",long:"It is a long time of responsibility.",care:"Home, health and rest need care.",middle:"It is a middle period with patience and rules."},
  chg:(d,s)=>`On ${d} it goes to ${s}.`,run:"Running year",king:"Throne",work:"House",strong:"Strong planets",weak:"Debilitated planets",and:" and "},
 hi:{house:"House",sign:"Birth chart ka sign",planets:"Planets aur unki degree",none:"Khaali",tested:"Test kiya planet",cond:"Condition",foes:"Paas ke enemies",clean:"Clean hai?",yes:"Haan",no:"Nahi",nobody:"Koi nahi",
  clock:"Clock",planet:"Planet",time:"Time",birthp:"Birth mein kahan hai",main35:"35 year cycle, main period",in35:"35 year cycle, andar ka part",throne:"Running year ka throne",month:"Result ka mahina",maind:"Basic course ki main dasha",ind:"Basic course ki antardasha",
  yr:(a,b)=>a===b?`Running year ${a}`:`Running year ${a} se ${b}`,to:"se",emptyThrone:"House 1 khaali hai",hs:n=>`House ${n}`,now:"Aaj ka sign",moon:"Chandra se house",asc:"Rising sign se house",mean:"Basic course kya kehta hai",until:"Agla sign kab",
  k:{good:{Jupiter:"Paise, padhai aur rishton ko support milta hai.",Saturn:"Mehnat ka achha result milta hai.",Rahu:"Naye tareeke se fayda hota hai."},mild:"Yeh halka time hai, jisme mehnat chahiye.",long:"Yeh responsibility ka lamba time hai.",care:"Ghar, health aur aaram ka dhyan rakhiye.",middle:"Yeh beech ka time hai, jisme patience aur rules chahiye."},
  chg:(d,s)=>`${d} ko ${s} mein jaata hai.`,run:"Running year",king:"Throne",work:"House",strong:"Strong planets",weak:"Debilitated planets",and:" aur "}};
const day=s=>{const [y,m,d]=s.split("-").map(Number);return `${d} ${MO[m-1]} ${y}`;};
const age=n=>{const [y,m,d]=people[n],[Y,M,D]=TODAY.split("-").map(Number);return Y-y-(M<m||M===m&&D<d?1:0);};
const ruler=y=>{let t=0;const r=(y-1)%35+1;for(const [p,k] of L.CYCLE){if(r<=t+k){const a=y-(r-t)+1,i=Math.floor((r-t-1)*3/k),part=k/3;return {p,a,b:a+k-1,part:L.THIRD[p].split(" ")[i],k};}t+=k;}};
const inner=(n,r)=>{const [by,bm,bd]=people[n],at=(m,back)=>new Date(Date.UTC(by+r.a-1,bm-1+m,bd-back)).toISOString().slice(0,10);for(let i=0;i<3;i++)if(TODAY<=at((i+1)*4*r.k,1))return {p:L.THIRD[r.p].split(" ")[i],from:at(i*4*r.k,0),to:at((i+1)*4*r.k,1)};};
const fortune=S=>{const rows=[],st=k=>L.FORT.flatMap(h=>L.at(S,h).filter(p=>k==="best"?L.BEST[p].includes(h):!L.BEST[p].includes(h)&&L.marks(p,h).some(m=>m==="own"||m==="fixed")));
 for(const k of ["best","home"])for(const p of st(k)){const e=L.P9.filter(q=>q!==p&&L.rel(p,q)==="enemy"&&(S[q]===S[p]||L.seers(S,S[p]).includes(S[q])));rows.push([p,e]);if(!e.length)return {p,rows};}return {p:null,rows};};
const facts=(lang,N,signs,X)=>{const t=T[lang],D={},row=a=>"| "+a.join(" | ")+" |",cap=s=>s[0].toUpperCase()+s.slice(1),sent=s=>s.split(/\s+/).length>3?s.replace(/\.$/,"")+".":s,lst=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+t.and+a[a.length-1];
 const cond=(p,h)=>{const m=L.marks(p,h);return m.length?lst(m.map(k=>X.st[k])):X.st[L.rel(p,L.OWNER[h])](N[L.OWNER[h]]);},sg=s=>signs[SG.indexOf(s)];
 for(const [n,c] of Object.entries(charts)){const S=L.teva(c),li=SG.indexOf(c.lagna.sign),mi=SG.indexOf(c.planets.find(p=>p.name==="Moon").sign),[by,bm,bd]=people[n],y=age(n)+1;
  D["made_"+n]=()=>[row([t.house,t.sign,t.planets+"{60}"]),...[...Array(12)].map((_,i)=>{const a=c.planets.filter(p=>p.house===i+1);return row([i+1,signs[(li+i)%12],a.length?a.map(p=>`${N[p.name]} ${Math.floor(p.deg)}°`).join(", "):t.none]);})];
  D["fortune_"+n]=()=>[row([t.tested,t.cond,t.foes,t.clean]),...fortune(S).rows.map(([p,e])=>row([`${N[p]} (${S[p]})`,sent(cap(cond(p,S[p]))),e.length?sent(lst(e.map(q=>N[q]))):t.nobody,e.length?t.no:t.yes]))];
  D["periods_"+n]=()=>{const r=ruler(y),Y=L.yearly(S,y),k=L.at(Y,1),m0=bm-1+Y.Sun-1,ys=by+y-1+Math.floor(m0/12),me=(m0+1)%12,ye=ys+(m0%12===11?1:0),at=p=>`${t.hs(S[p])}`;
   const out=[row([t.clock+"{32}",t.planet,t.time,t.birthp]),row([t.main35,N[r.p],t.yr(r.a,r.b),at(r.p)])];// each part is a third of the period: k years are k times 4 months
   const w=inner(n,r);out.push(row([t.in35,N[w.p],`${day(w.from)} ${t.to} ${day(w.to)}`,at(w.p)]));
   out.push(row([`${t.throne} (${y})`,k.length?sent(lst(k.map(p=>N[p]))):t.emptyThrone+".",`${bd} ${MO[bm-1]} ${by+y-1} ${t.to} ${bd-1} ${MO[bm-1]} ${by+y}`,k.length?[...new Set(k.map(at))].join(", "):t.nobody]),
    row([t.month,`${N.Sun} (${Y.Sun})`,`${bd} ${MO[m0%12]} ${t.to} ${bd-1} ${MO[me]} ${ye}`,at("Sun")]),
    row([t.maind,N[c.md[0]],`${day(c.md[1])} ${t.to} ${day(c.md[2])}`,at(c.md[0])]),row([t.ind,N[c.ad[0][0]],`${day(c.ad[0][1])} ${t.to} ${day(c.ad[0][2])}`,at(c.ad[0][0])]));return out;};
  D["transits_"+n]=()=>[row([t.planet,t.now,t.moon,t.asc,t.mean+"{30}",t.until+"{22}"]),...["Saturn","Jupiter","Rahu"].map(p=>{const s=SG.indexOf(now.planets[p].sign),h=(s-mi+12)%12+1,k=KIND[p](h),nx=now.planets[p].next[0];return row([N[p],signs[s],h,(s-li+12)%12+1,k==="good"?t.k.good[p]:t.k[k],t.chg(day(nx[0]),sg(nx[1]))]);})];
  D[`years_${n}`]=()=>[row([t.run,t.king,t.strong,t.weak]),...[0,1,2,3].map(i=>{const Y=L.yearly(S,y+i),f=x=>L.P9.filter(p=>{const m=L.marks(p,Y[p]);return x==="low"?m.includes("low")&&m.length===1:m.some(k=>k!=="low");}),g=a=>a.length?sent(a.map(p=>`${N[p]} (${Y[p]})`).join(", ")):t.nobody,k=L.at(Y,1);return row([y+i,k.length?sent(lst(k.map(p=>N[p]))):t.none,g(f("ok")),g(f("low"))]);})];
 }
 return D;};
module.exports={charts,people,now,age,ruler,inner,fortune,facts};
