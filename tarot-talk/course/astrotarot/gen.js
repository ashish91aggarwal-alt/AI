// Writes the page files of a book: node gen.js en | hi | en-quick | hi-quick | en-practice | hi-practice
// Pages are written by hand in src/<book>/NN.txt. Lines that start with "%%gen " are replaced here by condition lists and worked weighings, which come from data/.
//   %%gen cards M19 M2          the full page of each card
//   %%gen houses Sun            the planet of a drawn card in the twelve houses        %%gen suits W   a suit in the twelve places of the house spread
//   %%gen pairs Sun             two planet cards together, or mahadasha and antardasha      %%gen combos love   special combinations of one topic
//   %%gen weigh love | M3*,C2,S3r | chart=asha       a worked weighing: * is the main card, r is a reversed card, a point (.) is a break between neighbours
const fs=require("fs"),path=require("path"),book=process.argv[2]||"en";if(/practice/.test(book))process.env.PEOPLE="practice";const lang=book.slice(0,2),L=require("./lib")(lang),{T,TX,N,X,P,R}=L;
const read=f=>{const p=`${__dirname}/data/${f}.${lang}.txt`;return fs.readFileSync(fs.existsSync(p)?p:`${__dirname}/data/${f}.en.txt`,"utf8").split("\n").filter(l=>l&&l[0]!=="#");};
const TONE=L.TONE,G={};
const cs=s=>s.replace(/\.$/,"");
G.cards=a=>a.split(/\s+/).flatMap(c=>{const t=TX[c],o=TONE[c],i=L.info(c),r=(k,s,m,src,p)=>`!${k} ${s} :: ${m} ^ ${c[0]==="M"&&k==="combo"?"":'<i class="q"></i>'}${src} =${p}`,MO=X.srcs.modern;
 const pt=(s,n)=>s+n,ch=L.chartRows(c,t);
 return [c[0]==="M"?"====":"===",`### ${N(c)}`,`%tcard ${c} || ${t.core}`,`%cards 2 || {g}${X.good} :: ${t.good} || {r}${X.care} :: ${t.care}`,`%list card-${c}`,
  r("if",X.love,t.love,MO,pt(o.t[0],3)),r("if",X.work,t.work,MO,pt(o.t[1],3)),r("if",X.money,t.money,MO,pt(o.t[2],3)),r("if",X.home,t.home,MO,pt(o.t[3],3)),
  r("if",X.well,t.well,"Book T","+1"),r("if",X.ill,t.ill,"Book T","-1"),r("if",X.rev,t.rev,"Waite",pt(o.r,3)),
  r("if",ch[0][0],ch[0][1],MO,"+1"),r("if",ch[1][0],ch[1][1],MO,i.k==="c"&&i.s!==undefined?"~1":"-1"),r("if",ch[2][0],ch[2][1],MO,"~1"),
  ...(t.who?[r("if",X.who,t.who,"Book T","~2")]:[]),
  ...(c[0]==="M"?L.decrow(c):[]),
  ...t.x.map(([a,b],k)=>r("combo",X.nx(N(a)),b,MO,pt(o.x[k],4))),
  `%adv ${t.adv} || ${t.say}`,...(i.k==="p"?[...G.houses(i.p,1)]:i.k==="s"?[`%list parts-${c}`,...[0,1,2].map(k=>{const d=T.DEC[i.s*3+k];return `!if ${X.inpart(X.deg(k*10,k*10+10,R[i.s]))} :: ${X.speaks(N(d.code))} ${TX[d.code].good} ^ Book T =+1`;})]:[])];});
