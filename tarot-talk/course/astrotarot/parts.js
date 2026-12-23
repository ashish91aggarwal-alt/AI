// Page parts of the Astro-Tarot books: cards, spreads and the wheel of 36 parts.
const mod=(n,m)=>((n%m)+m)%m;
module.exports=lang=>(K,M,W)=>{const L=require("./lib")(lang),{N,A,T,X,P,R}=L;
 const one=(c,w,cap)=>{const rev=c.endsWith("r"),k=rev?c.slice(0,-1):c;return `<div class="tone">${A.tarot(k,w,N(k),{rev})}${cap?`<span>${cap}</span>`:""}</div>`;};
 const C={
 // %tcard W2 || text // text : one card with its facts and the first paragraphs
 tcard(a,f){const [c,...r]=a.split("||").map(x=>x.trim()),fx=L.facts(c),t=r.join("||").split("//").filter(x=>x.trim());return `<div class="tcard"><div>${A.tarot(c,c[0]==="M"?138:122,N(c))}</div><div><div class="kick2">${L.TX[c].kw}</div><div class="tf">${fx.map(([a,b])=>`<span><small>${a}</small> <b>${b}</b></span>`).join("")}</div>${t.map(x=>`<p>${f(x.trim())}</p>`).join("")}</div></div>`;},
 // %adv advice || line for the client
 adv(a,f){const [x,y]=a.split(" || ");return `<div class="adv"><div><b>${X.adv}</b> ${f(x)}</div><div><b>${X.say}</b> "${f(y)}"</div></div>`;},
 // %qcard W2 110 : one card of the quick notes, every condition with its points, and the page in the course
 qcard(a,f){const [c,pg]=a.split(" "),t=L.TX[c],o=L.TONE[c],q=X.g,ch=L.chartRows(c,t),i=L.info(c),b=(s,n)=>`<b class="pt ${s==="+"?"up":s==="-"?"dn":"mx"}">${s==="+"?"+":s==="-"?"−":"±"}${n}</b>`,cell=(h,x,s,n)=>`<div><p><b>${h}</b> ${f(x)}</p>${b(s,n)}</div>`,
   say=s=>f(s.startsWith("{")?s.replace(/^\{([^}]+)\}\s*(.*)$/,(_,k,w)=>w||L.say(k)):s).replace(/\.$/,"")+":",cap=s=>s[0].toUpperCase()+s.slice(1);
  const fx=L.facts(c).slice(1).map(x=>x.join(": ")).slice(0,i.k==="s"?3:9).join(" · ");
  return `<div class="aq" id="q${c}"><h3>${N(c)}<small>${q.pg} ${pg}</small></h3><p class="src qf"><b>${q.kw}: ${t.kw}</b> · ${fx}</p><div class="qg">${[cell(q.love+":",t.love,o.t[0],3),cell(q.work+":",t.work,o.t[1],3),cell(q.money+":",t.money,o.t[2],3),cell(q.home+":",t.home,o.t[3],3),cell(q.well+":",t.well,"+",1),cell(q.ill+":",t.ill,"-",1),cell(q.rev+":",t.rev,o.r,3),cell(cap(say(ch[0][0])),ch[0][1],"+",1),cell(cap(say(ch[1][0])),ch[1][1],i.k==="c"&&i.s!==undefined?"~":"-",1),cell(cap(say(ch[2][0])),ch[2][1],"~",1),...(t.who?[cell(cap(X.who)+":",t.who,"~",2)]:[]),...t.x.map(([a,m],k)=>`<div class="sp"><p><b>${X.nx(N(a))}:</b> ${f(m)}</p>${b(o.x[k],4)}</div>`)].join("")}${i.k==="s"?`<div class="all"><p>${f(q.parts(R[i.s],...[0,1,2].map(k=>N(T.DEC[i.s*3+k].code))))}</p>${b("+",1)}</div>`:""}</div><div class="qe"><p><b>${q.up}:</b> ${f(t.good)}</p><p><b>${q.dn}:</b> ${f(t.care)}</p><p><b>${X.adv}:</b> ${f(t.adv)}</p></div></div>`;},
 legend(){return `<p class="src legend">${X.legend}</p>`;},
 // %row 90 M1:caption, M2:caption
 row(a,f){const m=a.match(/^(\d+) (.*)$/),x=m[2].split(";").map(s=>s.trim());return `<div class="trow">${x.map(s=>{const i=s.indexOf(":");return one(i<0?s:s.slice(0,i),+m[1],i<0?"":f(s.slice(i+1).trim()));}).join("")}</div>`;},
 // %spread cross W2,M4r,...   layouts: line, cross, houses
 spread(a,f){const [k,cs]=a.split(/\s+/),c=cs.split(","),w=k==="cross"?80:k==="houses"?78:Math.min(100,Math.floor(620/c.length)-14);const put=(i,x,y,o="")=>`<div style="left:${x}px;top:${y}px;${o}">${one(c[i],w)}<em>${i+1}</em></div>`;
  if(k==="cross"){const H=w*1.72+10,g=[[190,H+22],[190,H+22,"transform:rotate(90deg);z-index:2"],[190,0],[190,2*H+44],[70,H+22],[310,H+22],[500,3*H],[500,2*H],[500,H],[500,0]];return `<div class="spr" style="height:${(H*4).toFixed(0)}px">${g.map((q,i)=>c[i]?put(i,q[0],Math.round(q[1]),q[2]):"").join("")}</div>`;}
  if(k==="houses"){const S=640,g={1:[2.05,.98],2:[1,0],3:[0,.62],4:[1,1.42],5:[0,2.24],6:[1,2.86],7:[2.05,2.02],8:[3.1,2.86],9:[4.1,2.24],10:[3.1,1.42],11:[4.1,.62],12:[3.1,0]};return `<div class="spr" style="height:566px">${c.map((_,i)=>put(i,g[i+1][0]*133,g[i+1][1]*146)).join("")}</div>`;}
  return `<div class="spr line">${c.map((x,i)=>`<div>${one(x,w)}<em>${i+1}</em></div>`).join("")}</div>`;},
 // the wheel of 36 parts
 wheel36(a){const S=+a||610,Q=(r,d)=>{const t=(-90-d)*Math.PI/180;return [(r*Math.cos(t)).toFixed(1),(r*Math.sin(t)).toFixed(1)];},seg=(r1,r2,a0,a1,fill)=>`<path d="M${Q(r1,a0)}L${Q(r2,a0)}A${r2} ${r2} 0 0 0 ${Q(r2,a1)}L${Q(r1,a1)}A${r1} ${r1} 0 0 1 ${Q(r1,a0)}Z" fill="${fill}" stroke="#A8801A" stroke-width="1"/>`;
  const EC=["#f8d5c6","#dfe8c4","#dde3f7","#cfe6ee"],SN=W.planets,short={W:X.sw||"Wands",C:X.sc||"Cups",S:X.ss||"Swords",P:X.sp||"Pent."};let s=`<svg viewBox="-300 -300 600 600" width="${S}" height="${S}">`;
  for(let i=0;i<12;i++){s+=seg(78,150,i*30,i*30+30,EC[i%4]);const [x,y]=Q(122,i*30+15),[u,v]=Q(98,i*30+15);s+=`<text x="${x}" y="${+y+9}" text-anchor="middle" font-size="25" font-family="Noto Sans Symbols" fill="#3a2436">${A.GS[i]}</text><text x="${u}" y="${+v+4}" text-anchor="middle" font-size="13" font-weight="700" fill="#3a2436">${i+1}</text>`;}
  for(const d of T.DEC){const m=d.i*10+5,t=mod(-90-m,360),flip=t>90&&t<270;s+=seg(150,296,d.i*10,d.i*10+10,EC[d.sign%4]);const [x,y]=Q(157,m);s+=`<text transform="translate(${x} ${y}) rotate(${flip?t+180:t})" text-anchor="${flip?"end":"start"}" dy="4.5" font-size="12.6" fill="#2B2118"><tspan font-weight="700">${d.code.slice(1)} ${short[d.code[0]]}</tspan> ${SN[d.planet]}</text>`;}
  return `<div class="kc">${s}<circle r="78" fill="#fffdf7" stroke="#A8801A"/>${(X.hub||["36 parts","of 10 degrees"]).map((t,i)=>`<text text-anchor="middle" y="${i*20-4}" font-size="15" font-weight="700" fill="#5a2a5e">${t}</text>`).join("")}</svg></div>`;},
 // four elements: who helps whom
 elements(){const E=X.El,p=[[110,60,0],[430,60,2],[430,230,3],[110,230,1]],c={0:"#f8d5c6",1:"#dfe8c4",2:"#dde3f7",3:"#cfe6ee"},S=X.suit||{W:"Wands",C:"Cups",S:"Swords",P:"Pentacles"},su={0:"W",1:"P",2:"S",3:"C"},g="#2f6b4f",r="#b3261e",ln=(a,b,col,d="")=>`<line x1="${p[a][0]}" y1="${p[a][1]}" x2="${p[b][0]}" y2="${p[b][1]}" stroke="${col}" stroke-width="6" stroke-dasharray="${d}"/>`;
  return `<div class="kc"><svg viewBox="0 0 540 290" width="540" height="290">${ln(0,1,g)+ln(1,2,g)+ln(2,3,g)+ln(3,0,g)+ln(0,2,r,"10 8")+ln(1,3,r,"10 8")}${p.map(([x,y,e])=>`<circle cx="${x}" cy="${y}" r="52" fill="${c[e]}" stroke="#3a2436" stroke-width="2"/><text x="${x}" y="${y-3}" text-anchor="middle" font-size="18" font-weight="700" fill="#3a2436">${E[e]}</text><text x="${x}" y="${y+18}" text-anchor="middle" font-size="14" fill="#3a2436">${S[su[e]]}</text>`).join("")}</svg></div>`;}
 };return C;};
