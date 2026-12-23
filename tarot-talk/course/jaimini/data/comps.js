// Page parts that only the Jaimini course needs. en/comps.js, hi/comps.js and the two small books load this file.
//   %two chart=a :: text | chart=b :: text      two charts side by side
//   %signring 1 || text // text                 the twelve signs, with arrows from one sign to the three signs it looks at
//   %rank Moon:28.7:Atmakaraka;...              planets as bars by degrees gone
// A chart NAME_s10 is the birth chart of NAME counted from sign 10. The first line in house 1 names the starting point of the chart.
const {SIGNS}=require("../../kit/draw");
const START={en:{kl:"Karakamsha",al:"Arudha Lagna",ul:"Upapada",ps:"Period sign"},hi:{kl:"Karakamsha",al:"Arudha Lagna",ul:"Upapada",ps:"Period ka sign"}};
const TINT={r:"#f8d5c6",b:"#dde3f7",g:"#d8ebdd"},INK={r:"#a5331b",b:"#22379a",g:"#2f6b4f"};
module.exports=(K,M,W)=>{const lang=M.P.Sun==="Sun"?"en":"hi",rising=W.rising,base={kundli:K.C.kundli,grid:K.C.grid},sp=(s,d)=>s.split(d).map(x=>x.trim()).filter(Boolean);let uid=0;
 const chart=k=>{const m=/^(\w+)_s(\d+)$/.exec(k);if(m&&!K.charts[k]){const b=K.charts[m[1]],L=SIGNS.indexOf(b.lagna.sign),n=+m[2]-1;K.charts[k]={lagna:{sign:SIGNS[n]},label:"ps",planets:b.planets.map(q=>({...q,house:(L+q.house-1-n+12)%12+1}))};}return K.charts[k];};
 const named=(a,draw)=>{const m=a.match(/chart=(\w+)/),c=m&&chart(m[1]);W.rising=c&&START[lang][c.label]||rising;try{return draw();}finally{W.rising=rising;}};
 return {
  kundli:(a,f)=>named(a,()=>base.kundli(a,f)),
  grid(a,f){const p=a.split("||").map(x=>x.trim()),m=p[0].match(/^(\d) (.*)$/),n=+m[1];p[0]=m[2];const one=p.map(x=>named(x,()=>base.grid("1 "+x,f)[0].replace(/^<div class="grid"[^>]*>|<\/div>$/g,"")));const rows=[];for(let i=0;i<one.length;i+=n)rows.push(`<div class="grid" style="grid-template-columns:repeat(${n},1fr)">${one.slice(i,i+n).join("")}</div>`);return rows;},
  two(a,f){return `<div class="two">${a.split(" | ").map(x=>{const [k,t=""]=x.split("::");return `<div>${named(k,()=>base.grid(`1 ${k.trim()} s=255 ::`,f)[0].replace(/^<div class="grid"[^>]*><div>|<\/div><\/div>$/g,""))}<p>${f(t.trim())}</p></div>`;}).join("")}</div>`;},
  signring(a,f){
   const [k,...rest]=a.split("||"),n=+k.trim()-1,side=rest.join("||").trim(),to=n%3===0?[1,4,7,10].filter(x=>x!==(n+1)%12):n%3===1?[0,3,6,9].filter(x=>x!==(n+11)%12):[2,5,8,11].filter(x=>x!==n);
   const P=(i,r)=>{const t=(-90-i*30)*Math.PI/180;return [170+r*Math.cos(t),170+r*Math.sin(t)];},id="sr"+(++uid),KC=["r","b","g"];
   const s=K.SH.map((x,i)=>{const [cx,cy]=P(i,138);return `<circle cx="${cx}" cy="${cy}" r="29" fill="${i===n?INK[KC[i%3]]:TINT[KC[i%3]]}" stroke="${INK[KC[i%3]]}" stroke-width="${to.includes(i)?3:1}"/><text x="${cx}" y="${cy-3}" text-anchor="middle" font-size="13" font-weight="700" fill="${i===n?"#fff":"#3b2a1e"}">${i+1}</text><text x="${cx}" y="${cy+11}" text-anchor="middle" font-size="${x.length>9?8.4:x.length>7?9.4:10.5}" fill="${i===n?"#fff":"#3b2a1e"}">${x}</text>`;}).join("");
   const ar=to.map(i=>{const [x0,y0]=P(n,106),[x,y]=P(i,106),d=Math.hypot(x-x0,y-y0),u=[(x-x0)/d,(y-y0)/d];return `<line x1="${x0+u[0]*2}" y1="${y0+u[1]*2}" x2="${x-u[0]*6}" y2="${y-u[1]*6}" stroke="${INK[KC[n%3]]}" stroke-width="2.6" marker-end="url(#${id})"/>`;}).join("");
   const svg=`<svg viewBox="0 0 340 340" width="330" height="330"><defs><marker id="${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="${INK[KC[n%3]]}"/></marker></defs>${s}${ar}</svg>`;
   return side?`<div class="ks wide"><div>${svg}</div><div>${side.split("//").map(x=>`<p>${f(x.trim())}</p>`).join("")}</div></div>`:`<div class="kc">${svg}</div>`;},
  rank(a){return `<div class="rank">${sp(a,";").map(x=>{const [p,d,k]=x.split(":");return `<div><b>${W.planets[p]||p}</b><span><i style="width:${(+d/30*100).toFixed(1)}%"></i></span><em>${k}</em></div>`;}).join("")}</div>`;}};};