const lines=(f,key,fn)=>read(f).filter(l=>l.startsWith(key+" ")).map(fn);
// planet card with the house of the planet:  Sun 1 + text ^ source
G.houses=p=>[`%list house-${p} | ${X.hlist(X.thel(P[p]))}`,...lines("houses",p,l=>{const m=l.match(/^(\w+) (\d+) (.) (.*)$/);if(!m)throw Error(l);return `!if {${p}@${m[2]}} :: ${m[4]} ^ Saravali 30.${T.SEVEN.indexOf(p)*12+ +m[2]+1} =${m[3]}2`;})];
G.suits=s=>[`%list suit-${s}`,...lines("suits",s,l=>{const m=l.match(/^(\w) (\d+) (.) (.*)$/);return `!if ${X.suith(X.suit[s],+m[2],L.HT[m[2]-1][0].toLowerCase())} :: ${m[4]} ^ ${X.srcs.modern} =${m[3]}2`;})];
G.pairs=()=>[`%list pairs`,...read("pairs").map(l=>{const m=l.match(/^(\w+) (\w+) (.) (.*)$/);return `!combo ${m[1]===m[2]?X.twice(P[m[1]]):X.two(N(T.MP[m[1]]),N(T.MP[m[2]]),P[m[1]],P[m[2]])} :: ${m[4]} ^ ${X.srcs.modern} =${m[3]}4`;})];
G.combos=a=>{const [k,ti]=a.split(" | ");return [`%list combo-${k}${ti?" | "+ti:""}`,...lines("combos",k,l=>{const m=l.match(/^(\S+) (\S+) (.) (.*)$/),c=m[2].split("+").map(x=>x.endsWith("r")?N(x.slice(0,-1))+" "+X.rev2:N(x));c.length;return `!combo ${X.together(c)} :: ${m[4]} ^ ${X.srcs.modern} =${m[3]}4`;})];};
G.weigh=a=>L.weigh(a).lines;
// gochar of one planet through the twelve houses from the birth Moon
G.gochar=p=>[`%list ch34-${p.toLowerCase()} | ${X.gt.list(P[p])}`,...Object.entries(L.GT[p]).map(([h,o])=>`!if ${X.gi(P[p],h)} :: ${o.m} ^ Phaladeepika 26 =${o.t}1`)];
// the fixed remedy set, data/remedy: "%%gen remedy Sun" writes the four !rem lines of one planet
const RM={};{let k;for(const l of read("remedy")){if(l[0]==="@")RM[k=l.slice(1)]={};else{const m=l.match(/^(\w+): (.*)$/);RM[k][m[1]]=m[2];}}}
const EL=["Fire","Earth","Air","Water"];
G.remedy=p=>{const r=RM[p],w=X.rm,n=P[p]&&X.thel(P[p]),e=EL.indexOf(p),id=p.toLowerCase(),line=(k,when,what,why,time,care,src)=>`!rem ${id}-${k} | ${when} :: ${what} ~w ${why} ~d ${time}${care?` ~! ${care}`:""} ^ ${src}`;
 if(e>=0)return [line("habit",w.el(X.El[e]),r.habit,w.elwhy(X.el[e]),w.days,"",X.srcs.modern)];
 return ["====",`### ${w.of(n)}`,`**${w.when}:** ${r.when} **${w.measure}:** ${r.measure}`,
  line("habit",/^(Rahu|Ketu)$/.test(p)?w.node(X.the(P[p])):w.first(n),r.habit,r.why,w.days,r.limit,r.src),line("service",w.more(n),r.service,w.swhy(n),w.weeks,"",r.src),
  line("gift",w.instead(n),r.giving,w.gwhy(n),w.once,w.gcare,X.srcs.trad),line("prayer",w.pray(n),r.prayer,w.pwhy,w.days,w.pcare,X.srcs.trad)];};
