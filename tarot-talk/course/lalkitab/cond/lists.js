// The condition lists of the Lal Kitab course and their weighing. build.js prints the lists into the chapters, ../drills.js uses them for the practice book.
//   open("en") -> {lists, holds(row,T), weigh(T,house)}. T is a Lal Kitab chart from lk.js, {Sun:6, Moon:4, ...}.
// A line of en-*.txt is: mark | condition | meaning | what changes it.   mark: g good, r hard, y mixed.   "# 15 | Title | Source" starts a list.
// The last field may begin with ~+ ~~ ~x ~! ~n. Without a sign the kind is found from its words.
// The kind of the last field is always taken from the English line.
// hi-*.txt has the same lines in the same order. A condition that has a code may stay empty there, because its sentence is made here.
const fs=require("fs"),path=require("path"),L=require("../lk");
const PL="Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu",ALL=PL.split("|"),HP={Sun:"Surya",Moon:"Chandra",Mars:"Mangal",Mercury:"Budh",Jupiter:"Guru",Venus:"Shukra",Saturn:"Shani",Rahu:"Rahu",Ketu:"Ketu"};
const list=s=>s.match(new RegExp(PL,"g"))||[],NO="([\\d, or]+)",one=`(?:${PL})`,many=`((?:${PL})(?:(?:, | and )(?:${PL}))+)`,any=`((?:${PL})(?:(?:, | or )(?:${PL}))+)`;
const nums=s=>s.match(/\d+/g).map(Number),jn=(a,w)=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+" "+w+" "+a[a.length-1];
// one clause -> {alts:[code], hi:text, n:planets, kind}
function clause(s,first){let m;s=s.replace(/\b[Tt]he (Sun|Moon)\b/g,"$1").trim();const R=r=>s.match(new RegExp("^"+r+"$"));
 const H=a=>jn(a.map(p=>HP[p]),"aur"),HO=a=>jn(a.map(p=>HP[p]),"ya"),hs=l=>"house "+jn(nums(l),"ya");
 if(m=R(`(${one}) is in house ${NO}`))return {alts:[`${m[1]}@${nums(m[2])}`],hi:`${HP[m[1]]} ${hs(m[2])} mein hai`,n:1,kind:"at",p:m[1],h:nums(m[2])};
 if(m=R(`(${one}) is alone in house (\\d+)`))return {alts:[`${m[1]}@${m[2]} & `+ALL.filter(p=>p!==m[1]).map(p=>`!${p}@${m[2]}`).join(" & ")],hi:`${HP[m[1]]} house ${m[2]} mein akela hai`,n:1,kind:"at",p:m[1],h:[+m[2]]};
 if(m=R(`${many} are together`)){const a=list(m[1]);return {alts:[a.join("+")],hi:`${H(a)} saath mein hain`,n:a.length,kind:"with",p:a[0]};}
 if(m=R(`${many} are (?:together )?in house ${NO}`)){const a=list(m[1]);return {alts:[`${a.join("+")} & ${a[0]}@${nums(m[2])}`],hi:`${H(a)} ${hs(m[2])} mein hain`,n:a.length,kind:"with",p:a[0]};}
 if(m=R(`${any} is in house ${NO}`)){const a=list(m[1]);return {alts:a.map(p=>`${p}@${nums(m[2])}`),hi:`${HO(a)} ${hs(m[2])} mein hai`,n:1,kind:"at"};}
 if(m=R(`house (\\d+) is empty`)||s.match(/^House (\d+) is empty$/))return {alts:[`${m[1]}=empty`],hi:`house ${m[1]} khaali hai`,n:0,kind:"empty"};
 if(m=R(`houses (\\d+) and (\\d+) are empty`))return {alts:[`${m[1]}=empty & ${m[2]}=empty`],hi:`house ${m[1]} aur ${m[2]} khaali hain`,n:0,kind:"empty"};
 if(m=R(`(${one}) sits with it`)){if(!first||!first.p)return null;return {alts:[`${first.p}+${m[1]}`],hi:`${HP[m[1]]} uske saath hai`,n:1,kind:"with"};}
 if(m=R(`${any} sits with it`)){if(!first||!first.p)return null;const a=list(m[1]);return {alts:a.map(p=>`${first.p}+${p}`),hi:`${HO(a)} uske saath hai`,n:1,kind:"with"};}
 if(m=R(`(${one}) (?:sits|is) with (${one})`))return {alts:[`${m[2]}+${m[1]}`],hi:`${HP[m[1]]} aur ${HP[m[2]]} saath mein hain`,n:2,kind:"with"};
 if(m=R(`${many} share a house`))return {alts:[list(m[1]).join("+")],hi:`${H(list(m[1]))} ek hi house mein hain`,n:2,kind:"with",p:list(m[1])[0]};
 if(m=R(`(${one}) joins ${many}`)){const a=[...list(m[2]),m[1]];return {alts:[a.join("+")],hi:`${HP[m[1]]} ${H(list(m[2]))} ke saath hai`,n:3,kind:"with"};}
 if(m=R(`(${one}) looks at (${one})`))return {alts:[`${m[1]}>${m[2]}`],hi:`${HP[m[1]]} ${HP[m[2]]} ko dekhta hai`,n:2,kind:"look"};
 if(m=R(`(${one}) looks at ${many}`)){const a=list(m[2]);return {alts:[`${a.join("+")} & ${m[1]}>${a[0]}`],hi:`${HP[m[1]]} ${H(a)} ko dekhta hai`,n:3,kind:"look"};}
 if(m=R(`${any} looks at (${one})`))return {alts:list(m[1]).map(p=>`${p}>${m[2]}`),hi:`${HO(list(m[1]))} ${HP[m[2]]} ko dekhta hai`,n:2,kind:"look"};
 if(m=R(`${any} looks at ${many}`)){const a=list(m[2]);return {alts:list(m[1]).map(p=>`${a.join("+")} & ${p}>${a[0]}`),hi:`${HO(list(m[1]))} ${H(a)} ko dekhta hai`,n:3,kind:"look"};}
 if(m=R(`${many} look at (${one})`)){const a=list(m[1]);return {alts:[`${a.join("+")} & ${a[0]}>${m[2]}`],hi:`${H(a)} ${HP[m[2]]} ko dekhte hain`,n:3,kind:"look"};}
 if(first&&/^nobody else( is with them)?$/.test(s))return {alts:[""],hi:"koi aur saath nahi hai",n:0,kind:"nobody"};
 return null;}
