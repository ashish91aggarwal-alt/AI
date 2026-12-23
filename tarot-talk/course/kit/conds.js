// Condition lists: "if this is in the chart, it means this". The same format and the same weighing in every course.
//   %list marriage-lord | Title             starts a list and gives it a name (the title is optional and is printed as a small heading)
//   %list marriage-lord || Title            the same, but the title is printed only in the quick guide
//   !if {L7@6,8,12} :: Meaning in full sentences. ~+ when it is stronger ~~ when it is weaker ~x when it is cancelled ^ Phaladeepika 15.3 =-3
//   !combo {Mars@7 & Saturn>7} :: ...       a special combination of two or more conditions
//   %reading chart=meera list=a,b           every line of these lists that is true for this chart, with points, sum and answer
//   %reading list=a rows=1,3,4 up=3 off=4      the same for lists in free words: the numbers of the lines that are present, and which of them are stronger (up), weaker (down) or cancelled (off)
//   %housesum chart=meera                    support, pressure and answer of all twelve houses, from the lists house1, lord1, house2, lord2 ...
//   !together {L7=strong & Venus=weak} :: Combined result. ^ Modern practice     what several conditions say when they meet or disagree. It has no points, because each condition is already in a list
//   !mistake What people do wrong. :: The right way.        !point One sentence to remember.
//   %guide ch=24                             everything of one chapter for the quick guide, always in the same order: conditions, special combinations, combined results, common mistakes, points to remember
//   %listtop list=a,b n=6                   short table for a quick guide: the lines with the most points, first sentence of each meaning
// {code} prints the condition as a sentence in the language of the book, so one condition has one wording. Free text works too: !if The card is reversed :: ...
// =+3 supports, =-3 is pressure, =~2 is mixed and counts on both sides.
const fs=require("fs"),path=require("path");
const PL=["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"],SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const NK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",");
const LORD=["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"],EX={Sun:0,Moon:1,Mars:9,Mercury:5,Jupiter:3,Venus:11,Saturn:6};
const GROUP={angle:[1,4,7,10],trine:[1,5,9],difficult:[6,8,12],growth:[3,6,10,11]};
const STATES="strong middle weak exalted own debilitated friend neutral enemy combust retrograde vargottama".split(" ");
const CODE=/\{((?:!|[A-Z]\w*:|[A-Za-z0-9])[^{}]*(?:@|>|=|\+)[^{}]*)\}/g;
const mod=(a,n)=>((a%n)+n)%n;

