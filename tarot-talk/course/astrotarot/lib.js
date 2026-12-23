// Tables and page parts of the Astro-Tarot books. facts.js and comps.js in every book folder load this file.
const T=require("./cards"),A=require("./art"),fs=require("fs");
const mod=(n,m)=>((n%m)+m)%m;
const EN={name:c=>require("./names")(c),
 cond:"If this is the condition{36}",mean:"It means",good:"Good side",care:"Hurdle",adv:"Advice",say:"A line for the client",kw:"In short",
 love:"The question is about love",work:"The question is about work",money:"The question is about money",home:"The question is about home",who:"The card shows a person",
 well:"Helpful neighbours",ill:"Opposing neighbours",rev:"The card is reversed",
 pS:p=>`${p} is strong in the birth chart.`,pW:p=>`${p} is weak in the birth chart.`,pD:p=>`The dasha of ${p} is running.`,
 sS:s=>`The rising sign or the Moon is in ${s}.`,sW:p=>`${p}, the lord of this sign, is weak.`,sD:s=>`The dasha planet is in ${s}.`,
 eS:e=>`Three or more planets are in ${e} signs.`,eW:e=>`No planet is in ${/^[aeiou]/.test(e)?"an":"a"} ${e} sign.`,eD:e=>`The dasha planet is in ${/^[aeiou]/.test(e)?"an":"a"} ${e} sign.`,
 zS:"The rising sign, Moon or Sun is in its zone.",zW:"No planet is in its zone.",zD:"The dasha planet is in its zone.",
 nx:n=>`With ${n.replace(/^The /,"the ")}`,legend:"Sources: Book T for the core, the neighbours and the person; Waite for the reversed card; modern practice for topics, chart and pairs.",elcards:e=>`The ace and the court cards of ${e}`,inpart:d=>`A planet of the client is in ${d}`,speaks:n=>`${n} is read together with this card.`,hlist:p=>`This card and the house of ${p}`,srcs:{modern:"Modern practice",trad:"Common tradition"},decs:"The number cards that belong to this card",suit:{W:"Wands",C:"Cups",S:"Swords",P:"Pentacles"},suith:(s,n,h)=>`${s} card in house ${n}, ${h}`,
 two:(a,b,p,q)=>`${a} with ${b.replace(/^The /,"the ")}, or ${p} and ${q} in the dasha`,twice:p=>`${p} runs in both mahadasha and antardasha`,together:a=>a.map((x,i)=>i?x.replace(/^The /,"the "):x).join(" with "),
 pairnote:", a special pair",mainnote:", the main card",whyup:"A card of the same element stands beside it.",whydn:"A card of an opposing element stands beside it.",lordup:"The person has the strength that this card asks for.",lorddn:"The person needs support to use this card.",dashaon:"The subject of this card is active in this period.",wh:["The spread has this","It means","Points"],sup:"Support",pre:"Pressure",el:["fire","earth","air","water"],El:["Fire","Earth","Air","Water"],the:p=>/^(Sun|Moon)$/.test(p)?"The "+p:p,thel:p=>/^(Sun|Moon)$/.test(p)?"the "+p:p,
 f:{planet:"Planet",sign:"Sign",part:"Part of the sign",lord:"Lord of the sign",state:"Planet in this sign",element:"Element",number:"Number",kind:"Kind",zone:"Zone",title:"Old title",cards:"Number cards inside",seat:"Seat of"},
 kinds:{p:"Planet card",s:"Sign card",e:"Element card",n:"Number card",a:"Ace",c:"Court card"},
 dig:{exalted:"exalted",own:"own sign",friend:"friend's sign",neutral:"neutral sign",enemy:"enemy's sign",debilitated:"debilitated"},
 deg:(a,b,s)=>`${a} to ${b} degrees of ${s}`,zone:(a,b)=>`20 degrees of ${a} to 20 degrees of ${b}`,quarter:"No zone in the zodiac",
 src:c=>c[0]==="M"?"Golden Dawn, Book T, Meanings of the Twenty-Two Keys; Waite, Pictorial Key to the Tarot, Part 3, section 3":/[QKNP]$/.test(c.slice(1))?"Golden Dawn, Book T, the Royal Cards; Waite, Pictorial Key to the Tarot, Part 3, section 2":c.slice(1)==="1"?"Golden Dawn, Book T, Of the Aces; Waite, Pictorial Key to the Tarot, Part 3, section 2":"Golden Dawn, Book T, Of the Thirty-Six Decans; Waite, Pictorial Key to the Tarot, Part 3, section 2",
 h:{twop:"Planets",link:"Link",planet:"Planet",card:"Card",word:"In short",sign:"Sign",lord:"Lord",no:"Number",first:"0 to 10 degrees",second:"10 to 20 degrees",third:"20 to 30 degrees",queen:"Card",place:"Place",point:"Point",signcard:"Sign card",numcard:"Number card",court:"Court card",house:"House",topic:"Topic",three:"Three number cards",state:"Condition",step:"Step",own:"Planet card",list:"Card and its key",mean:"Meaning",dig:"Planet's condition in the sign",pc:"Pair of cards",from:"From",to:"To"},
 gi:(p,h)=>`${p} moves through house ${h} from the birth Moon`,
 gt:{list:p=>`${p} in the twelve houses from the birth Moon`,pl:"Planet and sign"},
 rm:{of:p=>`The set of ${p}`,when:"It helps when",measure:"Measure",first:p=>`The four steps lead to ${p}`,node:p=>`${p} leads the mahadasha or the antardasha, and the client describes its subject`,more:p=>`They lead to ${p}, and the result is mixed or hard`,instead:p=>`They lead to ${p}, and the client prefers a gift`,pray:p=>`They lead to ${p}, and the client wants a prayer`,
  swhy:p=>`It turns the good side of ${p} into help for another person.`,gwhy:p=>`These things are connected with ${p}, and giving makes the hand open.`,pwhy:"A short prayer brings the mind to one place.",days:"Do it every day for 40 days.",weeks:"Do it once a week for six weeks.",once:"Do it once or twice in 40 days.",gcare:"Give only a small amount that you already have.",pcare:"A client of another faith uses a prayer of their own faith.",el:e=>`The main card is an ace, a page or an element card of ${e.toLowerCase()}`,elwhy:e=>`The card has no planet, so its element shows the way. This practice uses ${e} in a healthy way.`},
 g:{if:"If this is present",then:"It means",pts:"Points",mark:{"+":"Stronger","~":"Weaker",x:"Cancelled","!":"Please note"},parts:(s,a,b,c)=>`**A planet of the client is in ${s}:** Read ${a} with this card for 0 to 10 degrees, ${b} for 10 to 20 degrees, and ${c} for 20 to 30 degrees.`,kw:"Key words",cond:"Conditions and their meaning",spec:"Special combinations",cards:"The cards of this chapter",ch:"Chapter",pg:"page",
  love:"Love",work:"Work",money:"Money",home:"Home",well:"Neighbours help",ill:"Neighbours oppose",rev:"Reversed",up:"When the support is bigger",dn:"When the pressure is bigger"},
 lagna:"Rising sign",as:(p,l)=>`${p} (read ${l}, the lord of its sign)`,rk:"No card of its own",cont:" ",and:" and ",upto:"to",inn:(d,s)=>`${d} degrees of ${s}`,
 titles:"W2 Dominion|W3 Established Strength|W4 Perfected Work|W5 Strife|W6 Victory|W7 Valour|W8 Swiftness|W9 Great Strength|W10 Oppression|P2 Harmonious Change|P3 Material Works|P4 Earthly Power|P5 Material Trouble|P6 Material Success|P7 Success Unfulfilled|P8 Prudence|P9 Material Gain|P10 Wealth|S2 Peace Restored|S3 Sorrow|S4 Rest from Strife|S5 Defeat|S6 Earned Success|S7 Unstable Effort|S8 Shortened Force|S9 Despair and Cruelty|S10 Ruin|C2 Love|C3 Abundance|C4 Blended Pleasure|C5 Loss in Pleasure|C6 Pleasure|C7 Illusionary Success|C8 Abandoned Success|C9 Material Happiness|C10 Perfected Success",
 elcard:{M0:"Air",M12:"Water",M20:"Fire"},rev2:"reversed"};
