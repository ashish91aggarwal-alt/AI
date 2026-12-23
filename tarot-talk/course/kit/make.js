// Builds one book: a folder with book.json and numbered .txt pages -> A4 PDF.
// Usage: node make.js <book folder> [chapter range, e.g. 0-5] [output name].   See README.md for the page language.
const fs=require("fs"),path=require("path"),{chromium}=require("playwright");
const args=process.argv.slice(2);if(!args[0]){console.log("node make.js <book folder> [0-99] [name]");process.exit(2);}
const BD=path.resolve(args[0]),range=(args[1]||"0-99").split("-").map(Number),B=JSON.parse(fs.readFileSync(BD+"/book.json"));
const out=args[2]||B.file||path.basename(BD),OUT=path.resolve(BD,B.out||"../out"),W={...require("./lang")[B.lang||"en"],...(B.words||{})}; // a book may rename the fixed words, for example "Level" to "Part"
const TH=typeof B.theme==="object"?B.theme:JSON.parse(fs.readFileSync(__dirname+"/themes.json"))[B.theme||"basic"];
const K=require("./comps")(TH,W);
// a course may add its own drawings: "draw": "../draw.js" in book.json, a file that exports (theme, words, comps) => ({name(a,f){...}})
if(B.draw)Object.assign(K.C,require(path.resolve(BD,B.draw))(TH,W,K));
const shade=(hex,k)=>"#"+[1,3,5].map(i=>Math.round(parseInt(hex.substr(i,2),16)*(1-k)+(k<0?0:255*k*.55)).toString(16).padStart(2,"0")).join("");
const LV=(B.levels||["Start"]).map((n,i)=>[TH.levels?TH.levels[i]:i%2?shade(TH.main,.22):TH.main,n]);
// a book may bring its own facts (master.js), words that need explaining (lexicon.json) and extra style rules (style.json)
const CD=path.resolve(BD,B.charts||"."),CJ=f=>fs.existsSync(CD+"/"+f)?JSON.parse(fs.readFileSync(CD+"/"+f)):{};
const load=(f,d)=>fs.existsSync(BD+"/"+f)?JSON.parse(fs.readFileSync(BD+"/"+f)):d;
const M=require("./master")(B.lang||"en",CJ("score.json"));if(fs.existsSync(BD+"/facts.js"))Object.assign(M.DATA,require(BD+"/facts.js")(M));
// a book may also bring its own page parts: comps.js, module.exports=(K,M,W)=>({name:(text,format)=>html}), and its own book.css
if(fs.existsSync(BD+"/comps.js"))Object.assign(K.C,require(BD+"/comps.js")(K,M,W));
const ST=JSON.parse(fs.readFileSync(`${__dirname}/style-${B.lang||"en"}.json`)),SX=load("style.json",{});
const STYLE={spelling:{...ST.spelling,...SX.spelling},banned:[...ST.banned,...(SX.banned||[])]};
// a course for students who finished the basic course sets "knowsBasic": true and lists only its own new words in lexicon.json
const LEX=[...(B.knowsBasic?[]:ST.terms),...load("lexicon.json",[])];
const COVER=[B.title,B.subtitle,B.blurb],CH=CJ("charts.json");Object.assign(K.charts,CH);
const NOLINT=!!B.nolint,paint=h=>h.replace(/#7A1F2B/g,TH.main).replace(/#A8801A/g,TH.gold);
const pagesOf=d=>fs.readdirSync(d).filter(f=>/^\d.*\.txt$/.test(f)).sort(),files=pagesOf(BD);
// condition lists (conds.js). A quick guide or practice book names its main book, "mainBook": "../en", and prints lines from the lists there
const MB=path.resolve(BD,B.mainBook||".");B.pages=fs.existsSync(MB+"/pages.json")?JSON.parse(fs.readFileSync(MB+"/pages.json")):{};const main=pagesOf(MB).map(f=>[f,fs.readFileSync(MB+"/"+f,"utf8")]),CO=require("./conds")({W,B,charts:CH,score:CJ("score.json"),main});
// complete consultations and the fixed set of remedies (clients.js)
const CL=require("./clients")({W,B,CO,main}),words=l=>{const x=CL.words(l);return x===null?CO.words(l):x;};
const PR=B.practice?require("./practice")({M,W,B,BD,charts:CH,conds:CO}):null;
// chapter -> volume, so that "page 45 of Volume 1" gets enough room before the real number is known
const CHV={};{let v=0;for(const f of files)for(const l of fs.readFileSync(BD+"/"+f,"utf8").split("\n")){let m;if(m=l.match(/^@volume (\d)/))v=+m[1];else if(m=l.match(/^@ch (\d+)/))CHV[m[1]]=v;}}
const far=v=>W.volpage.replace("{p}","000").replace("{v}",v);
const blocks=[],terms=[],toc=[],stream=[];let level=0,ch=null,where="",vol=0;
const esc=s=>s;
function fmt(s,note=true){return esc(s).replace(/\[\[([^|\]]+)\|([^\]]+)\]\]/g,(_,t,d)=>{if(note)terms.push({t,d,vol,ch:ch?ch.n:0});stream.push({def:t,where});return `<b class="term" data-term="${t}">${t}</b> (${d})`;}).replace(/\{r:([\w-]+)\}/g,(_,id)=>CL.number(id)).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/\{([psac])(\d+)\}/g,(_,k,n)=>{const id={p:"ch",s:"sh",a:"an",c:"cl"}[k]+n;return `<a class="pr" data-ref="${id}" href="#${id}">${k==="p"&&CHV[n]!==undefined&&CHV[n]!==vol?far(CHV[n]):W.page+" 000"}</a>`;});}
const plain=s=>s.replace(/<style[\s\S]*?<\/style>/g," ").replace(/<[^>]+>/g," ");
function push(html,o={}){[].concat(html).forEach((h,i)=>blocks.push({html:paint(h),level,vol,run:ch?`${ch.n?`${W.chapter} ${ch.n}: `:""}${ch.t}`:LV[level][1],...o,keep:o.keep||false}));}
const NAMES=W.box;
let quiz=[],qfrom=1;const style=[];
function flush(){if(!quiz.length)return;const q=quiz,n0=qfrom;quiz=[];qfrom=1;
  push(`<h2 class="qz">${W.quiz}</h2>`,{keep:true});push(`<ol class="q" start="${n0}">${q.map(x=>`<li>${fmt(x[0])}</li>`).join("")}</ol>`,{keep:true});   // questions move with their answers, so both stay on one page
  push(`<div class="ans"><b>${W.answers}:</b> ${q.map((x,i)=>`<b>${i+n0}.</b> ${fmt(x[1])}`).join(" ")}</div>`);}
