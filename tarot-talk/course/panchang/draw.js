// Drawings used only by the Panchang and Muhurta course. Day data comes from data/calc.json (or data/practice.json) through facts.js.
const mk=require("./facts");
module.exports=(TH,W,K)=>{
const hi=W.code==="hi",t=(e,h)=>hi?h:e;
const C={r:["#f8d5c6","#a5331b"],b:["#dde3f7","#22379a"],g:["#d8ebdd","#2f6b4f"],y:["#f8e8c2","#7d5f10"],p:["#eadcf1","#6b3f86"],n:["#efe9dc","#5b4a3a"],w:["#fffdf7","#2B2118"]};
const S={};const src=f=>S[f]=S[f]||(()=>{const o=mk(hi?"hi":"en",f);return {D:o.D,N:o.N};})();
const opts=s=>{const o={};s.trim().split(/\s+/).forEach(x=>{const i=x.indexOf("=");if(i>0)o[x.slice(0,i)]=x.slice(i+1);});return o;};
const split=a=>{const i=a.indexOf("||");return i<0?[a,""]:[a.slice(0,i),a.slice(i+2).trim()];};
const wrap=(svg,side,f)=>side?`<div class="ks"><div>${svg}</div><div>${side.split("//").map(x=>`<p>${f(x.trim())}</p>`).join("")}</div></div>`:`<div class="kc">${svg}</div>`;
const wide=(svg,side,f)=>`<div class="kc">${svg}</div>`+(side?side.split("//").map(x=>`<p>${f(x.trim())}</p>`).join(""):"");
const tx=(x,y,s,f,c,o="")=>`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" text-anchor="middle" font-size="${f}" font-weight="600" fill="${c}" ${o}>${s}</text>`;
const svg=(w,h,b,dw)=>`<svg viewBox="0 0 ${w} ${h}" width="${dw||w}" style="max-width:100%" font-family="inherit">${b}</svg>`;
const min=s=>{const p=s.replace("+","").split(":");return +p[0]*60+ +p[1]+(s.endsWith("+")?1440:0);};
const data=o=>src(o.from||"calc");
// one day from sunrise to sunset: eight parts, the bad periods and Abhijit
const daybar=(a,f)=>{const [h,side]=split(a),o=opts(h),{D,N}=data(o),d=D.days[o.day],A=min(d.sunrise),B=min(d.sunset),X=v=>30+(v-A)/(B-A)*640;let b="";
 for(let i=0;i<8;i++){const x=30+i*80;b+=`<rect x="${x}" y="34" width="80" height="44" fill="${i%2?C.w[0]:C.n[0]}" stroke="${C.n[1]}" stroke-width="1"/>`+tx(x+40,61,i+1,17,C.n[1]);}
 const rows=[["Rahu Kaal",d.rahu,"r"],["Yamaganda",d.yama,"y"],["Gulika",d.gulika,"p"],["Abhijit",d.muh[7],"g"]];
 rows.forEach(([n,[p,q],c],i)=>{const y=90+i*30,x1=X(min(p)),x2=X(min(q)),lab=`${n} ${p} ${t("to","se")} ${q}`,right=x2<430;b+=`<rect x="${x1.toFixed(1)}" y="${y}" width="${Math.max(6,x2-x1).toFixed(1)}" height="22" rx="4" fill="${C[c][0]}" stroke="${C[c][1]}" stroke-width="1.6"/><text x="${(right?x2+8:x1-8).toFixed(1)}" y="${y+17}" text-anchor="${right?"start":"end"}" font-size="16" font-weight="600" fill="${C[c][1]}">${lab}</text>`;});
 b+=tx(62,22,d.sunrise,16,C.w[1])+tx(638,22,d.sunset,16,C.w[1])+tx(350,22,t("sunrise to sunset in 8 equal parts","sunrise se sunset tak 8 barabar parts"),16,C.n[1]);
 return wide(svg(700,216,b),side,f);};
// thirty tithis: number, group colour, places of Vishti
const GC=["g","b","y","r","p"],GN=["Nanda","Bhadra","Jaya","Rikta","Purna"];
const month=(a,f)=>{const [h,side]=split(a),o=opts(h);let b="";
 [0,1].forEach(r=>{b+=`<text x="8" y="${24+r*104}" font-size="17" font-weight="700" fill="${C.w[1]}">${r?t("Dark half, the Moon becomes smaller","Dark half, Moon chhota hota hai"):t("Bright half, the Moon grows","Bright half, Moon bada hota hai")}</text>`;
  for(let i=0;i<15;i++){const n=r*15+i+1,c=C[GC[i%5]],x=8+i*45.6,y=34+r*104;b+=`<rect x="${x}" y="${y}" width="42" height="46" rx="6" fill="${c[0]}" stroke="${c[1]}" stroke-width="1.5"/>`+tx(x+21,y+30,i+1,18,c[1]);
   [2*n-1,2*n].forEach((k,j)=>{if(k>1&&k<=57&&(k-2)%7===6)b+=`<rect x="${x+j*21}" y="${y+49}" width="21" height="9" fill="${C.r[1]}"/>`;});}});
 GN.forEach((g,i)=>{const x=10+i*112;b+=`<rect x="${x}" y="218" width="18" height="18" rx="4" fill="${C[GC[i]][0]}" stroke="${C[GC[i]][1]}"/><text x="${x+24}" y="233" font-size="16" fill="${C.w[1]}">${g}</text>`;});
 b+=`<rect x="570" y="222" width="21" height="9" fill="${C.r[1]}"/><text x="597" y="233" font-size="16" fill="${C.w[1]}">Vishti</text>`;
 return wide(svg(700,244,b),side,f);};
// Sun and Moon on the circle of the sky, with the distance between them
const angle=(a,f)=>{const [h,side]=split(a),o=opts(h);let s=+o.sun,m=+o.moon;if(o.day){const d=data(o).D.days[o.day];s=d.sun;m=d.moon;}
 const R=120,cx=150,cy=150,P=(d,r)=>{const q=(180-d)*Math.PI/180;return [cx+r*Math.cos(q),cy+r*Math.sin(q)];},e=(m-s+360)%360;
 let b=`<circle cx="${cx}" cy="${cy}" r="${R}" fill="${C.w[0]}" stroke="${C.n[1]}" stroke-width="1.6"/>`;
 for(let i=0;i<12;i++){const [x,y]=P(i*30,R),[u,v]=P(i*30,R-10),[p,q]=P(i*30+15,R+14);b+=`<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${u.toFixed(1)}" y2="${v.toFixed(1)}" stroke="${C.n[1]}"/>`+tx(p,q+5,i+1,14,C.n[1]);}
 let pts=[];for(let k=0;k<=60;k++){const [x,y]=P(s+e*k/60,62);pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);}
 b+=`<polygon points="${cx},${cy} ${pts.join(" ")}" fill="${C.b[0]}" opacity=".85"/><polyline points="${pts.join(" ")}" fill="none" stroke="${C.b[1]}" stroke-width="2.4"/>`;
 [[s,"y",t("Sun","Surya")],[m,"b",t("Moon","Chandra")]].forEach(([d,c,n])=>{const [x,y]=P(d,R-24);b+=`<line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="${C[c][1]}" stroke-width="2"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="19" fill="${C[c][0]}" stroke="${C[c][1]}" stroke-width="2"/>`+tx(x,y+5,n,hi?10:13,C[c][1]);});
 return wrap(svg(300,310,b+tx(cx,306,`${e.toFixed(2)}°`,17,C.b[1]),+o.s||300),side,f);};