const HI=fs.existsSync(__dirname+"/hi.js")?{...EN,...require("./hi.js")(EN)}:EN;
module.exports=lang=>{const X=lang==="hi"?HI:EN,W=require(process.env.KIT||"../kit/lang.js")[lang],P=W.planets,R=W.signs,TX={...T.text("en"),...T.text(lang)},N=X.name,row=a=>"| "+a.join(" | ")+" |";
 const TT=Object.fromEntries(X.titles.split("|").map(x=>[x.split(" ")[0],x.slice(x.indexOf(" ")+1)]));
 const info=c=>{const mp=Object.keys(T.MP).find(k=>T.MP[k]===c);if(mp)return {k:"p",p:mp};const s=T.MS.indexOf(c);if(s>=0)return {k:"s",s};if(c[0]==="M")return {k:"e",e:T.el(c)};const d=T.DEC.find(x=>x.code===c);if(d)return {k:"n",...d};if(c.slice(1)==="1")return {k:"a",e:T.el(c)};return {k:"c",s:T.COURT[c],e:T.el(c)};};
 const facts=c=>{const i=info(c),f=X.f,o=[[f.kind,X.kinds[i.k]]];
  if(i.k==="p")o.push([f.planet,P[i.p]]);
  if(i.k==="s")o.push([f.sign,R[i.s]],[f.lord,P[T.LORD[i.s]]],[f.element,X.El[i.s%4]],[f.cards,[0,1,2].map(k=>N(T.DEC[i.s*3+k].code)).join(", ")]);
  if(i.k==="e"||i.k==="a")o.push([f.element,X.El[i.e]]);
  if(i.k==="a")o.push([f.sign,[0,1,2].map(k=>R[i.e+k*4]).join(", ")]);
  if(i.k==="n")o.push([f.title,TT[c]],[f.planet,`${P[i.planet]}: ${X.dig[T.dig(i.planet,i.sign)]}`],[f.part,X.deg(i.part*10,i.part*10+10,R[i.sign])]);
  if(i.k==="c")o.push(...(i.s===undefined?[[f.element,X.El[i.e]],[f.seat,N(c[0]+"1")],[f.zone,X.quarter]]:[[f.element,X.El[i.e]],[f.zone,X.zone(R[mod(i.s-1,12)],R[i.s])],[f.cards,[-1,0,1].map(k=>N(T.DEC[mod(i.s*3+k,36)].code)).join(", ")]]));
  return o;};
 const chartRows=(c,t)=>{const i=info(c),SG=T.SIGNS;if(i.k==="p"||i.k==="n"){const p=i.k==="p"?i.p:i.planet;return [[`{${p}=strong}`,t.cs],[`{${p}=weak}`,t.cw],[`{dasha=${p}}`,t.da]];}
  if(i.k==="s")return [[`{rising=${SG[i.s]} or Moon@${SG[i.s]}}`,t.cs],[`{${T.LORD[i.s]}=weak} ${X.sW(X.the(P[T.LORD[i.s]])).replace(/\.$/,"")}`,t.cw],[X.sD(R[i.s]).replace(/\.$/,""),t.da]];
  if(i.k==="e"||i.k==="a"||i.s===undefined)return [[X.eS(X.el[i.e]),t.cs],[X.eW(X.el[i.e]),t.cw],[X.eD(X.el[i.e]),t.da]].map(([a,b])=>[a.replace(/\.$/,""),b]);
  return [[X.zS,t.cs],[X.zW,t.cw],[X.zD,t.da]].map(([a,b])=>[a.replace(/\.$/,""),b]);};
 // gochar: the slow planets on the day of the consultation, data/gochar.json, counted from the birth Moon and from the rising sign
 const GD=JSON.parse(fs.readFileSync(__dirname+"/data/gochar.json","utf8")),GT={};for(const l of fs.readFileSync([lang,"en"].map(q=>`${__dirname}/data/gochar.${q}.txt`).find(q=>fs.existsSync(q)),"utf8").split("\n")){const m=l.match(/^(Saturn|Jupiter|Rahu) (\d+) (.) (.*)$/);if(m)(GT[m[1]]=GT[m[1]]||{})[m[2]]={t:m[3],m:m[4]};}
 const D={};
 D.qpairs=()=>{const f=[`${__dirname}/data/pairs.${lang}.txt`,`${__dirname}/data/pairs.en.txt`].find(p=>fs.existsSync(p)),cl={"+":"up","-":"dn","~":"mx"},sg={"+":"+","-":"−","~":"±"};return [row([X.h.twop+"{22}",X.wh[1],X.wh[2]+"{11}"]),...fs.readFileSync(f,"utf8").trim().split("\n").map(l=>{const m=l.match(/^(\w+) (\w+) (.) (.*)$/);return row([m[1]===m[2]?P[m[1]]:`${P[m[1]]}, ${P[m[2]]}`,m[4],`<b class="pt ${cl[m[3]]}">${sg[m[3]]}4</b>`]);})];};
 // points: love, work, money, home; the card reversed; the pairs of the card, in the order of the data file
 const TONE=Object.fromEntries(fs.readFileSync(__dirname+"/data/tones.txt","utf8").trim().split("\n").map(l=>{const [c,t,r,x]=l.split(" ");return [c,{t,r,x}];}));
 for(const c of T.ALL)if(TX[c]&&TX[c].x.length!==TONE[c].x.length)throw Error("tones "+c);
 D.gochar_cards=()=>[row([X.gt.pl,X.h.place,X.h.signcard,X.h.numcard]),...["Saturn","Jupiter","Rahu"].map(p=>{const s=T.SIGNS.indexOf(GD[p][0]);return row([P[p],X.inn(GD[p][1].toFixed(1),R[s]),N(T.MS[s]),N(T.decan(s*30+GD[p][1]).code)]);})];
 D.planetcards=()=>[row([X.h.planet,X.h.card,X.h.word]),...T.SEVEN.map(p=>row([P[p],N(T.MP[p]),TX[T.MP[p]].kw]))];
 D.signcards=()=>[row([X.h.sign,X.h.lord,X.h.card,X.h.word]),...R.map((r,i)=>row([`${i+1} ${r}`,P[T.LORD[i]],N(T.MS[i]),TX[T.MS[i]].kw]))];
 D.wheel=()=>[row([X.h.sign,X.h.first,X.h.second,X.h.third]),...R.map((r,i)=>row([r,...[0,1,2].map(k=>{const d=T.DEC[i*3+k];return `**${N(d.code)}**, ${P[d.planet]}`;})]))];
 D.courts=()=>[row([X.h.card,X.h.from,X.h.to,X.h.three]),...R.map((r,s)=>{const c=Object.keys(T.COURT).find(k=>T.COURT[k]===s);return row([N(c),X.inn(20,R[mod(s-1,12)]),X.inn(20,r),[-1,0,1].map(k=>N(T.DEC[mod(s*3+k,36)].code)).join(", ")]);})];
 D.decdig=()=>[row([X.h.card,X.h.place,X.h.dig,X.f.title,X.h.word]),...T.DEC.map(d=>row([N(d.code),`${P[d.planet]}, ${R[d.sign]}`,X.dig[T.dig(d.planet,d.sign)],TT[d.code],TX[d.code].kw]))];
 D.keys=()=>[row([X.h.list,X.h.word]),...T.ALL.map(c=>row([N(c),TX[c].kw]))];
 // quick notes: thirteen cards on one page
 [["q1",T.ALL.slice(0,11)],["q2",T.ALL.slice(11,22)],...["W","P","S","C"].map(c=>["q"+c,T.ALL.filter(x=>x[0]===c)])].forEach(([k,a])=>{D[k]=()=>[row([X.h.card+"{17}",X.h.link+"{19}",X.good,X.care]),...a.map(c=>{const i=info(c),ln=i.k==="p"?P[i.p]:i.k==="s"?R[i.s]:i.k==="n"?`${P[i.planet]}, ${R[i.sign]} ${i.part*10} ${X.upto} ${i.part*10+10}`:i.k==="c"&&i.s!==undefined?`20 ${R[mod(i.s-1,12)]} ${X.upto} 20 ${R[i.s]}`:X.El[i.e];return row([N(c),ln,TX[c].good,TX[c].care]);})];});
 const HT=require("../kit/master")(lang,{}).HOUSE;
 R.forEach((r,li)=>{D["rise_"+(li+1)]=()=>[row([X.h.house+"{24}",X.h.sign+"{15}",X.h.signcard+"{20}",X.h.three+"{41}"]),...HT.map((h,i)=>{const s=(li+i)%12;return row([`${i+1} ${h[0]}`,R[s],N(T.MS[s]),[0,1,2].map(k=>N(T.DEC[s*3+k].code)).join(", ")]);})];});
 const pt=(o,nm)=>{const s=T.SIGNS.indexOf(o.sign),L=T.lon(o);return row([nm,`${o.deg.toFixed(1)}, ${R[s]}`,N(T.MS[s]),N(T.decan(L).code),N(T.court(L))]);};
 const people=ch=>{for(const [k,c] of Object.entries(ch)){const L=T.SIGNS.indexOf(c.lagna.sign);
   D["birth_"+k]=()=>[row([X.h.point,X.h.place,X.h.signcard,X.h.numcard,X.h.court]),pt(c.lagna,X.lagna),...c.planets.map(p=>pt(p,P[p.name]))];
   const three=o=>{const s=T.SIGNS.indexOf(o.sign);return [N(T.MS[s]),N(T.decan(T.lon(o)).code),N(T.court(T.lon(o)))];},P0=n=>c.planets.find(p=>p.name===n);
   D["core_"+k]=()=>[row([X.h.point,X.h.signcard,X.h.numcard,X.h.court]),row([X.lagna,...three(c.lagna)]),row([P.Moon,...three(P0("Moon"))]),row([P.Sun,...three(P0("Sun"))])];
   if(c.md)D["dasha_"+k]=()=>{const f=(p)=>{const o=P0(p),s=T.SIGNS.indexOf(o.sign),q=T.MP[p]?p:T.LORD[s];return [T.MP[p]?N(T.MP[p]):X.as(N(T.MP[q]),P[q]),N(T.MS[s]),N(T.decan(T.lon(o)).code),`${X.h.house} ${o.house}`];};
     const ad=c.ad[0];return [row([X.h.step,X.h.planet,X.h.own,X.h.signcard,X.h.numcard,X.h.house]),row(["Mahadasha",P[c.md[0]],...f(c.md[0])]),row(["Antardasha",P[ad[0]],...f(ad[0])])];};}};
 // a worked weighing: see gen.js. The same five steps as conds.js in the kit; a main card has 3 points, another card 2, a special pair 4, a hint of the chart 1
 const CO=require("../kit/conds")({W,B:{},charts:{},score:{}}),J=f=>fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};
 const DIR=process.env.PEOPLE?__dirname+"/"+process.env.PEOPLE:__dirname,CH=J(DIR+"/charts.json"),SC=J(DIR+"/score.json"),LV={love:0,work:1,money:2,home:3};
 const first=s=>s.match(/^.*?[.!?](?= [A-Z]|$)/)[0];
 const gochar=key=>{const c=CH[key];if(!c)throw Error("no chart "+key);const m=T.SIGNS.indexOf(c.planets.find(p=>p.name==="Moon").sign),l=T.SIGNS.indexOf(c.lagna.sign);return ["Saturn","Jupiter","Rahu"].map(p=>{const s=T.SIGNS.indexOf(GD[p][0]),h=mod(s-m,12)+1;return {p,s,h,l:mod(s-l,12)+1,...GT[p][h],card:T.decan(s*30+GD[p][1]).code};});};
 function weigh(a){const [topic,cs,opt=""]=a.split("|").map(x=>x.trim()),k=LV[topic];if(k===undefined)throw Error("topic "+topic);
  const groups=cs.split("."),C=[];groups.forEach(g=>{const q=g.split(",").map(x=>x.trim()).filter(Boolean).map(x=>({main:x.includes("*"),rev:/r\*?$/.test(x.replace("*","")),c:x.replace("*","").replace(/r$/,"")}));q.forEach((x,i)=>{x.nb=[q[i-1],q[i+1]].filter(Boolean);C.push(x);});});
  const rows=[],used=new Set(),cap=s=>s[0].toUpperCase()+s.slice(1);
  const nb=x=>{const p=x.nb.map(y=>T.pair(x.c,y.c)),same=p.includes("same"),ag=p.includes("against"),fr=p.includes("friend");return same&&!ag?1:ag&&!same&&!fr?-1:0;};
  C.forEach((x,i)=>x.nb.forEach(y=>{if(used.has(x)||used.has(y)||x.rev||y.rev)return;for(const [p,q] of [[x,y],[y,x]]){const j=TX[p.c].x.findIndex(z=>z[0]===q.c);if(j>=0){used.add(x);used.add(y);rows.push({s:`${N(x.c)}${X.and}${N(y.c)}${X.pairnote}`,m:TX[p.c].x[j][1],t:TONE[p.c].x[j],n:4,at:i});return;}}}));
  C.forEach((x,i)=>{if(used.has(x))return;const d=nb(x),b=x.main?3:2,t=x.rev?TONE[x.c].r:TONE[x.c].t[k];rows.push({s:`${N(x.c)}${x.rev?" "+X.rev2:""}${x.main?X.mainnote:""}`,m:TX[x.c][x.rev?"rev":topic],t,n:b+d,d,b,why:d>0?X.whyup:d<0?X.whydn:"",at:i});});
  rows.sort((p,q)=>p.at-q.at);
  const m=C.find(x=>x.main)||C[0],i=info(m.c),key=(opt.match(/chart=(\w+)/)||[])[1],pl=i.k==="p"?i.p:i.k==="n"?i.planet:i.s!==undefined?T.LORD[i.s]:null;
  if(key&&!CH[key])throw Error("no chart "+key);
  if(key&&pl){const c=CH[key],s=SC[key].planets.find(z=>z.p===pl);const cr=chartRows(m.c,TX[m.c]);if(s.res!=="middle")rows.push({s:X[s.res==="strong"?"pS":"pW"](X.the(P[pl])).replace(/\.$/,""),m:i.k==="c"?(s.res==="strong"?X.lordup:X.lorddn):cr[s.res==="strong"?0:1][1],t:s.res==="strong"?"+":"-",n:1});
   if(c.md&&(c.md[0]===pl||c.ad[0][0]===pl))rows.push({s:X.pD(X.thel(P[pl])).replace(/\.$/,""),m:i.k==="c"||i.k==="s"?X.dashaon:cr[2][1],t:"+",n:1});}
  if(key&&/gochar/.test(opt))gochar(key).slice(0,2).forEach(g=>rows.push({s:X.gi(P[g.p],g.h),m:first(g.m),t:g.t,n:1}));
  let S=0,Q=0,sp=[],qp=[];rows.forEach(r=>{if(r.t!=="-"){S+=r.n;sp.push(r.n);}if(r.t!=="+"){Q+=r.n;qp.push(r.n);}});
  const sg={"+":"+","-":"−","~":"±"},cl={"+":"up","-":"dn","~":"mx"},sum=(a,z)=>a.length>1?`${a.join(" + ")} = ${z}`:`${z}`,v=CO.verdict(S,Q);
  return {S,Q,v,rows,main:m,lines:[row([X.wh[0]+"{34}",X.wh[1],X.wh[2]+"{21}"]),...rows.map(r=>row([r.s+".",r.m+(r.why?` **${r.why}**`:""),`<b class="pt ${cl[r.t]}">${sg[r.t]}${r.n}</b>${r.d?` (${r.b} ${r.d>0?"+":"−"} 1)`:""}`])),"",`**${X.sup}: ${sum(sp,S)}. ${X.pre}: ${sum(qp,Q)}.** ${v[1]}`]};}
 // the number cards of a planet, of a sign or of an element, as a row of pictures
 const decrow=c=>{const i=info(c),q=i.k==="p"?T.DEC.filter(d=>d.planet===i.p):i.k==="s"?T.DEC.filter(d=>d.sign===i.s):[];const l=q.length?q.map(d=>[d.code,TX[d.code].kw]):["1","P","Q","K","N"].map(k=>["WPSC"[i.e]+k,TX["WPSC"[i.e]+k].kw]);return [`### ${q.length?X.decs:X.elcards(X.El[i.e])}`,`%row ${q.length===3?112:q.length===6?92:104} ${l.map(x=>x.join(":")).join("; ")}`];};
 return {say:k=>CO.cond(k).say,decrow,X,T,A,N,TX,P,R,D,W,info,facts,people,row,TT,TONE,HT,GD,GT,gochar,first,weigh,chartRows,CH,SC};};