G.elements=()=>EL.flatMap(e=>G.remedy(e));
// the end of a chapter: combined results, common mistakes, points to remember. The quick notes print the same lines
const GU={};{let n=0;for(const l of read("guide")){const m=l.match(/^(.)\s?(.*)$/);if(m[1]==="@")GU[n=+m[2]]={both:[],mist:[],rem:[]};else if(m[1]==="+")GU[n].both.push(m[2]);else if(m[1]==="x")GU[n].mist.push(m[2].split(" :: "));else if(m[1]==="*")GU[n].rem.push(m[2]);else throw Error("guide: "+l);}}
G.guide=n=>[...GU[n].both.map(x=>`!together ${x} ^ ${X.srcs.modern}`),...GU[n].mist.map(a=>`!mistake ${a.join(" :: ")}`),...GU[n].rem.map(x=>"!point "+x)];
// the heading of a chapter in the quick notes, with the title of the main book
G.topic=n=>["@sec "+fs.readFileSync(`${__dirname}/${lang}/${String(n).padStart(2,"0")}.txt`,"utf8").match(/^@ch \d+ \| (.+?) \|/m)[1]];
// one chapter in the quick notes: "%%gen quick 7" prints the whole chapter with the kit's %guide, and then every card of the chapter. Build the main book first, because pages.py reads the pages of the cards from its PDF
// a list of the main book as a table, with the whole meaning of every line (the kit's %listtop prints only the first sentence)
const whole=(txt,id)=>{const a=txt.split("\n"),k=a.findIndex(l=>l.match(/^%list (\S+)/)?.[1]===id),out=[`| ${X.g.if}{36} | ${X.g.then} | ${X.g.pts}{12} |`];
 for(const l of a.slice(k+1)){if(/^%list |^@|^====|^###? /.test(l))break;const m=l.match(/^!(?:if|combo) (?:\{([^}]+)\} ?)?(.*?) ?:: (.*?) \^ .* =([+~-])(\d)$/);if(m)out.push(`| ${(m[2]||L.say(m[1])).replace(/^./,c=>c.toUpperCase()).replace(/\.?$/,".")} | ${m[3].replace(/ ~([+~x!]) /g,(_,c)=>` **${X.g.mark[c]}:** `)} | <b class="pt ${m[4]==="+"?"up":m[4]==="-"?"dn":"mx"}">${m[4]==="+"?"+":m[4]==="-"?"−":"±"}${m[5]}</b> |`);}
 return out;};
G.quick=n=>{const MAIN=fs.readFileSync(`${__dirname}/${lang}/${String(n).padStart(2,"0")}.txt`,"utf8"),PG=JSON.parse(fs.readFileSync(`${__dirname}/data/pages.${lang}.json`,"utf8")),ids=[],cards=[],topic=[];
 for(const l of MAIN.split("\n")){let m;if(m=l.match(/^%list ((?:card|parts|house)-\w+)/))ids.push(m[1]);else if(m=l.match(/^%tcard (\w+)/))cards.push(m[1]);else if(m=l.match(/^%list (combo-\w+) \| (.*)$/))topic.push([m[1],m[2]]);}
 // chapter 24 has its special combinations by topic, so its tables keep the names of the topics
 if(topic.length)return [`%lesson ${X.g.ch} ${n}, ${X.g.pg} ${PG.ch[n]}`,`### ${X.g.cond}`,...whole(MAIN,`ch${n}-three`),`### ${X.g.spec}`,...topic.flatMap(([k,t])=>[`#### ${t}`,...whole(MAIN,k)]),...G.guide(n)];
 return [`%guide ch=${n}${ids.length?" skip="+ids.join(","):""}`,...cards.flatMap((c,k)=>{const i=L.info(c);return [...(k?[]:[`### ${X.g.cards}`]),`%qcard ${c} ${PG.card[c]}`,...(i.k==="p"?[`#### ${X.hlist(X.thel(P[i.p]))}`,...whole(MAIN,`house-${i.p}`)]:[])];})];};
if(require.main===module){const S=`${__dirname}/src/${book}`,O=`${__dirname}/${book}`;fs.mkdirSync(O,{recursive:true});
 for(const f of fs.readdirSync(O))if(/^\d.*\.txt$/.test(f))fs.unlinkSync(O+"/"+f);
 for(const f of fs.readdirSync(S).filter(f=>/^\d.*\.txt$/.test(f)))fs.writeFileSync(O+"/"+f,fs.readFileSync(S+"/"+f,"utf8").split("\n").flatMap(l=>{const m=l.match(/^(@@ )?%%gen (\w+) ?(.*)$/);if(!m)return [/^%(tick|marks) /.test(l)&&X.fixed?Object.entries(X.fixed).reduce((a,[e,h])=>a.replace(e,h),l):l];if(!G[m[2]])throw Error(f+" "+l);return G[m[2]](m[3]).map(x=>(m[1]||"")+x);}).join("\n"));}
module.exports=G;
