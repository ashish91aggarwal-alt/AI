// Complete client consultations and the fixed set of remedies. The same format in every course, see README, "Remedies" and "A complete consultation".
//   !rem moon-phone | {Moon=weak} :: What to do. ~w Why it fits. ~d How long. ~! What to be careful about. ^ source      one remedy of the course
//   @client anita | Anita, 51, runs the home | I get tired very easily. Is everything all right?                      a consultation starts
//   %step ask                       the fixed parts, in this order: ask make read dasha gochar weigh answer remedy close.  %step own | Title adds a part of your own
//   %make chart=anita               birth details, the count of every house, the strength and the finished chart
//   %dashas chart=anita             mahadashas and antardashas with dates, houses and strength
//   %gochar chart=anita             the slow planets on the date of the book, counted from the rising sign and from the Moon, and their next change
//   !ask High | Question? :: Answer.          one question of the client with its answer. The confidence is optional
//   %pick moon-phone :: Why it fits this client. || sun-light :: Why.        remedies for this client, only from the set
//   %clientlist                     all consultations of the book with their pages
//   %remedies 24                    the remedies of one chapter. %guide ends with it, so nobody has to write it
//   %remedyset, %clientguide        for the quick guide: the complete set of remedies, and every client with answers and remedies
const fs=require("fs");
const SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" "),mod=(a,n)=>((a%n)+n)%n;
const GEM=/\b(gem ?stones?|ratna|rub(y|ies)|(blue|yellow) sapphires?|neelam|pukhraj|emeralds?|panna|moonga|red coral|gomed|lehsuniya|cat'?s eye)\b|₹|\brs\.? ?\d/i;
const STEPS=["ask","make","read","dasha","gochar","weigh","answer","remedy","close"];
module.exports=({W,B,CO,main=[]})=>{
 const hi=W.code==="hi",t=(e,h)=>hi?h:e,P=W.planets,NAME={
  ask:t("What the client asks","Client kya poochta hai"),make:t("Making the chart","Chart banana"),read:t("Reading the chart","Chart padhna"),dasha:t("Mahadasha and antardasha","Mahadasha aur antardasha"),gochar:t("Gochar: the transits","Gochar: transits"),weigh:t("Weighing","Weighing"),answer:t("Answers to the questions","Questions ke answers"),remedy:t("Remedies","Remedies"),close:t("What the client takes home","Client kya lekar jaata hai")};
 const L={why:t("Why","Kyun"),time:t("How long","Kitne din"),care:t("Please note","Dhyan rakhiye"),conf:t("Confidence","Confidence"),client:t("Client","Client"),q:t("Question","Question")};
 const cap=s=>s[0].toUpperCase()+s.slice(1),list=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+t(" and "," aur ")+a[a.length-1];
 // one remedy
 function rem(l,where){const err=x=>{throw Error(`${where} ${x}: ${l.slice(0,90)}`);},m=l.match(/^!rem ([\w-]+) \| (.+?) :: (.+) \^ (.+)$/);if(!m)err("a remedy needs: !rem name | when it is needed :: what to do ~w why ^ source");
  const parts=m[3].split(/\s(?=~[wd!] )/),mark=k=>{const x=parts.slice(1).find(p=>p[1]===k);return x?CO.text(x.slice(3).trim()):"";};
  const h=m[2].trim().match(/^\{([^{}]+)\}(?: (.+))?$/);let when=((h&&h[2])||m[2]).trim().replace(/([^.!?…"”])$/,"$1.");try{if(h){const c=CO.cond(h[1]);if(!h[2])when=cap(c.say)+".";}}catch(e){err(e.message);}
  const r={id:m[1],when,what:parts[0].trim(),why:mark("w"),time:mark("d"),care:mark("!"),src:m[4].trim(),where};
  if(!r.why)err("has no reason, ~w");if(GEM.test(l))err("a remedy never asks for a gemstone or for money");return r;}
 function ask(l,where){const m=l.match(/^!ask (?:([\w ]{1,20}) \| )?(.+?) :: (.+)$/);if(!m)throw Error(`${where} a question needs: !ask High | Question? :: Answer.   ${l.slice(0,80)}`);return {conf:m[1]||"",q:m[2].trim().replace(/^["“]|["”]$/g,""),a:m[3].trim()};}
 const picks=a=>a.split(/ \|\| /).map(x=>{const i=x.indexOf(" :: ");return i<0?[x.trim(),""]:[x.slice(0,i).trim(),x.slice(i+4).trim()];});
 // everything of the main book
 const rems=[],clients=[],titles={};{let ch=0,c=null;const n={};for(const [f,src] of main)src.split("\n").forEach((l,i)=>{let m;const at=f+":"+(i+1);
   if(m=l.match(/^@ch (\d+) \| ([^|]+)/)){ch=+m[1];titles[ch]=m[2].trim();c=null;}
   else if(/^@(sec|level|volume) /.test(l))c=null;
   else if(l.startsWith("!rem ")){const r=rem(l,at);if(rems.some(x=>x.id===r.id))throw Error(`${at} the name ${r.id} is used for two remedies`);n[ch]=(n[ch]||0)+1;rems.push({...r,ch,no:`${ch}.${n[ch]}`});}
   else if(m=l.match(/^@client ([\w-]+) \| (.+?) \| (.+)$/)){if(clients.some(x=>x.key===m[1]))throw Error(`${at} the name ${m[1]} is used for two consultations`);clients.push(c={key:m[1],n:clients.length+1,ch,who:m[2].trim(),q:m[3].trim(),steps:[],asks:[],picks:[],where:at});}
   else if(l.startsWith("@client "))throw Error(at+" a consultation needs: @client name | Name, age, work | The first question");
   else if(c&&(m=l.match(/^%step (\w+)/)))c.steps.push(m[1]);
   else if(c&&l.startsWith("!ask "))c.asks.push(ask(l,at));
   else if(c&&l.startsWith("%pick "))picks(l.slice(6)).forEach(x=>c.picks.push(x[0]));});}
 const byId=id=>{const r=rems.find(x=>x.id===id);if(!r)throw Error(`no remedy "${id}". A consultation uses only the remedies of this course, which are written with !rem`);return r;};
 clients.forEach(c=>{const miss=STEPS.filter(s=>!c.steps.includes(s)),own=c.steps.filter(s=>STEPS.includes(s));if(miss.length)throw Error(`${c.where} the consultation of ${c.who} has no part ${miss.join(", ")}`);
  if(own.join()!==STEPS.join())throw Error(`${c.where} the parts of a consultation stand in this order: ${STEPS.join(" ")}`);if(c.asks.length<2)throw Error(`${c.where} ${c.who} needs two or more questions with answers, !ask`);if(!c.picks.length)throw Error(`${c.where} ${c.who} has no remedy, %pick`);c.picks.forEach(byId);});
 // calculated tables
 const MON=t("January February March April May June July August September October November December","January February March April May June July August September October November December").split(" ");
 const day=s=>{const [y,m,d]=s.split("-").map(Number);return `${d} ${MON[m-1]} ${y}`;},today=B.today||"2026-12-22";
 const LORDN=["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"];
 const NK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",");
 const deg=s=>s.replace(/(\d+)°0?(\d+)'.*/,"$1°$2′"),STR={strong:"Strong",middle:"Middle",weak:"Weak"},SW={exalted:"exalted",own:t("own sign","apna sign"),friend:t("friend's sign","friend ka sign"),neutral:"neutral sign",enemy:t("enemy's sign","enemy ka sign"),debilitated:"debilitated"};
 const pl=(c,p)=>c.planets.find(x=>x.p===p),raw=(k,p)=>CO.raw(k).planets.find(x=>x.name===p);
 const force=(c,p)=>p.res?STR[p.res]:t("Like ","Jaise ")+P[p.lord],owns=p=>p.owns&&p.owns.length?t("House ","House ")+list(p.owns):t("No house","Koi house nahi");
 function make(o){const k=o.chart,c=CO.chart(k),r=c.rising+1,[,dd,mm,yy,H,M,pla]=c.birth.match(/^(\d+)\/(\d+)\/(\d+) (\d+):(\d+) (.+)$/),h=+H,m=c.nak,lord=LORDN[NK.indexOf(m)%9],up=c.waxing;
  const num=p=>{const s=p.sign+1,x=s-r+1;return x>0?`${s} − ${r} + 1 = ${x}`:`${s} − ${r} + 1 = ${x<0?"−"+-x:x}, ${t("then","phir")} + 12 = ${x+12}`;};
  return [`| ${t("Birth details","Birth details")}{34} | ${t("What we type into the app","App mein kya type karte hain")} |`,`| ${t("Date and time","Date aur time")} | ${+dd} ${MON[mm-1]} ${yy}, ${h%12||12}:${M} ${h<12?"AM":"PM"} |`,`| ${t("Place","Jagah")} | ${pla} |`,`| ${t("Settings","Settings")} | Lahiri ayanamsha, North Indian chart |`,"",
   `%kundli s=${o.s||270} chart=${k} || ${t(`**The app draws this chart.** The rising degree is ${deg(c.lagna.degree_in_sign)} of ${SG[c.rising]}.`,`**App yeh chart banata hai.** Lagna ${SG[c.rising]} ke ${deg(c.lagna.degree_in_sign)} par hai.`)} // ${t(`The Moon is in ${SG[pl(c,"Moon").sign]}, in the nakshatra ${m}, pada ${c.pada}.`,`Chandra ${SG[pl(c,"Moon").sign]} mein hai, ${m} nakshatra ke pada ${c.pada} mein.`)} // ${t(`It is a ${up?"growing":"shrinking"} Moon.`,`Yeh ${up?"badhta":"ghatta"} hua Chandra hai.`)} // ${t(`The lord of ${m} is ${P[lord]}, so the first mahadasha belongs to ${P[lord]==="Sun"||P[lord]==="Moon"?"the ":""}${P[lord]}.`,`${m} ka lord ${P[lord]} hai, isliye pehli mahadasha ${P[lord]} ki hai.`)}`,"",
   `### ${t("Check every house by hand","Har house haath se check kijiye")}`,t(`**${SG[c.rising]}** is rising, and it is sign number ${r}. So the number ${r} stands in house 1. For the house of a planet, take the number of its sign, subtract ${r} and add 1.`,`**${SG[c.rising]}** Lagna hai, aur iska sign number ${r} hai. Isliye house 1 mein number ${r} likha hai. Planet ka house nikalne ke liye uske sign ka number lijiye, ${r} ghataiye aur 1 jodiye.`),
   `| ${t("Planet","Planet")}{15} | ${t("Sign and degree","Sign aur degree")}{28} | ${t("The count","Ginti")}{27} | ${t("House","House")}{10} | ${t("Strength","Strength")}{20} |`,...c.planets.map(p=>`| ${P[p.p]} | ${SG[p.sign]} (${p.sign+1}), ${deg(raw(k,p.p).degree_in_sign)} | ${num(p)} | ${p.house} | ${force(c,p)}${p.why?", "+(SW[p.why]||p.why):""}${p.burnt?", combust":""}${p.retro?", retrograde":""} |`),""];}
 // the antardashas from today on. When the mahadasha ends soon, the first ones of the next mahadasha follow
 const YR={Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17},DAY=864e5,iso=x=>new Date(Math.round(x/DAY)*DAY).toISOString().slice(0,10);
 function inner(c,D,now){const a=(c.ad||[]).map(x=>[...x,D[now][0]]),n=D[now+1],e=D[now+2];
  if(n&&e&&a.length&&a[a.length-1][2]>=n[1]){let at=Date.parse(n[1]);const all=Date.parse(e[1])-at,i=LORDN.indexOf(n[0]);for(let k=0;k<4;k++){const p=LORDN[(i+k)%9],z=at+all*YR[p]/120;a.push([p,iso(at),iso(z),n[0]]);at=z;}}
  return a;}
 function dashas(o){const c=CO.chart(o.chart),D=c.mds,now=D.findIndex((d,i)=>d[1]<=today&&(!D[i+1]||today<D[i+1][1])),A=inner(c,D,now).slice(0,+(o.n||5)),sit=p=>`House ${pl(c,p).house}`,the=p=>!hi&&(p==="Sun"||p==="Moon")?"the "+P[p]:P[p];
  const from=Math.max(0,now-(+o.back||2)),rows=D.slice(from,now+2).map((d,i)=>{const j=from+i,e=D[j+1],b=j===now?"**":"";return `| ${b}${P[d[0]]}${b} | ${j===0?t("From birth","Birth se"):day(d[1])} | ${e?day(e[1]):""} | ${sit(d[0])} | ${owns(pl(c,d[0]))} | ${force(c,pl(c,d[0]))} |`;});
  const run=[D[now][0],(A.find(a=>a[1]<=today)||A[0])[0]],act=[...new Set(run.flatMap(p=>[pl(c,p).house,...(pl(c,p).owns||[])]))].sort((a,b)=>a-b),H=x=>`| ${x}{18} | ${t("From","Kab se")}{20} | ${t("To","Kab tak")}{20} | ${t("It sits in","Kahan hai")}{14} | ${t("It owns","Kiska lord")}{15} | ${t("Strength","Strength")}{13} |`;
  return [H("Mahadasha"),...rows,"",H(t("Mahadasha, antardasha","Mahadasha, antardasha")),...A.map((a,i)=>{const b=a[1]<=today?"**":"";return `| ${b}${P[a[3]]}, ${P[a[0]]}${b} | ${day(a[1])} | ${day(a[2])} | ${sit(a[0])} | ${owns(pl(c,a[0]))} | ${force(c,pl(c,a[0]))} |`;}),"",
   t(`On ${day(today)}, the mahadasha of **${the(run[0])}** and the antardasha of **${the(run[1])}** are running. Together they touch ${act.length>1?"houses":"house"} ${list(act)}, so these topics are active in this time.`,`${day(today)} ko **${P[run[0]]}** ki mahadasha aur **${P[run[1]]}** ki antardasha chal rahi hai. Dono milkar ${act.length>1?"houses":"house"} ${list(act)} se jude hain, isliye is time mein yahi topics active hain.`),""];}
 let TR=null;
 function gochar(o){TR=TR||JSON.parse(fs.readFileSync(__dirname+"/transits.json"));const c=CO.chart(o.chart),mo=pl(c,"Moon").sign,at=(o.date||today),SHOW=(o.planets||"Saturn,Jupiter,Rahu,Ketu").split(",");
  const res=(p,h)=>p==="Saturn"?[3,6,11].includes(h)?t("It supports the person.","Yeh support karta hai."):[12,1,2].includes(h)?t("It is Sade Sati, a time of responsibility.","Yeh Sade Sati hai, responsibility ka time."):[4,8].includes(h)?t("It is Dhaiya, a time for patience.","Yeh Dhaiya hai, patience ka time."):t("It asks for steady work.","Yeh steady kaam maangta hai."):p==="Jupiter"?[2,5,7,9,11].includes(h)?t("It supports the person.","Yeh support karta hai."):t("It gives less help.","Isse kam help milti hai."):[3,6,11].includes(h)?t("It supports the person.","Yeh support karta hai."):t("It asks for care.","Yahan dhyan rakhna chahiye.");
  const find=p=>{const i=TR[p].findIndex(x=>x[1]<=at&&at<x[2]);if(i<0)throw Error(`no transit of ${p} on ${at}`);return [TR[p][i],TR[p][i+1]];},H=s=>[mod(SG.indexOf(s)-c.rising,12)+1,mod(SG.indexOf(s)-mo,12)+1];
  return [t(`These are the slow planets on ${day(at)}. The house from the rising sign shows the topic, and the house from the birth Moon shows how the time feels.`,`Yeh ${day(at)} ke slow planets hain. Lagna se house topic dikhata hai, aur birth Chandra se house dikhata hai ki time kaisa lagega.`),
   `| ${t("Planet","Planet")}{14} | ${t("Its sign","Uska sign")}{27} | ${t("From the rising sign","Lagna se")}{15} | ${t("From the Moon","Chandra se")}{13} | ${t("What it shows from the Moon","Chandra se kya dikhta hai")} |`,...SHOW.map(p=>{const [a]=find(p),h=H(a[0]);return `| ${P[p]} | ${a[0]}, ${t("until "+day(a[2]),day(a[2])+" tak")} | House ${h[0]} | House ${h[1]} | ${res(p,h[1])} |`;}),"",
   `| ${t("The next change","Next change")}{24} | ${t("Date","Date")}{22} | ${t("From the rising sign","Lagna se")}{15} | ${t("From the Moon","Chandra se")}{13} | ${t("What it shows from the Moon","Chandra se kya dikhta hai")} |`,...SHOW.filter(p=>p!=="Ketu"&&p!=="Rahu").map(p=>{const [,n]=find(p),h=H(n[0]);return `| ${P[p]}, ${n[0]} | ${day(n[1])} | House ${h[0]} | House ${h[1]} | ${res(p,h[1])} |`;}),
   "^ "+t("Phaladeepika, Chapter 26, for Jupiter and Saturn from the Moon; common tradition for Sade Sati and Dhaiya","Chandra se Guru aur Shani ke liye Phaladeepika, Chapter 26; Sade Sati aur Dhaiya common tradition se"),""];}
 const what=r=>`${CO.text(r.what)}${r.time?` **${L.time}:** ${r.time}`:""}${r.care?` **${L.care}:** ${r.care}`:""}`;
 const pick=a=>[`| ${t("Remedy","Remedy")}{12} | ${t("What to do","Kya karna hai")} | ${t("Why it fits this client","Is client ke liye kyun")}{36} |`,...picks(a).map(([id,why])=>{const r=byId(id);return `| ${r.no} | ${what(r)} | ${why||r.why} |`;}),""];
 // for the quick guide
 const seen={set:false,cl:false};
 const row=r=>`| ${r.no} | ${CO.text(r.when)} | ${what(r)} **${L.why}:** ${r.why} |`,HEAD=`| ${t("Number","Number")}{12} | ${t("When it is needed","Kab zaroorat hai")}{28} | ${t("What to do","Kya karna hai")} |`;
 function set(){seen.set=true;const out=["!remember "+t(`**This is the complete set of remedies of this course.** There are ${rems.length}. Choose only from these tables and never add one of your own. If no remedy fits, give none, and say so kindly.`,`**Yeh is course ki remedies ka poora set hai.** Isme ${rems.length} remedies hain. Sirf inhi tables mein se chuniye, aur apni taraf se koi remedy mat jodiye. Koi remedy fit na ho, to mat dijiye, aur yeh pyaar se bataiye.`)];
  for(const c of [...new Set(rems.map(r=>r.ch))])out.push(`#### ${c?W.chapter+" "+c+": ":""}${titles[c]||""}`,HEAD,...rems.filter(r=>r.ch===c).map(row),"");return out;}
 const chapterRems=chs=>{const R=rems.filter(r=>chs.includes(r.ch));return R.length?["### "+NAME.remedy,HEAD,...R.map(r=>`| ${r.no} | ${CO.text(r.when)} | ${CO.text(r.what)} |`),""]:[];};   // short here, complete in %remedyset
 const quote=q=>`"${q}"`,page=c=>{const x=(B.pages||{})["c"+c.n];return x?(x[0]?W.volpage.replace("{p}",x[1]).replace("{v}",x[0]):W.page+" "+x[1]):"";};
 function guide(){seen.cl=true;return clients.flatMap(c=>[`#### ${L.client} ${c.n}: ${c.who}`,`%lesson ${[c.ch?W.chapter+" "+c.ch:"",page(c)].filter(Boolean).join(", ")}`,`| ${t("The client asks","Client poochta hai")}{34} | ${t("The answer","Answer")} |${c.asks.some(a=>a.conf)?` ${L.conf}{16} |`:""}`,...c.asks.map(a=>`| ${quote(a.q)} | ${a.a.replace(/\s*\/\/\s*/g," ")} |${c.asks.some(x=>x.conf)?` ${a.conf} |`:""}`),`| ${NAME.remedy} | ${c.picks.map(id=>{const r=byId(id);return `**${r.no}** ${CO.text(r.what)}`;}).join(" ")} |${c.asks.some(a=>a.conf)?"  |":""}`,""]);}
 const clientlist=()=>[`| ${t("Client","Client")}{36} | ${t("First question","Pehla question")} | ${t("Where","Kahan")}{17} |`,...clients.map(c=>`| ${c.n}. ${c.who} | ${quote(c.q)} | {c${c.n}} |`),""];
 const opts=s=>Object.fromEntries((s||"").split(/\s+/).filter(Boolean).map(x=>x.split("="))),MAKE={remedies:s=>chapterRems(s.split(",").map(Number)),make:s=>make(opts(s)),dashas:s=>dashas(opts(s)),gochar:s=>gochar(opts(s)),pick,remedyset:set,clientguide:guide,clientlist};
 const expand=txt=>txt.replace(/^%(remedies|make|dashas|gochar|pick|remedyset|clientguide|clientlist)(?: (.+))?$/gm,(_,k,s)=>"\n"+MAKE[k](s||"").join("\n")+"\n");
 // the words of a line, for the word checks
 const words=l=>l.startsWith("!rem ")?l.replace(/^!rem [\w-]+ \| /,"").replace(/ \^ [^^]*$/,"").replace(/ ~[wd!] /g," ").replace(" :: ",". "):l.startsWith("!ask ")?l.replace(/^!ask (?:[\w ]{1,20} \| )?/,"").replace(" :: "," "):/^@client /.test(l)?l.replace(/^@client [\w-]+ \| /,"").replace(" | ",". "):/^%step /.test(l)?l.replace(/^%step \w+(?: \| )?/,""):null;
 // pages
 function table(ls,fmt){return `<table class="gt ifs rems"><thead><tr><th>${t("Number","Number")}</th><th>${t("When it is needed","Kab zaroorat hai")}</th><th>${t("What to do","Kya karna hai")}</th></tr></thead><tbody>${ls.map(([l,w])=>{const r=byId(rem(l,w).id);return `<tr id="rem-${r.id}"><th>${r.no}</th><td><b>${fmt(CO.text(r.when))}</b></td><td><p>${fmt(CO.text(r.what))}</p>${[["why",r.why],["time",r.time],["care",r.care]].filter(x=>x[1]).map(([k,s])=>`<p class="im"><b>${L[k]}:</b> ${fmt(s)}</p>`).join("")}<cite>${fmt(r.src)}</cite></td></tr>`;}).join("")}</tbody></table>`;}
 let qn=0,sn=0;
 function header(l,where,fmt){const m=l.match(/^@client ([\w-]+) \| (.+?) \| (.+)$/),c=clients.find(x=>x.key===m[1]);if(!c)throw Error(`${where} the consultation "${m[1]}" is not in the main book, so it has no number`);qn=sn=0;return `<div class="clh" id="cl${c.n}"><i>${c.n}</i><div><small>${t("A complete consultation","Ek poora consultation")}</small><h1>${fmt(m[2])}</h1><p>“${fmt(m[3].replace(/^["“]|["”]$/g,""))}”</p></div></div>`;}
 function step(l,where){const m=l.match(/^%step (\w+)(?: \| (.+))?$/);if(!m||!NAME[m[1]]&&!m[2])throw Error(`${where} %step needs one of ${STEPS.join(" ")}, or your own name with a title: %step plot | The plan of the house`);return `<h2 class="cst" data-t="${m[2]||NAME[m[1]]}"><i>${++sn}</i>${m[2]||NAME[m[1]]}</h2>`;}
 const askbox=(l,where,fmt)=>{const a=ask(l,where);return `<div class="box ask"><h4>${L.q} ${++qn}</h4>${a.conf?`<em class="cf cf-${a.conf.toLowerCase().replace(/\W/g,"")}">${L.conf}: ${a.conf}</em>`:""}<p class="aq">“${fmt(a.q)}”</p><p>${a.a.split("//").map(x=>fmt(x.trim())).join("</p><p>")}</p></div>`;};
 // a quick guide without the set of remedies or without the clients is not finished
 const left=()=>B.mainBook&&!B.practice?[rems.length&&!seen.set?"%remedyset":"",clients.length&&!seen.cl?"%clientguide":""].filter(Boolean):[];
 // a remedy box outside the tables names the number of its remedy, {r:moon-phone}, so that the whole book stays inside the set
 const loose=main.flatMap(([f,src])=>src.split("\n").map((l,i)=>[l,f+":"+(i+1)])).filter(([l])=>l.startsWith("!remedy ")&&!/\{r:[\w-]+\}/.test(l)).map(x=>x[1]);
 return {rems,clients,expand,words,table,header,step,askbox,left,number:id=>byId(id).no,loose};};