// master facts and style gate: same names, spellings and facts on every page
const expand=t=>CL.expand(CO.expand(t)).replace(/^%data (\w+)$(?=(\n\|\|)?)/gm,(_,k,cap)=>{if(!M.DATA[k])throw Error("no data "+k);return "\n"+M.DATA[k]().join("\n")+(cap?"":"\n");});   // a chart from %data keeps the "|| caption" line that follows it
const SPELL=new Map(Object.entries(STYLE.spelling).filter(([a,b])=>a!==b.toLowerCase())),BAN=STYLE.banned.map(([re,why])=>[new RegExp(re),why]);
function lint(txt,file){txt.split("\n").forEach((l,i)=>{const w=file+":"+(i+1);l=words(l);if(l.startsWith("%%"))return;const body=(SX.titles||[]).reduce((b,t)=>b.split(t).join(""),l.replace(/^%\w+/,""));   // a book may bring its own set phrases as "titles" in style.json
  for(const x of (ST.titles||[]).reduce((b,t)=>b.split(t).join(""),body).replace(/\|[^\]|]*\]\]/g,"]]").match(/(?<![\w\/#])[A-Za-z]+(?![\w=])/g)||[]){const v=SPELL.get(x.toLowerCase());if(v)style.push(`${w} spelling ${x} -> ${v}`);}
  for(const [re,why] of BAN){const m=body.match(re)||body.match(new RegExp(re.source,"i"));if(m)style.push(`${w} "${m[0]}": ${why}`);}
  let m;if((m=l.match(/^%sign (\d+) \| (.+)$/))&&m[2].trim()!==M.SIGNWORD[m[1]-1])style.push(`${w} sign words differ from master.js: ${m[2]}`);
  if((m=l.match(/^%house (\d+) \| (.+?) \| (.+)$/))&&(m[2].trim()!==M.HOUSE[m[1]-1][0]))style.push(`${w} house name differs from master.js: ${m[2]}`);
  if((m=l.match(/hl=([\w,]+)/))&&!(B.freeColours||[]).includes(parseInt(file)))m[1].split(",").forEach(x=>{const n=parseInt(x),c=x.replace(/\d+/,"");if(!"np".includes(c)&&c!==M.COL(n))style.push(`${w} house ${n} is coloured ${c}, the book colour is ${M.COL(n)}`);});
  if(/^%kundli/.test(l)&&/\blagna=(\d+)/.test(l)&&!(+RegExp.$1>=1&&+RegExp.$1<=12))style.push(w+" rising sign must be 1 to 12");
 });}
function parse(txt,file){txt=expand(txt);if(!NOLINT)lint(txt,file);const L=txt.split("\n");let i=0;
  const inr=()=>ch?(ch.n||0)>=range[0]&&(ch.n||0)<=range[1]:true;
  while(i<L.length){let l=L[i].trimEnd();where=file+":"+(i+1);const i0=i;i++;
    if(!l||l.startsWith("%%"))continue;
    let m;
    if(quiz.length&&!l.startsWith("??"))flush();
    if(m=l.match(/^@volume (\d) \| (.+?) \| (.+)$/)){vol=+m[1];level=0;ch=null;push("",{cover:[COVER[0],m[2],m[3],`${W.volume} ${vol}`]});}
    else if(m=l.match(/^@level (\d) \| (.+?) \| (.+?) \| (.+)$/)){level=+m[1];ch=null;toc.push({lv:level,t:m[2],s:m[3],vol});push(`<div class="lvl" id="lv${level}"><small>${W.level} ${level}</small><h1>${m[2]}</h1><p>${m[3]}</p><h3>${W.after}:</h3><ul>${m[4].split(";").map(x=>`<li>${x.trim()}</li>`).join("")}</ul></div>`,{full:true});}
    else if(m=l.match(/^@ch (\d+) \| (.+?) \| (.+)$/)){ch={n:+m[1],t:m[2]};toc.push({ch:ch.n,t:m[2],lv:level,vol});push(`<div class="cho" id="ch${ch.n}"><i>${ch.n}</i><div><h1>${m[2]}</h1><p>${fmt(m[3])}</p></div></div>`,{brk:true});}
    else if(m=l.match(/^@sec (.+)$/)){ch={n:0,t:m[1]};const id="sec"+blocks.length;toc.push({sec:id,t:m[1],lv:level,vol});push(`<h1 class="sec" id="${id}">${m[1]}</h1>`,{brk:true,keep:true});}
    else if(l.startsWith("@client "))push(CL.header(l,where,fmt),{brk:true});
    else if(/^%step /.test(l))push(CL.step(l,where),{keep:true});
    else if(l.startsWith("!ask "))push(CL.askbox(l,where,fmt));
    else if(l.startsWith("!rem ")){const g=[[l,where]];while(i<L.length&&L[i].startsWith("!rem ")){g.push([L[i].trimEnd(),file+":"+(i+1)]);i++;}push(CL.table(g,fmt),{table:true});}
    else if(m=l.match(/^@can (.+)$/))push(`<div class="can"><b>${W.can}:</b><ul>${m[1].split(";").map(x=>`<li>${x.trim()}</li>`).join("")}</ul></div>`);
    else if(l==="===")push("",{pb:true});else if(l==="====")push("",{pb:true,hard:true});
    else if(l.startsWith("#### "))push(`<h4 class="gh">${fmt(l.slice(5))}</h4>`,{keep:true});
    else if(l.startsWith("### "))push(`<h3>${fmt(l.slice(4))}</h3>`,{keep:true});
    else if(l.startsWith("## "))push(`<h2>${fmt(l.slice(3))}</h2>`,{keep:true});
    else if(l.startsWith(">> "))push(`<p class="lead">${fmt(l.slice(3))}</p>`);
    else if(l.startsWith("^ "))push(`<p class="src">${W.source}: ${fmt(l.slice(2))}</p>`);
    else if(m=l.match(/^%list [\w-]+(?: (\|\|?) (.+))?$/)){if(m[1]==="|")push(`<h3>${fmt(m[2])}</h3>`,{keep:true});}
    else if(m=l.match(/^!(if|combo) /)){const g=[[l,where]];while(i<L.length&&L[i].startsWith(`!${m[1]} `)){g.push([L[i].trimEnd(),file+":"+(i+1)]);i++;}
      const pb=blocks[blocks.length-1];if(pb&&/^<p>/.test(pb.html)&&pb.html.length<260)pb.keep=true;push(CO.table(g,fmt),{table:true});}
    else if(m=l.match(/^!(together|mistake|point) /)){const g=[[l,where]];while(i<L.length&&L[i].startsWith(`!${m[1]} `)){g.push([L[i].trimEnd(),file+":"+(i+1)]);i++;}
      const tag=B.mainBook?"h3":"h2";push(`<${tag}>${CO.NOTE[m[1]]}</${tag}>`,{keep:true});push(CO.notes(g,fmt),{table:m[1]!=="point"});}
    else if(m=l.match(/^!(\w+) (.+)$/)){let b=m[2],src="",weak="";const k=m[1];if(!NAMES[k])throw Error(where+" box "+k);const c=b.indexOf("::");if(c>0){src=b.slice(0,c).trim();b=b.slice(c+2).trim();}const w=b.search(/~[~+!n]/);let wl=W.weak["~~"];if(w>0){wl=W.weak[b.substr(w,2)];weak=b.slice(w+2).trim();b=b.slice(0,w).trim();}
      push(`<div class="box ${k}"><h4>${NAMES[k]}</h4><p>${b.split("//").map(x=>fmt(x.trim())).join("</p><p>")}</p>${weak?`<p class="wk"><b>${wl}:</b> ${fmt(weak)}</p>`:""}${src?`<cite>${fmt(src)}</cite>`:""}</div>`);}
    else if(m=l.match(/^\?\? (.+?) :: (.+)$/))quiz.push([m[1],m[2]]);
    else if(m=l.match(/^%(\w+)\s*(.*)$/)){let a=m[2];while(i<L.length&&/^\s*\|\|/.test(L[i])){a+=" "+L[i].trim();i++;}
      if(m[1]==="quizfrom"){qfrom=+a;continue;}
      if(m[1]==="glossary"){glossary();continue;}
      if(m[1]==="answerhead"){const [n,h]=a.split(" | ");push(`<h2 class="anh" id="an${n}" data-t="${h}"><i>${n}</i>${h}<small>${fmt(W.practice.sheet+": {s"+n+"}")}</small></h2>`,{keep:true});continue;}
      if(m[1]==="lesson"){push(`<p class="src lsn"><b>${W.lesson}:</b> ${a}</p>`,{keep:true});continue;}
      if(m[1]==="toc"){push("",{toc:true});continue;}
      if(!K.C[m[1]])throw Error(where+" component "+m[1]);push(K.C[m[1]](a,fmt));}
    else if(l.startsWith("- ")||/^\d+\. /.test(l)){const ol=!l.startsWith("- "),it=[l];while(i<L.length&&(ol?/^\d+\. /:/^- /).test(L[i])){it.push(L[i]);i++;}push(`<${ol?'ol class="q"':"ul"}>${it.map(x=>`<li>${fmt(x.replace(/^(- |\d+\. )/,""))}</li>`).join("")}</${ol?"ol":"ul"}>`);}
    else if(l.startsWith("|")){const rows=[l];while(i<L.length&&L[i].startsWith("|")){rows.push(L[i].trimEnd());i++;}
      const cell=r=>r.replace(/\[\[([^|\]]+)\|/g,"[[$1\u0001").replace(/^\||\|$/g,"").split("|").map(x=>fmt(x.replace(/\u0001/g,"|").trim()));const h=cell(rows[0]);
      const pb=blocks[blocks.length-1];if(pb&&/^<p>/.test(pb.html)&&pb.html.length<260)pb.keep=true;   // a short line that introduces a table stays with it
      const plain=x=>x.replace(/<[^>]+>/g,"").length,body=rows.slice(1).map(cell),lead=!h.some(x=>/\{\d+/.test(x))&&h.length<5&&body.some(c=>plain(c[0])>32)&&body.every(c=>c.slice(1).every(x=>plain(x)<13));   // long first column with short values beside it
      const tall=(h.join(" ").match(/\{\d+\/(\d+)\}/)||[])[1];push(`<table${tall?` style="--h:${tall}px"`:""} class="gt n${h.length}${lead?" lead":body.length&&h.length<5&&body.every(c=>/^\d{1,2}(\.\d{1,2})?$/.test(c[0]))?" num":""}"><thead><tr>${h.map(x=>{const w=x.match(/^(.*)\{(\d+)(?:\/\d+)?\}$/);return w?`<th style="width:${w[2]}%">${w[1]}</th>`:`<th>${x}</th>`;}).join("")}</tr></thead><tbody>${rows.slice(1).map(r=>{const c=cell(r);if(c.length!==h.length)throw Error(where+" table columns "+r);return `<tr${c.slice(1).every(x=>!x)?' class="fill"':''}><th>${c[0]}</th>${c.slice(1).map(x=>`<td>${x}</td>`).join("")}</tr>`}).join("")}</tbody></table>`,{table:true});}
    else if(l.startsWith("@")||l.startsWith("!")||l.startsWith("?"))throw Error(where+" bad line "+l.slice(0,60));
    else push(`<p>${fmt(l)}</p>`);
    if(!l.startsWith("@volume")&&!l.startsWith("@level")&&!l.startsWith("@ch")&&!l.startsWith("@sec")&&!l.startsWith("@client")&&!l.startsWith("%toc"))stream.push({txt:L.slice(i0,Math.max(i,i0+1)).map(words).join(" ").trim(),where});
  }flush();}
function glossary(){const seen={};terms.forEach(t=>{const k=t.t.toLowerCase();if(!seen[k])seen[k]=t;});const g=Object.values(seen).sort((a,b)=>a.t.localeCompare(b.t));
  for(let i=0;i<g.length;i+=2)push(`<div class="gl">${g.slice(i,i+2).map(t=>`<div><b>${t.t[0].toUpperCase()+t.t.slice(1)}</b> <span>${t.d}</span> <a data-refterm="${t.t}">${t.vol!==vol?`${W.volume} ${t.vol}, `:""}p.000</a></div>`).join("")}</div>`);}
const known=[]; // words explained in chapters that are left out of a part build
for(const f of files){const n=+f.slice(0,2);let src=fs.readFileSync(BD+"/"+f,"utf8");if(PR)src=PR.expand(src,f);if(n<range[0]||n>range[1]){if(n<range[0])(fs.readFileSync(BD+"/"+f,"utf8").match(/\[\[[^|\]]+\|/g)||[]).forEach(x=>known.push(x.slice(2,-1)));continue;}parse(src,f);}
if(PR&&range[1]>=99&&PR.left().length)throw Error("no %answers line after sheets "+PR.left().join(", "));
// gate: no astrology word before its explanation. stream keeps reading order (definitions are logged just before their line's text)
const defd=new Set(),errs=[];const G={};known.forEach(d=>{for(const [k,re] of LEX)if(new RegExp(`^(${re})$`,"i").test(d))defd.add(k);defd.add(d.toLowerCase());});
if(!NOLINT)stream.forEach((s,ix)=>{if(s.def){for(const [k,re] of LEX)if(new RegExp(`^(${re})$`,"i").test(s.def))defd.add(k);defd.add(s.def.toLowerCase());return;}
  const soft=/^(@can|#)/.test(s.txt);const soon=(re)=>soft&&stream.slice(ix,ix+26).some(z=>z.def&&new RegExp(`^(${re})$`,"i").test(z.def));
  const t=s.txt.replace(/^%\w+/,"").replace(/\[\[([^|\]]+)\|([^\]]+)\]\]/g," $2 ");for(const [k,re] of LEX){if(defd.has(k)||G[k])continue;if(new RegExp(`\\b(${re})\\b`,"i").test(t)&&!soon(re)){G[k]=1;errs.push(`${s.where} uses "${k}" before it is explained: ${t.slice(0,90)}`);}}});
const fdir=__dirname+"/fonts";
const face=(fam,pkg,w,sub="latin",st="normal")=>`@font-face{font-family:"${fam}";font-weight:${w};font-style:${st};src:url(data:font/woff2;base64,${fs.readFileSync(`${fdir}/${pkg}-${sub}-${w}-${st}.woff2`).toString("base64")})}`;
const fonts=[face("Cinzel","cinzel",600),face("Cinzel","cinzel",700),...[400,500,600,700].map(w=>face("Poppins","poppins",w)),face("Noto Sans Symbols","noto-sans-symbols",500,"symbols")].join("\n");
const css=`:root{--main:${TH.main};--deep:${TH.deep};--gold:${TH.gold};--shine:${TH.shine};--paper:${TH.paper}}`+fs.readFileSync(__dirname+"/book.css","utf8")+(B.practice?"\n.gt tr:has(td:empty){height:var(--h,39px)}.gt tr:has(td:empty)>*{vertical-align:middle}":"")+(B.mainBook&&!B.practice?"\n.gt td,.gt th{padding:5px 9px}.gt{line-height:1.36}.gt.nte p{margin:0}":"")+(B.css||"")+(fs.existsSync(BD+"/book.css")?fs.readFileSync(BD+"/book.css","utf8"):"");
const cover=K.wheel(235,{gold:TH.shine,pale:"#fbf3da"});
(async()=>{
 const b=await chromium.launch(),p=await b.newPage({viewport:{width:794,height:1123}});
 await p.setContent(`<!doctype html><html lang="${B.lang==="hi"?"hi-Latn":"en"}"><head><meta charset="utf-8"><title>${COVER[0]}: ${COVER[1]}, Tarot Talk By Sakshi</title><style>${fonts}\n${css}</style></head><body></body></html>`);
 await p.emulateMedia({media:"print"});await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())));
 const rep=await p.evaluate(({blocks,toc,LV,cover,mini,full,COVER,W,NOLINT,names,guide})=>{
  let pages=[],cur=null,inn=null;const H=()=>inn.clientHeight;
  const mk=(o)=>{const s=document.createElement("section");s.className="page"+(o.cls?" "+o.cls:"");s.style.setProperty("--pc",LV[o.level][0]);s.innerHTML=(o.level&&!o.cls?`<div class="tabs">${LV.slice(1).map((l,i)=>`<i style="background:${l[0]}" class="${i+1===o.level?"on":""}">${i+1}</i>`).join("")}</div>`:"")+`<div class="in"></div><footer><span>Tarot Talk By Sakshi</span><span>${o.run||""}</span><b></b></footer>`;document.body.appendChild(s);pages.push(s);cur=s;inn=s.querySelector(".in");s._o=o;s.dataset.vol=o.vol||0;return s;};
  const over=()=>{const l=inn.lastElementChild;return l&&l.offsetTop+l.offsetHeight>H()+1;};
  const add=(html)=>{const t=document.createElement("template");t.innerHTML=html;const e=t.content.firstElementChild;inn.appendChild(e);return e;};
  const front=(c,o)=>{mk({...o,level:0,cls:"cover"});inn.innerHTML=`<div class="brand">Tarot Talk By Sakshi</div><div class="wheel">${cover}<div class="hub">${mini}</div></div>${c[3]?`<div class="volno">${c[3]}</div>`:""}<h1>${c[0]}</h1><h2>${c[1]}</h2><p>${c[2]}</p>`;};
  if(full&&!blocks.some(k=>k.cover))front(COVER,{});
  const tall=[];let force=true;
  const used=()=>{const l=inn&&inn.lastElementChild;return l?(l.offsetTop+l.offsetHeight)/H():0;};
  // a short tail page is pulled back by tightening the page before it
  const settle=()=>{const i=pages.indexOf(cur);if(i<1||cur._o.cls||cur._seg||used()>.42)return;const pr=pages[i-1];if(pr._o.cls)return;const pin=pr.querySelector(".in"),n=pin.children.length,mv=[...inn.children];if(mv[0].tagName==="TABLE"&&pin.lastElementChild.tagName==="TABLE")return;
    // the last rows of a split table go back into their table, so its heading is never printed twice on one page
    const pt=pin.lastElementChild,split=mv[0].classList.contains("cont")&&mv[1]&&mv[1].tagName==="TABLE"&&pt.tagName==="TABLE"&&mv[1].className===pt.className,body=split&&pt.querySelector("tbody"),rows=split?[...mv[1].querySelectorAll("tbody>tr")]:[],rest=split?mv.slice(2):mv;
    for(const t of ["tight","tight tighter"]){pr.className="page "+t;rows.forEach(r=>body.appendChild(r));rest.forEach(m=>pin.appendChild(m));const l=pin.lastElementChild;if(l.offsetTop+l.offsetHeight<=pin.clientHeight+1){cur.remove();pages.pop();cur=pr;inn=pin;return;}rows.forEach(r=>mv[1].querySelector("tbody").appendChild(r));rest.forEach(m=>inn.appendChild(m));}
    pr.className="page";};
  const tocHTML=v=>{const r=[];let g=[];toc.forEach(x=>{if(x.t===W.contents||(x.vol||0)!==v)return;if(x.s){r.push(`<h3 class="tl" style="--pc:${LV[x.lv][0]}"><i>${x.lv}</i>${x.t}<small>${x.s}</small></h3>`);}else r.push(`<a class="tr" style="--pc:${LV[x.lv][0]}" href="#${x.ch?"ch"+x.ch:x.sec}"><em>${x.ch||""}</em><span>${x.t}</span><b data-toc="${x.ch?"ch"+x.ch:x.sec}">000</b></a>`);});return r;};
  for(let i=0;i<blocks.length;i++){const k=blocks[i];
   if(k.pb){settle();if(used()>(k.hard?0:.66)||!inn)force=true;continue;}
   if((k.brk||k.full||k.cover)&&cur)settle();
   if(k.cover){front(k.cover,{vol:k.vol});force=true;continue;}
   if(k.full){mk({level:k.level,vol:k.vol,cls:"level"});add(k.html);force=true;continue;}
   if(k.toc){tocHTML(k.vol||0).forEach((h,j,a)=>{const e=add(h);const head=h.startsWith("<h3");if(over()||head&&(e.offsetTop+140>H())){e.remove();mk(k);add(h);}});continue;}
   if(force||k.brk||!inn){mk(k);cur._seg=true;force=false;}
   let e=add(k.html);
   if(k.table&&over()){ // a table that fits on one page moves there whole; a longer one is split by rows, with its heading repeated
     const pv0=[];let q=e.previousElementSibling;while(q&&q.dataset.keep){pv0.unshift(q);q=q.previousElementSibling;}
     const top=(pv0[0]||e).offsetTop/H(),need=e.offsetHeight+pv0.reduce((s,x)=>s+x.offsetHeight+16,0);
     if(q&&top>(guide||e.classList.contains("ifs")?.8:.5)&&need<H()-20){mk(k);pv0.forEach(c=>inn.appendChild(c));inn.appendChild(e);if(!over())continue;}
     const rows=[...e.querySelectorAll("tbody>tr")];const headHTML=e.querySelector("thead").outerHTML,cls=e.className;let tb=e.querySelector("tbody");rows.forEach(r=>r.remove());let moved=false;
     for(const r of rows){tb.appendChild(r);if(over()){r.remove();const first=!tb.children.length;const old=tb.closest("table");const hd=[];const hs=[...inn.querySelectorAll('h1.sec,h2,h3,h4.gh')].filter(x=>!x.closest('.box,.ks,.gb,.lvl'));const ht=!first&&hs.length?(e=>e.dataset.t||e.textContent.replace(/ \([^()]*\)$/,''))(hs.pop()):'';if(first)for(let pv=old.previousElementSibling;pv&&pv.dataset.keep;pv=pv.previousElementSibling)hd.unshift(pv);mk(k);hd.forEach(x=>inn.appendChild(x));if(ht)add(`<h3 class="cont">${ht} (${W.cont})</h3>`);if(first)old.remove();const n=add(`<table class="${cls}">${headHTML}<tbody></tbody></table>`);tb=n.querySelector("tbody");tb.appendChild(r);}}
     continue;}
   if(k.keep)e.dataset.keep=1;
   if(over()){const carry=[];let pv=e.previousElementSibling;while(pv&&pv.dataset.keep){carry.unshift(pv);pv=pv.previousElementSibling;}
     if(e===inn.firstElementChild){tall.push(k.html.slice(0,90));continue;}
     if(!pv){ if(carry.length===0||true){tall.push(k.html.slice(0,90));continue;} }
     mk(k);carry.forEach(c=>inn.appendChild(c));inn.appendChild(e);if(over())tall.push(k.html.slice(0,90));}
  }
  if(cur)settle();
  // numbers and links
  // each volume counts its own pages; a page of the other volume is printed as "page 45 of Volume 1"
  const count={};pages.forEach(s=>{const v=s.dataset.vol;s._n=count[v]=(count[v]||0)+1;s.querySelector("footer b").textContent=s._n;if(+v){const f=s.querySelector("footer span");f.textContent=`${f.textContent} • ${W.volume} ${v}`;}});
  const pg=el=>el.closest(".page"),at=el=>pg(el)._n,lab=s=>(+s.dataset.vol?`${s.dataset.vol}-`:"")+s._n,same=(a,b)=>pg(a).dataset.vol===pg(b).dataset.vol;
  document.querySelectorAll("[data-toc]").forEach(e=>{const t=document.getElementById(e.dataset.toc);e.textContent=t?at(t):"";});
  document.querySelectorAll("[data-ref]").forEach(e=>{const t=document.getElementById(e.dataset.ref);e.textContent=!t?W.later:same(e,t)?W.page+" "+at(t):W.volpage.replace("{p}",at(t)).replace("{v}",pg(t).dataset.vol);if(t&&!same(e,t))e.dataset.far=1;if(!t)e.removeAttribute("href");});
  const first={};document.querySelectorAll("[data-term]").forEach(e=>{const k=e.dataset.term.toLowerCase();if(!first[k]){first[k]=e;e.id="t"+Object.keys(first).length;}});
  document.querySelectorAll("[data-refterm]").forEach(e=>{const t=first[e.dataset.refterm.toLowerCase()];if(t){e.textContent=(same(e,t)?"":`${W.volume} ${pg(t).dataset.vol}, `)+"p."+at(t);e.href="#"+t.id;if(!same(e,t))e.dataset.far=1;}});
  const wide=[],small=new Set(),fill=[];
  pages.forEach((s,i)=>{if(s._o.cls)return;const n=s.querySelector(".in"),b=n.getBoundingClientRect(),l=n.lastElementChild;fill.push([lab(s),Math.round(100*(l.offsetTop+l.offsetHeight)/n.clientHeight)]);
   if(l.offsetTop+l.offsetHeight>n.clientHeight+3)wide.push(lab(s)+": below the page end: "+l.textContent.slice(0,40));
   n.querySelectorAll("*").forEach(e=>{if(e.closest("svg"))return;const r=e.getBoundingClientRect();if(r.width&&(r.right>b.right+2||r.left<b.left-2))wide.push(lab(s)+":"+e.tagName+"."+e.className+":"+e.textContent.slice(0,30));if(["P","LI","TD","DD"].includes(e.tagName)&&!e.classList.contains("src")&&parseFloat(getComputedStyle(e).fontSize)<16)small.add(e.tagName+"."+e.className+":"+e.textContent.slice(0,30));});});
  // complete sentences only: running text must end like a sentence, a table cell of four or more words too
  const half=[];if(!NOLINT)pages.forEach((s,i)=>{if(s._o.cls)return;s.querySelectorAll(".in p,.in ul>li,.in ol>li,.in td,.hf span").forEach(e=>{if(e.closest(".can,.lvl,.kcap,.facts,.src")||e.classList.contains("src")||e.querySelector("p"))return;const t=e.textContent.trim(),w=t.split(/\s+/).filter(x=>/[A-Za-z]/.test(x)).length,cell=e.tagName==="TD"||e.tagName==="SPAN";const list=/,/.test(t)&&t.split(/, | and | aur /).every(x=>x.split(" ").length<=4)||/^[A-Z][\w ]+ (Chapter )?\d+[\d.-]*(,|$)/.test(t);if(!w||/_{6}/.test(t)||cell&&(/^The person's own planet/.test(t)||/^Client ka apna planet/.test(t)||w<4||list||/^[+−\d]/.test(t))||/^[\w ,'()/+-]{1,28}:$/.test(t))return;if(cell&&!t.replace(new RegExp(`\\b(${names}|and|aur)\\b|[, ()\\d]`,"g"),""))return;if(!/[.?!:…]["”')]*$/.test(e.querySelector("cite")?t.slice(0,-e.querySelector("cite").textContent.length).trim():t))half.push(`page ${lab(s)}: ${t.slice(0,80)}`);});});
  document.querySelectorAll("[data-far]").forEach(e=>e.removeAttribute("href"));   // the volumes are separate files, so a link between them would go nowhere
  return {half,n:pages.length,vols:Object.entries(count).filter(x=>+x[0]),tall,wide:wide.slice(0,20),small:[...small].slice(0,10),fill,at:Object.fromEntries(toc.filter(x=>x.ch).map(x=>{const t=document.getElementById("ch"+x.ch);return [x.ch,t?[+pg(t).dataset.vol,at(t)]:0];}).concat([...document.querySelectorAll(".clh[id]")].map(e=>["c"+e.id.slice(2),[+pg(e).dataset.vol,at(e)]])).filter(x=>x[1])),starts:toc.filter(x=>x.ch).map(x=>{const t=document.getElementById("ch"+x.ch);return x.ch+":"+(t?at(t):"-")}).join(" ")};
 },{blocks,toc,LV,cover,mini:K.kundli(150,{line:TH.shine,bg:TH.deep,sw:1.6}),full:range[0]===0,COVER,W:JSON.parse(JSON.stringify(W)),NOLINT,names:[...Object.values(W.planets),...W.signs].join("|"),guide:!!B.mainBook&&!B.practice});
 // a book with any mistake found by the checks is only written as a draft, never as the real PDF
 const miss=range[1]>=99?CO.left():[],unset=range[1]>=99?CL.left():[];
 const name=out+(miss.length||unset.length||rep.tall.length||rep.wide.length||rep.small.length||errs.length||style.length||rep.half.length?"-draft":"");
 fs.mkdirSync(OUT,{recursive:true});fs.writeFileSync(`${OUT}/${name}.html`,await p.content());
 const pdf=f=>p.pdf({path:`${OUT}/${f}.pdf`,format:"A4",printBackground:true,preferCSSPageSize:true,outline:true,tagged:true,timeout:300000});
 if(rep.vols.length<2)await pdf(name);
 else for(const [v] of rep.vols){await p.evaluate(v=>document.querySelectorAll(".page").forEach(s=>{s.style.display=s.dataset.vol===v?"":"none";}),v);await pdf(name.replace(/(-draft)?$/,`-volume-${v}$1`));}
 await b.close();
 console.log("pages",rep.n,...rep.vols.map(([v,n])=>`| volume ${v}: ${n}`),"| chapters start",rep.starts);console.log("low fill:",rep.fill.filter(x=>x[1]<55).map(x=>x.join("=")).join(" "));
 if(!B.mainBook&&CO.lists.length){const n=CO.count(),no=toc.filter(x=>x.ch&&!n[x.ch]).map(x=>x.ch);console.log(`condition lines: ${Object.values(n).reduce((a,b)=>a+b,0)} (${Object.entries(n).map(x=>x.join(":")).join(" ")})${no.length?" | chapters without a list: "+no.join(", "):""}`);}
 if(!B.mainBook)console.log(`remedies: ${CL.rems.length} | complete consultations: ${CL.clients.length}${CL.rems.length&&CL.loose.length?" | remedy boxes outside the set (write the number, {r:name}): "+CL.loose.join(", "):""}`);
 if(rep.tall.length)console.log("TOO TALL",rep.tall);if(rep.wide.length)console.log("WIDE",rep.wide);if(rep.small.length)console.log("SMALL",rep.small);if(errs.length)console.log("TERMS\n"+errs.join("\n"));if(style.length)console.log("STYLE "+style.length+"\n"+style.join("\n"));
 if(miss.length)console.log("CHAPTERS THAT THE QUICK GUIDE LEAVES OUT",miss.join(", "));
 if(unset.length)console.log("THE QUICK GUIDE NEEDS THESE LINES",unset.join(", "));
 if(rep.half.length)console.log("NOT A FULL SENTENCE "+rep.half.length+"\n"+rep.half.slice(0,60).join("\n"));
 if(name!==out)process.exitCode=1;
 else if(!B.mainBook&&!B.practice&&range[0]===0&&range[1]>=99&&Object.keys(rep.at).length)fs.writeFileSync(BD+"/pages.json",JSON.stringify(rep.at)+"\n");   // the quick guide prints these pages
})();