function condition(s){const parts=s.replace(/\.$/,"").replace(/^([^,]+ is in house \d+), ([^,]+ is in house \d+) and ((?:the )?\w+ is in house \d+)$/,"$1, and $2, and $3").split(/, and /),out=[];let first=null;for(const p of parts){const c=clause(p,first);if(!c)return null;if(!first)first=c;out.push(c);}
 if(out.length>1&&out[1].kind==="nobody"){const a=out[0].alts[0].match(new RegExp(PL,"g"));out[1].alts=[ALL.filter(p=>!a.includes(p)).map(p=>`!${a[0]}+${p}`).join(" & ")];}
 let alts=[""];for(const c of out)alts=alts.flatMap(a=>c.alts.map(b=>a?a+" & "+b:b));alts=alts.map(a=>[...new Set(a.split(" & "))].join(" & "));
 return {code:alts.join(" or "),hi:out.map(c=>c.hi).join(", aur "),c:out,combo:out.length>1||out[0].n>1};}
const note=x=>{if(!x)return "";if(/^(Nothing in the book|Is book mein kuch)/.test(x))return " ~n "+x;if(/^~[+~x!n] /.test(x))return " "+x;const t=/revers(es|e it)|breaks this rule|takes (this|the) [\w ]*away|ends the result|removes the harm|ulta kar|khatam kar|le jaata/i.test(x)?"~x":/weakens|disturbs?\b|melts|spoils|reduces|can cover|kam kar|disturb kar|bigaad/i.test(x)?"~~":/\badds?\b|makes it stronger|badhata|aur strong/i.test(x)?"~+":"~n";return ` ${t} ${x}`;};

