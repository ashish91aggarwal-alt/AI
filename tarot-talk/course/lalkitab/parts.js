// Page parts that only this course needs: the Lal Kitab chart, the strip for a planet in a house, the map of a planet's best and weak houses.
const L=require("./lk"),WORDS=require("./words");
module.exports=(K,M,W)=>{Object.assign(K.charts,require("./consult/facts").charts);W.level="Part";W.after=W.code==="hi"?"Is part ke baad aap yeh kar payenge":"After this part you will be able to";
 const X=WORDS.words[W.code],N=W.planets,PUR="#eadcf1",BRN="#efe9dc",GRP=n=>({g:"#d8ebdd",b:"#dde3f7",r:"#f8d5c6",y:"#f8e8c2"})[M.COL(n)];
 const args=a=>{const [k,...r]=a.split("||"),o={};k.trim().split(/\s+/).forEach(t=>{const m=t.match(/^(\w+)=(.*)$/);if(m)o[m[1]]=m[2];});return [o,r.join("||").trim()];};
 const num=Object.fromEntries([...Array(12)].map((_,i)=>[i+1,i+1]));
 const MID=require("../kit/draw").MID;let uid=0;
 const arrow=(size,from,to)=>{const id="t"+(++uid),c="#7A1F2B",[x0,y0]=MID[from].map(v=>v*size);return `<defs><marker id="${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="${c}"/></marker></defs>`+to.map(h=>{const [x,y]=MID[h].map(v=>v*size),dx=x-x0,dy=y-y0,q=Math.hypot(dx,dy);return `<line x1="${x0+dx/q*24}" y1="${y0+dy/q*24}" x2="${x-dx/q*22}" y2="${y-dy/q*22}" stroke="${c}" stroke-width="2.6" marker-end="url(#${id})"/>`;}).join("");};
 const planetsOf=o=>{if(o.who){let T=L.teva(K.charts[o.who]);if(o.year)T=L.yearly(T,+o.year);if(o.month)T=L.monthly(T,+o.month);return T;}
  const T={};(o.t||"").split(";").filter(Boolean).forEach(x=>{const [h,v]=x.split(":");v.split(",").forEach(p=>{if(!N[p])throw Error("planet "+p);T[p]=+h;});});return T;};
 const fill=o=>Object.fromEntries((o.hl||"").split(",").filter(Boolean).map(x=>{const n=parseInt(x),c=x.replace(/\d+/,"");return [n,c==="p"?PUR:c==="n"?BRN:GRP(n)];}));
 const side=(svg,cap,txt,f)=>{const s=svg+(cap?`<div class="kcap">${cap}</div>`:"");return txt?`<div class="ks"><div>${s}</div><div>${txt.split("//").map(x=>`<p>${f(x.trim())}</p>`).join("")}</div></div>`:`<div class="kc"><div>${s}</div></div>`;};
 const CAP=`${W.num} <b>${W.capHouse}</b>`;
 const draw=(o,size)=>{const T=planetsOf(o),tx={};L.P9.forEach(p=>{if(T[p])(tx[T[p]]=tx[T[p]]||[]).push(N[p]);});const many=Math.max(0,...Object.values(tx).map(v=>v.length));
  let extra="";if(o.arrows)extra=o.arrows.split(";").map(a=>{const [x,y]=a.split(">");return arrow(size,+x,y.split(",").map(Number));}).join("");
  return K.kundli(size,{fill:fill(o),nums:num,numFont:14,text:tx,font:many>3?12.2:size>=250?14:12.6,extra});};
 return {
  teva(a,f){const [o,t]=args(a);return side(draw(o,+o.s||280),o.cap?o.cap.replace(/_/g," "):CAP,t,f);},
  // two charts next to each other: %pair who=rohan a=birth b=31
  pair(a,f){const [o]=args(a);const one=(y,m,c)=>`<div>${draw({who:o.who,year:y,month:m},292)}<div class="kcap"><b>${c.replace(/_/g," ")}</b></div></div>`;return `<div class="kc" style="gap:34px">${one(o.y1,o.m1,o.c1)}${one(o.y2,o.m2,o.c2)}</div>`;},
  // charts side by side for the practice book: %tevas 2 s=292 :: who=NAME year=31 | caption || | caption of an empty chart. blank=1 leaves out the house numbers
  tevas(a,f){const [h,b=""]=a.split("::"),[o]=args(h),n=parseInt(h),it=b.trim()?b.trim().split("||").map(x=>x.trim()):[""];return `<div class="kc" style="gap:34px">${it.map(x=>{const [k,c=""]=x.split("|").map(y=>y.trim()),q=k?args(k)[0]:{};return `<div>${o.blank?K.kundli(+o.s||292,{}):draw(q,+o.s||292)}${c?`<div class="kcap"><b>${c}</b></div>`:""}</div>`;}).join("")}</div>`;},
  // where a planet is best, fixed and weak
  homes(a,f){const [p]=a.trim().split(/\s+/),t=a.includes("||")?a.slice(a.indexOf("||")+2).trim():"";const tx={},fl={};
   for(let h=1;h<=12;h++){const m=L.marks(p,h),w=m.map(k=>X.mark[k]);tx[h]=[{t:String(h),f:15,c:"#8a6a14",w:700},...(m.length?[{t:w.slice(-1)[0],f:m.includes("low")?10:12.5,w:700,c:m.includes("low")?"#a5331b":m.includes("best")?"#2f6b4f":"#22379a"}]:[])];if(m.length)fl[h]=m.includes("low")?BRN:PUR;}
   return side(K.kundli(280,{fill:fl,text:tx,font:15}),X.homesCap,t,f);},
  // one planet in one house: %in Sun 1 || good || care || do
  in(a,f){const [k,g,c,d]=a.split("||").map(x=>x.trim()),[p,hh]=k.split(/\s+/),h=+hh,m=L.marks(p,h);if(!g||!c)throw Error("in "+k);
   const chips=m.map(x=>`<i class="${x}">${X.mark[x]}</i>`).join(""),o=L.OWNER[h],r=L.rel(p,o);
   return `<div class="in8"><div class="top"><b>${X.inHouse(N[p],h)}</b><span>${X.houseOf(N[o],r)}${chips}</span></div><p><b class="gg">${X.good}</b> ${f(g)}</p><p><b class="rr">${X.care}</b> ${f(c)}</p>${d?`<p><b class="dd">${X.doit}</b> ${f(d)}</p>`:""}</div>`;},
   // chapters and pages of the full book, for the quick notes and the practice book: %full 8, 11
  full(a){const P=JSON.parse(require("fs").readFileSync(__dirname+"/"+W.code+"/pages.json"));return `<p class="full">${W.code==="hi"?"Full book mein":"In the full book"}: ${a.split(",").map(x=>{const n=+x;if(!P[n])throw Error("chapter "+x);return `Chapter ${n}, page ${P[n]}`;}).join("; ")}.</p>`;},
  // the seven or eight looks of Lal Kitab drawn on one chart
  looks(a,f){const S=300;return side(K.kundli(S,{fill:{},nums:num,numFont:14,extra:Object.entries(L.LOOK).map(([h,t])=>arrow(S,+h,t)).join("")}),CAP,a.replace(/^\s*\|\|/,"").trim(),f);},
 };};