module.exports=({W,B,charts,score,main=[]})=>{
 const hi=W.code==="hi",t=(e,h)=>hi?h:e,P=W.planets,the=p=>p==="Sun"||p==="Moon"?"the "+p:p;
 const or=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+t(" or "," ya ")+a[a.length-1],and=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+t(" and "," aur ")+a[a.length-1];
 const bad=(s,why)=>{throw Error(`condition {${s}}: ${why}`);};
 const lordNo=x=>(x.match(/^L(\d{1,2})$/)||[])[1],isWho=x=>PL.includes(x)||lordNo(x)>=1&&lordNo(x)<=12||x==="benefic"||x==="malefic";
 const who=x=>lordNo(x)?t(`the lord of house ${lordNo(x)}`,`house ${lordNo(x)} ka lord`):x==="benefic"?t("a benefic","ek benefic planet"):x==="malefic"?t("a malefic","ek malefic planet"):t(the(x),P[x]);
 // Hinglish: "ka lord" becomes "ke lord" before ko and ki
 const whom=x=>who(x).replace(/ ka lord$/," ke lord");
 const HB={angle:t("in an angle (house 1, 4, 7 or 10)","angle mein (house 1, 4, 7 ya 10)"),trine:t("in a trine (house 1, 5 or 9)","trine mein (house 1, 5 ya 9)"),difficult:t("in house 6, 8 or 12","house 6, 8 ya 12 mein"),growth:t("in house 3, 6, 10 or 11","house 3, 6, 10 ya 11 mein")};
 // one part of a condition -> {say(no), test(chart), who}
 function atom(raw){let s=raw.trim(),no=false,m;if(s[0]==="!"){no=true;s=s.slice(1).trim();}
  const be=t(no?"is not":"is",no?"nahi hai":"hai"),is=t(x=>`is ${no?"not ":""}${x}`,x=>`${x} ${no?"nahi ":""}hai`),r=(say,test,w)=>({say,test:c=>no?!test(c):test(c),who:w,code:raw.trim()});
  // L7 in a zoom chart is the lord of house 7 of that zoom chart. birthL7 is the lord of house 7 of the birth chart
  if(m=s.match(/^(D\d+):(birth)?(\w+)(@|=)([\w,]+)$/)){const v=m[1],a=m[3],n=lordNo(a),st=m[5],hs=st.split(",").map(Number);if(!isWho(a)||m[2]&&!n)bad(raw,"who is "+a);
   const name=!n?who(a):m[2]?t(`the lord of house ${n} of the birth chart`,`birth chart ke house ${n} ka lord`):t(`the lord of house ${n} of ${v}`,`${v} ke house ${n} ka lord`),p=c=>!n?a:m[2]?real(c,a):LORD[(varga(c,v).r+ +n-1)%12],w=(m[2]||"")+a;
   if(m[4]==="@"&&hs.every(h=>h>=1&&h<=12))return r(t(`in ${v}, ${name} ${is("in house "+or(hs))}`,`${v} mein ${name} ${is("house "+or(hs)+" mein")}`),c=>hs.includes(varga(c,v).h[p(c)]),w);
   if(m[4]==="="&&/^(exalted|own|debilitated|strong|weak)$/.test(st))return r(t(`in ${v}, ${name} ${is(STW[st])}`,`${v} mein ${name} ${is(STW[st])}`),c=>{const q=p(c),g=varga(c,v).s[q],now=EX[q]===g?"exalted":EX[q]===mod(g+6,12)?"debilitated":LORD[g]===q?"own":"";return st==="strong"?now==="exalted"||now==="own":st==="weak"?now==="debilitated":now===st;},w);
   bad(raw,"not understood");}
  if(m=s.match(/^rising=([\w,]+)$/)){const v=m[1].split(","),K={movable:0,fixed:1,dual:2};if(!v.every(x=>SG.includes(x)||x in K))bad(raw,"unknown sign");
   const w=or(v.map(x=>x in K?t(`a ${x} sign`,`${x} sign`):x));return r(t(`the rising sign ${is(w)}`,`Lagna ${is(w)}`),c=>v.some(x=>x in K?c.rising%3===K[x]:SG[c.rising]===x));}
  if(m=s.match(/^moon=(growing|shrinking)$/))return r(t(`the Moon ${is(m[1])}`,`Chandra ${is(m[1]==="growing"?"badhta hua":"ghatta hua")}`),c=>c.waxing===(m[1]==="growing"),"Moon");
  if(m=s.match(/^dasha=(L?\w+)$/)){if(!isWho(m[1]))bad(raw,"who is "+m[1]);return r(t(`the dasha of ${who(m[1])} ${no?"is not":"is"} running`,`${whom(m[1])} ki dasha ${no?"nahi ":""}chal rahi hai`),c=>{const p=real(c,m[1]),T=B.today||"2026-12-22";return c.md&&(c.md[0]===p||(c.ad||[]).some(a=>a[0]===p&&a[1]<=T&&T<a[2]));},m[1]);}
  if(m=s.match(/^(\d{1,2})=empty$/))return r(t(`house ${m[1]} ${is("empty")}`,`house ${m[1]} ${is("khaali")}`),c=>!c.houses[m[1]-1].sits.length);
  if(m=s.match(/^(\w+)<>(\w+)$/)){if(!isWho(m[1])||!isWho(m[2]))bad(raw,"who");return r(t(`${who(m[1])} and ${who(m[2])} ${no?"do not ":""}exchange signs`,`${who(m[1])} aur ${who(m[2])} ek doosre ke sign mein ${no?"nahi ":""}hain`),c=>{const a=pl(c,real(c,m[1])),b=pl(c,real(c,m[2]));return a.p!==b.p&&a.lord===b.p&&b.lord===a.p;},m[1]);}
  if(m=s.match(/^(\w+)>(\w+)$/)){const a=m[1],b=m[2];if(!isWho(a)||!(isWho(b)||+b>=1&&+b<=12))bad(raw,"who looks at what");const w=+b?"house "+b:whom(b);
   return r(t(`${who(a)} ${no?"does not look":"looks"} at ${w}`,`${who(a)} ${w} ko ${no?"nahi ":""}dekhta hai`),c=>{const h=+b||pl(c,real(c,b)).house;return some(c,a,p=>(p.p!==real(c,b)||!isWho(b))&&c.houses[h-1].sees.includes(p.p));},a);}
  // the rising degree in a nakshatra
  if(m=s.match(/^Lagna@([A-Z][\w ,]*)$/)){const S=m[1].split(",");if(!S.every(x=>NK.includes(x)))bad(raw,"nakshatra");return r(t(`the rising degree ${is(`in ${or(S)} nakshatra`)}`,`Lagna ka degree ${is(`${or(S)} nakshatra mein`)}`),c=>S.includes(NK[Math.floor((SG.indexOf(c.lagna.sign)*30+c.lagna.deg)/(360/27))]));}
  if(m=s.match(/^(\w+)@(\w[\w, ]*)$/)){const a=m[1],T=m[2];if(!isWho(a))bad(raw,"who is "+a);let k;
   if(T in GROUP)return r(`${who(a)} ${t(`is ${no?"not ":""}${HB[T]}`,`${HB[T]} ${no?"nahi ":""}hai`)}`,c=>some(c,a,p=>GROUP[T].includes(p.house)),a);
   if(/^[\d,]+$/.test(T)){const hs=T.split(",").map(Number);if(!hs.every(h=>h>=1&&h<=12))bad(raw,"house");return r(`${who(a)} ${is(t("in house "+or(hs),"house "+or(hs)+" mein"))}`,c=>some(c,a,p=>hs.includes(p.house)),a);}
   if(k=T.match(/^(Moon|Sun|Lagna|Venus|Jupiter|Saturn|Mars|Mercury)([\d,]+)$/)){const hs=k[2].split(",").map(Number);return r(`${who(a)} ${is(t(`in house ${or(hs)} from ${the(k[1])}`,`${P[k[1]]} se house ${or(hs)} mein`))}`,c=>some(c,a,p=>hs.includes(mod(p.house-pl(c,k[1]).house,12)+1)),a);}
   const S=T.split(",");if(S.every(x=>SG.includes(x)))return r(`${who(a)} ${is(t("in "+or(S),or(S)+" mein"))}`,c=>some(c,a,p=>S.includes(SG[p.sign])),a);
   if(k=T.match(/^(.+) pada ([1-4,]+)$/)){const n=k[1],q=k[2].split(",").map(Number);if(!NK.includes(n))bad(raw,"nakshatra "+n);return r(`${who(a)} ${is(t(`in pada ${or(q)} of ${n}`,`${n} ke pada ${or(q)} mein`))}`,c=>some(c,a,p=>{const z=(p.sign*30+p.deg)/(10/3);return NK[Math.floor(z/4)]===n&&q.includes(Math.floor(z)%4+1);}),a);}
   if(S.every(x=>NK.includes(x)))return r(`${who(a)} ${is(t(`in ${or(S)} nakshatra`,`${or(S)} nakshatra mein`))}`,c=>some(c,a,p=>S.includes(NK[Math.floor((p.sign*30+p.deg)/(360/27))])),a);
   bad(raw,"place "+T);}
  if(/^\w+(\+\w+)+$/.test(s)){const a=s.split("+");if(!a.every(isWho))bad(raw,"who");const w=a.map(who);
   return r(a.length===2?t(`${w[0]} and ${w[1]} ${no?"do not sit":"sit"} together`,`${w[0]} aur ${w[1]} saath mein ${no?"nahi ":""}hain`):t(`${and(w)} ${no?"do not sit":"sit"} together`,`${and(w)} saath mein ${no?"nahi ":""}hain`),c=>{const f=a.filter(x=>x!=="benefic"&&x!=="malefic").map(x=>pl(c,real(c,x)));if(new Set(f.map(p=>p.p)).size<f.length)return false;const h=f[0].house;return f.every(p=>p.house===h)&&a.every(x=>x!=="benefic"&&x!=="malefic"||some(c,x,p=>p.house===h&&!f.some(q=>q.p===p.p)));},a[0]);}
  if(m=s.match(/^(\w+)=(\w+)$/)){if(!isWho(m[1])||!STATES.includes(m[2]))bad(raw,"state "+m[2]);const st=m[2];
   return r(`${who(m[1])} ${is(STW[st])}`,c=>some(c,m[1],p=>state(c,p,st)),m[1]);}
  bad(raw,"not understood");}
 const STW={strong:"strong",middle:"middle",weak:"weak",exalted:"exalted",own:t("in its own sign","apne sign mein"),debilitated:"debilitated",friend:t("in a friend's sign","friend ke sign mein"),neutral:t("in a neutral sign","neutral sign mein"),enemy:t("in an enemy's sign","enemy ke sign mein"),combust:"combust",retrograde:"retrograde",vargottama:"vargottama"};
 const pl=(c,p)=>c.planets.find(x=>x.p===p),real=(c,x)=>lordNo(x)?c.houses[lordNo(x)-1].lord:x;
 const res=(c,p)=>p.res||(pl(c,p.lord)||{}).res;                             // Rahu and Ketu follow the lord of their sign
 const some=(c,x,f)=>x==="benefic"?c.planets.some(p=>(p.p==="Jupiter"||p.p==="Venus"||p.p==="Moon"&&c.waxing)&&f(p)):x==="malefic"?c.planets.some(p=>["Sun","Mars","Saturn","Rahu","Ketu"].includes(p.p)&&f(p)):!!f(pl(c,real(c,x)));
 const state=(c,p,st)=>st==="strong"||st==="middle"||st==="weak"?res(c,p)===st:st==="combust"?!!p.burnt:st==="retrograde"?!!p.retro&&p.r!==undefined:st==="vargottama"?!!c.D9&&SG.indexOf(c.D9.planets[p.p][0])===p.sign:st==="exalted"?EX[p.p]===p.sign:st==="debilitated"?EX[p.p]===mod(p.sign+6,12):st==="own"?LORD[p.sign]===p.p:p.why===st;
 const varga=(c,v)=>{const z=c[v];if(!z)throw Error("this chart has no "+v);return {r:SG.indexOf(z.lagna),s:Object.fromEntries(Object.entries(z.planets).map(([p,x])=>[p,SG.indexOf(x[0])])),h:Object.fromEntries(Object.entries(z.planets).map(([p,x])=>[p,x[1]]))};};
 // a whole condition: parts joined by &, alternatives joined by " or "
 function cond(code){const alts=code.split(/ or /).map(a=>a.split("&").map(atom));
  const say=alts.map(a=>a.map(x=>x.say)).map(a=>a.length<2?a[0]:a.slice(0,-1).join(", ")+t(", and "," aur ")+a[a.length-1]).join(t(", or ",", ya "));
  return {say,atoms:alts.flat(),codes:alts.length>1?[]:alts[0].map(x=>x.code),test:c=>alts.some(a=>a.every(x=>x.test(c))),who:alts[0][0].who};}
 const cap=s=>s[0].toUpperCase()+s.slice(1),text=s=>s.replace(CODE,(_,c)=>cond(c).say),chart=k=>{if(!score[k])throw Error("no chart "+k);return {...charts[k],...score[k]};};
 const COLUMN={"+":"up","-":"dn","~":"mx"};
 function parse(l,where){const kind=l.slice(1,l.indexOf(" ")),err=x=>{throw Error(`${where} ${x}: ${l.slice(0,90)}`);};let b=l.slice(kind.length+2),m=b.match(/\s=([+\-~])([1-5])$/);
  if(!m)err("has no points at the end, for example =+2");const tone=m[1],pts=+m[2];b=b.slice(0,m.index);
  const s=b.lastIndexOf(" ^ ");if(s<0)err("has no source, for example ^ Phaladeepika 15.3 or ^ Modern practice");const src=b.slice(s+3).trim();b=b.slice(0,s);
  const i=b.indexOf(" :: ");if(i<0)err("has no ::");const head=b.slice(0,i).trim(),parts=b.slice(i+4).split(/\s(?=~[+~xn!] )/),mean=parts[0].trim(),marks=parts.slice(1).map(x=>[x[1],x.slice(3).trim()]);
  const h=head.match(/^\{([^{}]+)\}\s*(.*)$/);let c=null;try{if(h)c=cond(h[1]);marks.forEach(x=>text(x[1]));text(mean);}catch(e){err(e.message);}
  if(kind==="combo"&&c&&c.atoms.length<2&&!/\+|<>/.test(c.atoms[0].code))err("a combination needs two or more conditions");
  return {kind,tone,pts,src,own:!!(h&&h[2]),mean:text(mean),marks:marks.map(x=>[x[0],cap(text(own(x[1]))).replace(/([^.!?…])$/,"$1."),(x[1].match(/^\{([^{}]+)\}/)||[])[1]]),c,say:cap(h?(h[2]||c.say):head).replace(/\.$/,"")+".",where};}
 const MARK={"+":[t("Stronger","Zyada asar"),"up"],"~":[t("Weaker","Kam asar"),"dn"],"x":[t("Cancelled","Cancel"),"no"],"n":["Note",""],"!":[t("Please note","Dhyan rakhiye"),""]};
 const own=s=>s.replace(/^\{[^{}]+\} \| /,"");   // a mark "~x {code} | own words" is tested with the code and printed with the words
 const badge=x=>`<b class="pt ${COLUMN[x.tone]}">${x.tone==="+"?"+":x.tone==="-"?"−":"±"}${x.pts}</b>`;
 function table(ls,fmt){const a=ls.map(([l,w])=>parse(l,w)),co=a[0].kind==="combo";
  return `<table class="gt ifs${co?" co":""}"><thead><tr><th>${co?t("If all of this is present","Agar yeh sab saath mein ho"):t("If this is present","Agar yeh ho")}</th><th>${t("It means","To iska matlab")}</th><th>${t("Points","Points")}</th></tr></thead><tbody>${a.map(x=>`<tr><th>${fmt(x.say)}</th><td>${[["","",x.mean],...x.marks.map(([k,s])=>["im "+MARK[k][1],`<b>${MARK[k][0]}:</b> `,s])].map(([k,b,s],i,a)=>`<p class="${k}">${b}${fmt(s)}${i===a.length-1?` <cite>${fmt(x.src)}</cite>`:""}</p>`).join("")}</td><td>${badge(x)}</td></tr>`).join("")}</tbody></table>`;}
 // what stands at the end of a chapter: combined results, common mistakes, points to remember
 const NOTE={together:t("Combined results","Combined results"),mistake:t("Common mistakes","Common mistakes"),point:t("Points to remember","Yaad rakhne wale points")};
 function note(l,where){const kind=l.slice(1,l.indexOf(" ")),err=x=>{throw Error(`${where} ${x}: ${l.slice(0,90)}`);};let b=l.slice(kind.length+2).trim();
  if(kind==="point")return {kind,a:text(b)};
  let src="";if(kind==="together"){const s=b.lastIndexOf(" ^ ");if(s<0)err("has no source, for example ^ Phaladeepika 15.3 or ^ Modern practice");src=b.slice(s+3).trim();b=b.slice(0,s);}
  const i=b.indexOf(" :: ");if(i<0)err("has no ::");const head=b.slice(0,i).trim(),h=head.match(/^\{([^{}]+)\}\s*(.*)$/);let c=null;try{if(kind==="together"&&h)c=cond(h[1]);}catch(e){err(e.message);}
  if(c&&c.atoms.length<2&&!/\+|<>/.test(c.atoms[0].code))err("a combined result needs two or more conditions");
  return {kind,a:cap(c?(h[2]||c.say):text(head)).replace(/([^.!?…"”])$/,"$1."),b:text(b.slice(i+4).trim()),src};}
 function notes(ls,fmt){const a=ls.map(([l,w])=>note(l,w)),k=a[0].kind;
  if(k==="point")return `<div class="box pnt"><ul>${a.map(x=>`<li>${fmt(x.a)}</li>`).join("")}</ul></div>`;
  const H=k==="mistake"?[t("Mistake","Mistake"),t("The right way","Sahi tareeka")]:[t("When these come together","Jab yeh saath mein ho"),t("Combined result","Combined result")];
  return `<table class="gt nte ${k}"><thead><tr><th>${H[0]}</th><th>${H[1]}</th></tr></thead><tbody>${a.map(x=>`<tr><th>${fmt(x.a)}</th><td><p>${fmt(x.b)}${x.src?` <cite>${fmt(x.src)}</cite>`:""}</p></td></tr>`).join("")}</tbody></table>`;}
 // every list of the main book, by name and by chapter
 const lists=[],ends={},titles={};{let ch=0,cur=null,head="";const F=[...main];for(const [f,src] of F)src.split("\n").forEach((l,i)=>{let m;if(m=l.match(/^@ch (\d+) \| ([^|]+)/)){ch=+m[1];cur=null;head="";titles[ch]=m[2].trim();}else if(m=l.match(/^###? (.+)$/))head=m[1];else if(/^!(together|mistake|point) /.test(l)){note(l,f+":"+(i+1));((ends[ch]=ends[ch]||{})[l.slice(1,l.indexOf(" "))]=ends[ch][l.slice(1,l.indexOf(" "))]||[]).push(l);}else if(m=l.match(/^%list ([\w-]+)(?: \|\|? (.+))?/)){cur={id:m[1],ch,title:m[2]||head.replace(/^Condition list: (.)/,(_,c)=>c.toUpperCase()),rows:[]};if(lists.some(x=>x.id===cur.id))throw Error(`${f}:${i+1} list ${cur.id} is used twice`);lists.push(cur);}
   else if(/^!(if|combo) /.test(l)){if(!cur)lists.push(cur={id:"ch"+ch+"-"+(lists.length+1),ch,title:head,rows:[]});const x=parse(l,f+":"+(i+1));x.list=cur.id;if(x.c&&cur.rows.some(y=>y.c&&y.c.say===x.c.say&&y.say===x.say))throw Error(`${x.where} this condition is in the list twice: ${x.say}`);cur.rows.push(x);}});}
 const pick=o=>{const ids=(o.list||"").split(",").filter(Boolean),chs=(o.ch||"").split(",").filter(Boolean).map(Number);ids.forEach(i=>{if(!lists.some(l=>l.id===i))throw Error("no list "+i);});return lists.filter(l=>ids.includes(l.id)||chs.includes(l.ch)).flatMap(l=>l.rows);};
 const short=s=>(s.match(/^.*?[.!?]["”]?(?= [A-Z"“]|$)/)||[s])[0];
 // weighing: see README, "Condition lists"
 function weigh(k,o){const c=k?chart(k):null,nos=s=>(s||"").split(",").filter(Boolean).map(Number),L=pick(o),is=x=>c?!!x.c&&x.c.test(c):nos(o.rows).includes(L.indexOf(x)+1);
  if(!c&&!nos(o.rows).every(n=>L[n-1]))throw Error(`%reading needs chart=NAME, or rows=1,3 with numbers up to ${L.length}`);
  const seen=new Set(),once=x=>{const k=x.c&&x.c.say;if(k&&seen.has(k))return false;if(k)seen.add(k);return true;}; // the same condition in two lists counts once
  const hit=L.filter(is).filter(once),covered=hit.filter(x=>x.kind==="combo"&&x.c).map(x=>x.c.codes.flatMap(q=>{const m=q.match(/^L(\d+)<>L(\d+)$/);return m?[q,`L${m[1]}@${m[2]}`,`L${m[2]}@${m[1]}`]:[q];})); // an exchange also takes the place of "lord in house" twice
  const rows=hit.filter(x=>x.kind==="combo"||!x.c||!covered.some(cs=>x.c.codes.length&&x.c.codes.every(q=>cs.includes(q)))).map(x=>{const by={"+":o.up,"~":o.down,x:o.off},mk=m=>c?x.marks.find(y=>y[0]===m&&y[2]&&cond(y[2]).test(c)):nos(by[m]).includes(L.indexOf(x)+1)?x.marks.find(y=>y[0]===m):null,off=mk("x"),up=mk("+"),dn=mk("~");
    const stated=x.c&&x.c.codes.some(q=>/=(?!empty)/.test(q)),dv=x.c&&(x.c.atoms[0].code.match(/^!?(D\d+):/)||[])[1],who=x.c&&x.c.who,
     // the lord of a house in a zoom chart is counted from the rising sign of that chart, and the strength of the birth chart does not apply there
     name=!who?"":dv&&/^L\d+$/.test(who)?!c?"":LORD[(varga(c,dv).r+ +who.slice(1)-1)%12]:c&&!["benefic","malefic"].includes(who)?real(c,who.replace(/^birth/,"")):"",p=c&&x.kind!=="combo"&&name?pl(c,name):null,r=p&&!dv&&!stated&&x.tone!=="~"?res(c,p):"";
    // a strong planet gives more support and less pressure, a weak planet gives less support and more pressure
    const s=r==="strong"?1:r==="weak"?-1:0,own=x.tone==="+"?s:-s,say=s>0?t(`${the(p&&p.p)} is strong.`,`${P[p&&p.p]} strong hai.`):s?t(`${the(p&&p.p)} is weak.`,`${P[p&&p.p]} weak hai.`):"";
    let d=Math.sign((up?1:0)-(dn?1:0)+own),why=d>0?[up&&up[1],own>0&&cap(say)]:d<0?[dn&&dn[1],own<0&&cap(say)]:[];why=why.filter(Boolean).join(" ");
    const n=off?0:Math.max(1,Math.min(5,x.pts+d));if(!off&&n===x.pts){d=0;why="";}return {...x,n,d:n-x.pts,why:off?off[1]:why,off:!!off,p:p&&p.p};});
  // one planet that says two opposite things: only the difference stays (Brihat Jataka 8.23)
  const notes=[];let S=0,Q=0;const by={};rows.forEach((x,i)=>{const g=by[x.p||"_"+i]=by[x.p||"_"+i]||{p:x.p,s:0,q:0,mx:0};if(x.tone==="+")g.s+=x.n;else if(x.tone==="-")g.q+=x.n;else g.mx+=x.n;});
  const sp=[],qp=[];Object.values(by).forEach(g=>{let s=g.s,q=g.q;if(s&&q){const r=Math.abs(s-q);notes.push(cap(t(`${the(g.p)} has +${s} and −${q}, so ${r?(s>q?"+":"−")+r+" remains":"nothing remains"}.`,`${P[g.p]} ke paas +${s} aur −${q} hai, isliye ${r?(s>q?"+":"−")+r+" bachta hai":"kuch nahi bachta"}.`)));if(s>q){s=r;q=0;}else{q=r;s=0;}}s+=g.mx;q+=g.mx;if(s)sp.push(s);if(q)qp.push(q);S+=s;Q+=q;});
  return {c,rows,notes,S,Q,sp,qp,verdict:verdict(S,Q,!c)};}
 const verdict=(S,Q,free)=>S+Q<3?["low",t("There is too little to speak about.","Bolne ke liye bahut kam signals hain.")]:S>=2*Q?["yes",t("The support is clearly bigger.","Support saaf taur par bada hai.")]:Q>=2*S?["no",t("The pressure is clearly bigger.","Pressure saaf taur par bada hai.")]:S===Q?["mix",free?t("Both sides are equal, so both are true.","Dono sides barabar hain, isliye dono sach hain."):t("Both sides are equal, so both are true, each in its own dasha.","Dono sides barabar hain, isliye dono sach hain, apni apni dasha mein.")]:["mix",t(`Both are true. Say the ${S>Q?"support":"pressure"} first, and then the ${S>Q?"pressure":"support"}.`,`Dono sach hain. Pehle ${S>Q?"support":"pressure"} boliye, phir ${S>Q?"pressure":"support"}.`)];
 const sum=(a,z)=>a.length>1?`${a.join(" + ")} = ${z}`:`${z}`,sg=x=>x.tone==="+"?"+":x.tone==="-"?"−":"±";
 const pointCell=x=>x.off?"0":`<b class="pt ${COLUMN[x.tone]}">${sg(x)}${x.n}</b>${x.d?` (${x.pts} ${x.d>0?"+":"−"} 1)`:""}`;
 function reading(o){const w=weigh(o.chart,o);if(!w.rows.length)throw Error("no condition of these lists is true for "+o.chart);
  return [`| ${o.chart?t("The chart has this","Chart mein yeh hai"):t("This is present","Yeh present hai")}{33} | ${t("It means","Iska matlab")} | ${t("Points","Points")}{19} |`,...w.rows.map(x=>`| ${x.say} | ${short(x.mean)}${x.why?` **${x.why}**`:""} | ${pointCell(x)} |`),"",...w.notes.map(n=>"- "+n),`**${t("Support","Support")}: ${sum(w.sp,w.S)}. ${t("Pressure","Pressure")}: ${sum(w.qp,w.Q)}.** ${w.verdict[1]}`];}
 function top(o){const n=+(o.n||99),a=pick(o).map((x,i)=>[x,i]).sort((x,y)=>y[0].pts-x[0].pts||x[1]-y[1]).slice(0,n).sort((x,y)=>x[1]-y[1]).map(x=>x[0]);return [`| ${t("If","Agar")}{36} | ${t("Then","To")} | ${t("Points","Points")}{12} |`,...a.map(x=>`| ${x.say} | ${short(x.mean)} | ${badge(x)} |`)];}
 // everything of one chapter for the quick guide. Rows that differ only in the house, the sign or the planet get one short table with that word in front
 const guided=new Set(),PLACE=/^(\w+)([@>])([\d,]+|[A-Z][\w ]*(?:,[A-Z][\w ]*)*)$/,FROM=/^([A-Z][a-z]+)([\d,]+)$/;
 const spot=v=>{const m=v.match(FROM);return /^\d/.test(v)?"house "+or(v.split(",")):m?t(`house ${or(m[2].split(","))} from ${the(m[1])}`,`${P[m[1]]} se house ${or(m[2].split(","))}`):or(v.split(","));};
 const lead=x=>{const m=x.c&&!x.own&&x.c.atoms.length===1&&x.c.atoms[0].code.match(PLACE);return m&&!(m[2]===">"&&!/^\d+$/.test(m[3]))?m:null;};
 const guideRow=(x,first)=>`| ${first} | ${x.mean}${x.marks.map(m=>` **${MARK[m[0]][0]}:** ${m[1]}`).join("")} | ${badge(x)} |`;
 function rowsOf(L){const T=[],key=(x,k)=>{const m=lead(x);return !m?null:k===1?m[1]+m[2]:m[2]==="@"&&PL.includes(m[1])&&!FROM.test(m[3])?m[3]:null;};
  for(let i=0;i<L.length;){let best=[0,0];for(const k of [1,2]){const v=key(L[i],k);let j=i;while(v&&j<L.length&&key(L[j],k)===v)j++;if(j-i>best[1])best=[k,j-i];}
   if(best[1]>3){const [k,n]=best,m=lead(L[i]),h=k===2?t("Planet in ","")+spot(m[3])+t(""," mein planet"):cap(who(m[1]))+(m[2]==="@"?t(" is in"," yahan hai"):t(" looks at"," yahan dekhta hai"));
    T.push([`| ${cap(h)}{24} | ${t("It means","To iska matlab")} | ${t("Points","Points")}{11} |`,...L.slice(i,i+n).map(x=>{const q=lead(x);return guideRow(x,cap(k===1?spot(q[3]):t(the(q[1]),P[q[1]])));})]);i+=n;}
   else{const g=T[T.length-1],row=guideRow(L[i],L[i].say);if(g&&g.plain)g.push(row);else{const n=[`| ${t("If this is present","Agar yeh ho")}{34} | ${t("It means","To iska matlab")} | ${t("Points","Points")}{11} |`,row];n.plain=true;T.push(n);}i++;}}
  return T;}
 function guide(o){const out=[],chs=(o.ch||"").split(",").filter(Boolean).map(Number);if(!chs.length)throw Error("%guide needs ch=24");
  const E=k=>chs.flatMap(c=>(ends[c]||{})[k]||[]),seen=new Set(),L=lists.filter(l=>chs.includes(l.ch)&&!(o.skip||"").split(",").includes(l.id)).reverse().map(l=>({...l,rows:l.rows.slice().reverse().filter(x=>{const k=x.say+x.mean;return !seen.has(k)&&seen.add(k);}).reverse()})).reverse();
  chs.forEach(c=>{if(!titles[c])throw Error("the main book has no chapter "+c);guided.add(c);const e=ends[c]||{};for(const k of lists.some(l=>l.ch===c)?["together","mistake","point"]:["mistake","point"])if(!e[k])throw Error(`chapter ${c} of the main book has no !${k} line, and the quick guide needs it`);});
  const pg=c=>{const x=(o.pages||{})[c];return `${W.chapter} ${c}${x?", "+(x[0]?W.volpage.replace("{p}",x[1]).replace("{v}",x[0]):W.page+" "+x[1]):""}`;};out.push(`%lesson ${chs.map(pg).join("; ")}`);
  let last="",head=false;for(const l of L){const R=l.rows.filter(x=>x.kind==="if");if(!R.length)continue;if(!head){out.push("### "+t("Conditions and their meaning","Conditions aur unka matlab"));head=true;}
   if(l.title&&l.title!==last)out.push("#### "+l.title);last=l.title;rowsOf(R).forEach(x=>out.push(...x,""));}
  const C=L.flatMap(l=>l.rows.filter(x=>x.kind==="combo"));if(C.length)out.push("### "+t("Special combinations","Special combinations"),`| ${t("If all of this is present","Agar yeh sab saath mein ho")}{34} | ${t("It means","To iska matlab")} | ${t("Points","Points")}{11} |`,...C.map(x=>guideRow(x,x.say)),"");
  const all=[...out,...E("together"),...E("mistake"),...E("point"),...((o.skip||"").split(",").includes("remedies")?[]:["%remedies "+chs.join(",")])],ref=all.find(l=>/\{[psac]\d+\}/.test(l));if(ref)throw Error("the quick guide cannot print a page reference of the main book. Write the name of the chapter in this line: "+ref.slice(0,120));
  return all;}
 const left=()=>guided.size?Object.keys(titles).map(Number).filter(c=>c&&!guided.has(c)&&!(B.guideSkip||[]).includes(c)):[];
 const opts=s=>{const o={},re=/(\w+)=(\S+)/g;let x;while(x=re.exec(s))o[x[1]]=x[2];return o;};
 // all twelve houses of one chart: the sums of the lists house1, lord1 and so on
 const housesum=o=>[`| ${t("House","House")}{14} | ${t("Support","Support")}{16} | ${t("Pressure","Pressure")}{16} | ${t("What the scales say","Taraazu kya kehta hai")} |`,...[...Array(12)].map((_,i)=>{const w=weigh(o.chart,{list:`house${i+1},lord${i+1}`});return `| **${i+1}** | ${w.S?`<b class="pt up">+${w.S}</b>`:"0"} | ${w.Q?`<b class="pt dn">−${w.Q}</b>`:"0"} | ${w.verdict[1]} |`;})];
 const MAKE={reading,listtop:top,housesum,guide:o=>guide({...o,pages:B.pages})};
 const expand=txt=>txt.replace(/^%(reading|listtop|housesum|guide) (.+)$/gm,(_,k,s)=>"\n"+MAKE[k](opts(s)).join("\n")+"\n");
 // the line as the reader sees it, without codes, source and points: this is what the word checks read
 // the words that are printed: own words after a code take the place of the code
 const words=l=>/^!(together|mistake|point) /.test(l)?text(l.replace(/^!\w+ (?:\{[^{}]+\} (?!:: ))?/,"").replace(/ \^ [^^]*$/,"").replace(" :: ",". ")):/^!(if|combo) /.test(l)?text(l.replace(/^!\w+ (?:\{[^{}]+\} (?!:: ))?/,"").replace(/ (~[+~xn!]) \{[^{}]+\} \| /g," $1 ").replace(/\s=[+\-~][1-5]$/,"").replace(/ \^ [^^]*$/,"")).replace(/ ~[+~xn!] /g," "):l.replace(/^%list [\w-]+(?: \|\|?)?/,"");
 const count=()=>lists.reduce((s,l)=>{s[l.ch]=(s[l.ch]||0)+l.rows.length;return s;},{});
 return {cond,parse,table,lists,pick,weigh,reading,top,expand,words,text,count,short,verdict,badge,chart,raw:k=>charts[k],notes,left,NOTE};};