// nine taras counted from the birth star
const tara=(a,f)=>{const [h,side]=split(a),o=opts(h),{N}=data(o),bs=+o.star,ev=+o.event||0;let b="";
 const bad=[0,2,4,6];
 for(let i=0;i<9;i++){const c=C[bad.includes(i)?"r":"g"],x=8,y=8+i*36;b+=`<rect x="${x}" y="${y}" width="684" height="32" rx="6" fill="${c[0]}" stroke="${c[1]}" stroke-width="1"/><text x="${x+10}" y="${y+22}" font-size="16" font-weight="700" fill="${c[1]}">${i+1} ${N.TARA[i]}</text>`;
  [0,1,2].forEach(k=>{const n=(bs-1+i+9*k)%27+1,on=n===ev,xx=164+k*178;if(on)b+=`<rect x="${xx-6}" y="${y+3}" width="172" height="26" rx="5" fill="${c[1]}"/>`;b+=`<text x="${xx}" y="${y+22}" font-size="14.6" font-weight="${on?700:500}" fill="${on?"#fff":C.w[1]}">${i+9*k+1} ${N.NK[n-1]}</text>`;});}
 return wide(svg(700,336,b),side,f);};
// a time line of one limb between two sunrises
const line=(a,f)=>{const [h,side]=split(a),o=opts(h),{D,N}=data(o),d=D.days[o.day],keys=(o.show||"tithi,nakshatra,yoga,karana").split(",");
 const A=min(d.sunrise),B=min(d.next.endsWith("+")?d.next:d.next+"+"),X=v=>120+(v-A)/(B-A)*570;let b=tx(140,16,d.sunrise,15,C.n[1])+tx(668,16,d.next.replace("+",""),15,C.n[1]);
 const nm={tithi:n=>N.T(n),nakshatra:n=>N.NK[n-1],yoga:n=>N.YG[n-1],karana:n=>N.kar(n)};
 keys.forEach((k,r)=>{const y=26+r*48;b+=`<text x="4" y="${y+26}" font-size="16" font-weight="700" fill="${C.w[1]}">${k[0].toUpperCase()+k.slice(1)}</text>`;d.seg[k].forEach((s,i)=>{let p=Math.max(A,min(s[1])),q=min(s[2]);if(i&&p<A)p+=1440;if(q<=p||i===d.seg[k].length-1)q=B;const bad=(k==="yoga"&&N.BADY.includes(s[0]))||(k==="karana"&&N.kar(s[0])==="Vishti"),c=C[bad?"r":["g","b","y"][i%3]],x1=X(p),x2=X(q);b+=`<rect x="${x1.toFixed(1)}" y="${y}" width="${(x2-x1).toFixed(1)}" height="38" rx="5" fill="${c[0]}" stroke="${c[1]}" stroke-width="1.4"/>`;const L=nm[k](s[0]),w=x2-x1;if(w>34)b+=tx((x1+x2)/2,y+17,L,Math.min(15,w/L.length*1.6),c[1]);if(i<d.seg[k].length-1&&w>34)b+=`<text x="${(x2-4).toFixed(1)}" y="${y+33}" text-anchor="end" font-size="13" fill="${c[1]}">${s[2].replace("+","")}</text>`;});});
 return wide(svg(700,30+keys.length*48,b),side,f);};
return {daybar,month,angle,tara,line};
};