// points: a planet in a house 2, or 3 in one of its strong or weak homes; two planets together 3; a combination 4; a look or an empty house 1; a condition in free words 2, or 3 with two parts
const planets=code=>[...new Set(code.split(" or ")[0].replace(/![A-Z]\w+[@+]\w+/g,"").match(new RegExp(PL,"g"))||[])];
const points=(z,combo)=>{if(!z)return combo?3:2;const k=z.c.map(x=>x.kind),c=z.c[0];if(k.every(x=>x==="empty"))return 1;if(z.c.length===1&&k[0]==="at")return c.p&&c.h.every(h=>L.marks(c.p,h).length)?3:2;if(z.c.length===1&&k[0]==="look")return z.c[0].n>2?3:1;return planets(z.code).length>2||/@|=empty|>/.test(z.code)?4:3;};
// is one part of a code true in this chart? Looks follow the Lal Kitab table, so the codes with > are only used here and never by the shared builder
const part=(s,T)=>{let m,no=s[0]==="!";if(no)s=s.slice(1);const r=(m=s.match(/^(\w+)@([\d,]+)$/))?m[2].split(",").map(Number).includes(T[m[1]]):(m=s.match(/^(\d+)=empty$/))?!L.at(T,+m[1]).length:(m=s.match(/^(\w+)>(\w+)$/))?(L.LOOK[T[m[1]]]||[]).includes(T[m[2]]):s.split("+").every((p,_,a)=>T[p]===T[a[0]]);return no?!r:r;};
const read=lang=>{const out=[];for(const file of ["grammar","planets","pairs","topics","weigh","more"]){const en=fs.readFileSync(path.join(__dirname,`en-${file}.txt`),"utf8").split("\n"),tx=lang==="en"?en:fs.readFileSync(path.join(__dirname,`${lang}-${file}.txt`),"utf8").split("\n");let cur=null;
 if(en.length!==tx.length)throw Error(`${lang}-${file}.txt has ${tx.length} lines, the English file has ${en.length}`);
 tx.forEach((l,i)=>{const e=en[i],at=`${lang}-${file}.txt:${i+1}`,h=l.match(/^# (\d+) \| (.+?) \| (.+)$/);if(l.trim()&&e[0]!==l[0])throw Error(at+" does not begin like the English line");
  if(h){const [,ch,q,src]=e.match(/^# (\d+) \| (.+?) \| (.+)$/);cur={ch:+ch,id:q.toLowerCase().replace(/[^a-z]+/g,"-").replace(/^-|-$/g,""),title:h[2],src,rows:[]};out.push(cur);return;}
  if(!/^[gry] \| /.test(l))return;const [k,c,mean,nt=""]=l.split(" | ").map(x=>x.trim()),sign=(note(e.split(" | ")[3]||"").trim().match(/^~[+~x!n]/)||["~n"])[0],ec=e.split(" | ")[1].trim(),z=condition(ec);
  const words=c?c.replace(/\.$/,""):z&&lang==="hi"?z.hi[0].toUpperCase()+z.hi.slice(1):"";if(!words||!mean)throw Error(at+" is not complete");
  const parts=z?z.code.split(" or ")[0].split(" & ").length:0;cur.rows.push({ch:cur.ch,list:cur.id,tone:{g:"+",r:"-",y:"~"}[k],words,mean,note:nt&&sign+" "+nt.replace(/^~[+~x!n] /,""),code:z&&z.code,look:!!z&&/>/.test(z.code),combo:z?parts>1:/, and /.test(ec),pts:points(z,/, and /.test(ec)),ps:z?planets(z.code):[]});});}
 // the nine planet chapters go through the houses in order
 const key=r=>{const m=(r.code||"").match(/^[A-Z]\w+@(\d+)/);return m?+m[1]:99;};for(const l of out)if(l.ch>14&&l.ch<24)l.rows=l.rows.map((r,i)=>[r,i]).sort((a,b)=>key(a[0])-key(b[0])||a[1]-b[1]).map(x=>x[0]);
 return out;};
const cap=s=>s[0].toUpperCase()+s.slice(1),first=s=>(s.match(/^.*?[.!?](?= [A-Z]|$)/)||[s])[0];
const verdict=(S,Q)=>S+Q<3?"low":S>=2*Q?"yes":Q>=2*S?"no":S===Q?"mix":S>Q?"more":"less";
module.exports={path:__dirname,open:lang=>{const hi=lang==="hi",t=(e,h)=>hi?h:e,lists=read(lang),N=p=>hi?HP[p]:p,the=p=>!hi&&/Sun|Moon/.test(p)?"the "+p:N(p),and=a=>jn(a.map(the),t("and","aur"));
 const alt=(r,T)=>r.code?r.code.split(" or ").find(a=>a.split(" & ").every(s=>part(s,T))):null,holds=(r,T)=>!!alt(r,T);
 // the planets that touch the house of the question: guests, owners, and planets that look at it
 const touch=(T,h)=>{const g=L.at(T,h),o=h===6?["Mercury","Ketu"]:h===12?["Jupiter","Rahu"]:[L.OWNER[h]],s=L.P9.filter(p=>(L.LOOK[T[p]]||[]).includes(h));return {g,o,s,all:L.P9.filter(p=>g.includes(p)||o.includes(p)||s.includes(p))};};
 const V={low:t("There are fewer than three points, so the chart says too little about this question.","Total teen points se kam hai, isliye chart is question par bahut kam bolta hai."),yes:t("The support is at least double, so the answer is good.","Support kam se kam double hai, isliye answer achha hai."),no:t("The pressure is at least double, so the answer is a warning, and the support is the small good news in it.","Pressure kam se kam double hai, isliye answer warning ka hai, aur support usme chhoti achhi baat hai."),only:t("There is only pressure, so the answer is a warning. Offer care and time.","Sirf pressure hai, isliye answer warning ka hai. Care aur time ki baat kijiye."),clear:t("There is only support, so the answer is good.","Sirf support hai, isliye answer achha hai."),
  mix:t("Both sides are equal, so both are true, each in the years of its own planet.","Dono sides barabar hain, isliye dono sach hain, apne apne planet ke saalon mein."),more:t("Both sides are true. Speak about the good side first.","Dono sides sach hain. Pehle achhi side bataiye."),less:t("Both sides are true. Speak about the hard side first.","Dono sides sach hain. Pehle mushkil side bataiye.")};
 function weigh(T,house){const w=touch(T,house),hit=lists.filter(l=>l.ch>=15&&l.ch<=25).flatMap(l=>l.rows).filter(r=>holds(r,T)).map(r=>{const a=alt(r,T);return {...r,ps:planets(a),parts:a.split(" & ").length};}).filter(r=>r.ps.some(p=>w.all.includes(p))&&(r.ps.length<2||r.ps.some(p=>[...w.g,...w.o].includes(p))));
  // the most exact line of a planet is taken, and a line that names more planets takes the place of the single lines of these planets
  const wide=r=>r.ps.length===1&&(alt(r,T).match(/^\w+@([\d,]+)$/)||["",""])[1].split(",").length;
  const key2=r=>alt(r,T).split(" & ").sort().join("&");
  const rows=hit.filter(r=>!hit.some(b=>b!==r&&b.ps.length===1&&b.ps[0]===r.ps[0]&&wide(b)<wide(r))).filter((r,i,a)=>r.ps.length<2||a.findIndex(b=>key2(b)===key2(r))===i).filter(r=>!hit.some(b=>b!==r&&!b.look&&(b.ps.length>r.ps.length||b.ps.length===r.ps.length&&b.parts>r.parts)&&r.ps.every(p=>b.ps.includes(p)))).map(r=>{let d=0,why="";if(r.ps.length===1){const p=r.ps[0],co=L.at(T,T[p]).filter(x=>x!==p),foe=co.filter(x=>L.rel(p,x)==="enemy"),fr=co.filter(x=>L.rel(p,x)==="friend"),s=r.tone==="+"?1:r.tone==="-"?-1:0;
    if(!L.awake(T,p)){d=/ sleeps?\.| soya hai\./.test(first(r.mean))?0:-1;why=t(`${cap(the(p))} sleeps.`,`${N(p)} soya hai.`);}
    else if(s&&foe.length){d=-s;why=t(`${cap(and(foe))} beside it ${foe.length>1?"are enemies":"is an enemy"}.`,`Uske saath baitha ${and(foe)} enemy hai.`);}
    else if(s&&fr.length){d=s;why=t(`${cap(and(fr))} beside it ${fr.length>1?"are friends":"is a friend"}.`,`Uske saath baitha ${and(fr)} friend hai.`);}}
   const n=Math.max(1,Math.min(5,r.pts+d));return {...r,n,d:n-r.pts,why:n===r.pts?"":why};});
  const by={};rows.forEach((r,i)=>{const g=by[r.ps.length>1?"_"+i:r.ps[0]]=by[r.ps.length>1?"_"+i:r.ps[0]]||{p:r.ps[0],s:0,q:0,m:0};g[r.tone==="+"?"s":r.tone==="-"?"q":"m"]+=r.n;});
  const sp=[],qp=[],notes=[];Object.values(by).forEach(({p,s,q,m})=>{if(s&&q){const x=Math.abs(s-q);notes.push(t(`${cap(the(p))} has +${s} and −${q}, so ${x?(s>q?"+":"−")+x+" remains":"nothing remains"}.`,`${N(p)} ke paas +${s} aur −${q} hai, isliye ${x?(s>q?"+":"−")+x+" bachta hai":"kuch nahi bachta"}.`));if(s>q){s=x;q=0;}else{q=x;s=0;}}if(s+m)sp.push(s+m);if(q+m)qp.push(q+m);});
  const S=sp.reduce((a,b)=>a+b,0),Q=qp.reduce((a,b)=>a+b,0);return {...w,rows,notes,sp,qp,S,Q,v:V[S+Q>2&&!S?"only":S+Q>2&&!Q?"clear":verdict(S,Q)]};}
 const sg=r=>r.tone==="+"?"+":r.tone==="-"?"−":"±",sum=(a,z)=>a.length>1?`${a.join(" + ")} = ${z}`:`${z}`;
 const who=(w,h)=>[w.g.length?t(`${cap(and(w.g))} ${w.g.length>1?"sit":"sits"} in house ${h}.`,`${and(w.g)} house ${h} mein ${w.g.length>1?"baithe hain":"baitha hai"}.`):t(`House ${h} is empty.`,`House ${h} khaali hai.`),t(`${cap(and(w.o))} ${w.o.length>1?"own":"owns"} it.`,`Iska owner ${and(w.o)} hai.`),w.s.length?t(`${cap(and(w.s))} ${w.s.length>1?"look":"looks"} at it.`,`${and(w.s)} ise dekh${w.s.length>1?"te hain":"ta hai"}.`):t("No planet looks at it.","Koi planet ise nahi dekhta.")].join(" ");
 const head=`| ${t("The chart has this","Chart mein yeh hai")}{33} | ${t("It means","Iska matlab")} | Points{19} |`;
 const print=(T,h)=>{const w=weigh(T,h);if(!w.rows.length)throw Error("no line for house "+h);return [who(w,h),head,...w.rows.map(r=>`| ${r.words}. | ${first(r.mean)}${r.why?` **${r.why}**`:""} | ${sg(r)}${r.n}${r.d?` (${r.pts} ${r.d>0?"+":"−"} 1)`:""} |`),"",...w.notes.map(n=>"- "+n),`**Support: ${sum(w.sp,w.S)}. ${t("Pressure","Pressure")}: ${sum(w.qp,w.Q)}.** ${w.v}`];};
 return {lists,holds,touch,weigh,print,who,head,first,sg,conditionLine:r=>`!${r.combo?"combo":"if"} ${r.code&&!r.look?`{${r.code}} `:""}${r.words} :: ${r.mean}${r.note?" "+r.note:""}`};}};
