// Drawings used by both language editions through %data name. w maps an English label to the label of the edition.
const F='font-family="Poppins"';
module.exports=(w=x=>x)=>{
const T=(x,y,t,s=13,o="")=>`<text x="${x}" y="${y}" text-anchor="middle" font-size="${s}" ${F} fill="#2b2340" ${o}>${w(t)}</text>`;
const wrap=(W,H,s)=>[`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="display:block;margin:6px auto">${s}<text font-size="1" fill="none">.</text></svg>`];
const pol=(cx,cy,r,d)=>[cx+r*Math.sin(d*Math.PI/180),cy-r*Math.cos(d*Math.PI/180)];
const wedge=(cx,cy,r0,r1,a,b,f)=>{const p=[pol(cx,cy,r1,a),pol(cx,cy,r1,b),pol(cx,cy,r0,b),pol(cx,cy,r0,a)].map(q=>q.map(n=>n.toFixed(1)).join(" "));return `<path d="M${p[0]}A${r1} ${r1} 0 0 1 ${p[1]}L${p[2]}A${r0} ${r0} 0 0 0 ${p[3]}Z" fill="${f}" stroke="#fff" stroke-width="2"/>`;};
const lines=(x,y,a,s=12)=>a.map((t,i)=>T(x,y+(i-(a.length-1)/2)*(s+4)+s/3,t,s,i?"":'font-weight="600"')).join("");
const box=(x,y,a,b,f)=>`<rect x="${x}" y="${y}" width="${a}" height="${b}" fill="${f}" stroke="#8a6a14" stroke-width="1"/>`;
return {
 compass(){const D=[["North","Mercury"],["North-East","Jupiter","water"],["East","Sun"],["South-East","Venus","fire"],["South","Mars"],["South-West","Rahu","earth"],["West","Saturn"],["North-West","Moon","air"]],C=["#e9f3ea","#e3f0fb","#fdf3d9","#fde4d8","#fbe3e3","#efe6da","#e8e6f3","#eef3f6"];let s="";
  D.forEach((d,i)=>{s+=wedge(230,230,62,222,i*45-22.5,i*45+22.5,C[i]);const [x,y]=pol(230,230,155,i*45);s+=lines(x,y,d,14);});
  return wrap(460,460,s+`<circle cx="230" cy="230" r="60" fill="#fff" stroke="#8a6a14"/>`+lines(230,230,["Centre","open space"],13));},
 zones(){const Z="N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split(" ");let s="";
  Z.forEach((z,i)=>{s+=wedge(230,230,70,222,i*22.5-11.25,i*22.5+11.25,i%2?"#f4f0fa":"#e4dcf2");const [x,y]=pol(230,230,182,i*22.5);s+=T(x,y+5,z,15,'font-weight="600"');const [a,b]=pol(230,230,112,i*22.5);s+=T(a,b+4,String(i*22.5)+"°",11);});
  return wrap(460,460,s+`<circle cx="230" cy="230" r="68" fill="#fff" stroke="#8a6a14"/>`+lines(230,230,["Stand here","with a compass"],12));},
 door(){const c=46,o=40;let s="";const put=(r,k,t,f)=>{s+=box(o+k*c,o+r*c,c,c,f)+T(o+k*c+c/2,o+r*c+c/2+5,t,14,'font-weight="600"');};
  const f=n=>n===4?"#bfe3c4":n===2||n===7?"#fdf0c4":"#f7f4fb";
  for(let i=0;i<8;i++){put(i,8,String(i+1),f(i+1));put(8,8-i,String(i+1),f(i+1));put(8-i,0,String(i+1),f(i+1));put(0,i,String(i+1),f(i+1));}
  s+=box(o+c,o+c,7*c,7*c,"#fff")+lines(o+4.5*c,o+4.5*c,["The house","32 parts around it"],15);
  s+=T(o+4.5*c,26,"North",16,'font-weight="600"')+T(o+4.5*c,o+9*c+26,"South",16,'font-weight="600"')+`<g transform="translate(${o+9*c+24} ${o+4.5*c}) rotate(90)">${T(0,0,"East",16,'font-weight="600"')}</g><g transform="translate(20 ${o+4.5*c}) rotate(-90)">${T(0,0,"West",16,'font-weight="600"')}</g>`;
  return wrap(o*2+9*c,o*2+9*c,s);},
 plan(){const c=150,o=30,G=[["Goods that move","guest room"],["Money, store","bath"],["Prayer","water store"],["Dining, study","store"],["Open centre"],["Bath","living room"],["Main bedroom","heavy things"],["Bedroom, dining"],["Kitchen","fire"]],D=["North-West","North","North-East","West","","East","South-West","South","South-East"],C=["#eef3f6","#e9f3ea","#e3f0fb","#e8e6f3","#fff","#fdf3d9","#efe6da","#fbe3e3","#fde4d8"];
  let s="";G.forEach((g,i)=>{const x=o+(i%3)*c,y=20+Math.floor(i/3)*110;s+=box(x,y,c,110,C[i])+T(x+c/2,y+24,D[i]||"Centre",13,'font-weight="600"')+g.map((t,k)=>T(x+c/2,y+58+k*20,t,13)).join("");});
  return wrap(510,360,s);},
 lo(){const N=[4,9,2,3,5,7,8,1,6],P=["Rahu","Mars","Moon","Jupiter","Mercury","Ketu","Saturn","Sun","Venus"];let s="";N.forEach((n,i)=>{const x=20+(i%3)*110,y=10+Math.floor(i/3)*80;s+=box(x,y,110,80,i%2?"#f4f0fa":"#fdf6e2")+T(x+55,y+38,String(n),24,'font-weight="700"')+T(x+55,y+62,P[i],13);});return wrap(370,260,s);},
 sbc(){const c=72,n="Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha|Magha P._Phalguni U._Phalguni Hasta Chitra Swati Vishakha|Anuradha Jyeshtha Mula P._Ashadha U._Ashadha Abhijit Shravana|Dhanishta Shatabhisha P._Bhadrapada U._Bhadrapada Revati Ashwini Bharani".split("|").map(x=>x.split(" ")),l="a v k h d|m t p r t|n y bh j kh|g s d ch l".split("|").map(x=>x.split(" ")),z=[["Taurus","Gemini","Cancer"],["Leo","Virgo","Libra"],["Scorpio","Sagittarius","Capricorn"],["Aquarius","Pisces","Aries"]],t=[["Nanda"],["Bhadra"],["Jaya"],["Rikta"]],v=["a aa i ii","u uu ri rii","lri lrii e ai","o au am ah"].map(x=>x.split(" "));let s="";
  const put=(r,k,x,f)=>{s+=box(k*c+4,r*46+24,c,46,f)+T(k*c+4+c/2,r*46+52,x.replace(/_/g," "),x.length>9?10:x.length>6?11.5:13.5);};
  [n,l,z,t].forEach((R,d)=>{const e=8-d,col=["#e4dcf2","#fdf6e2","#e9f3ea","#fde4d8"][d];R[0].forEach((x,i)=>put(d,d+1+i,x,col));R[1].forEach((x,i)=>put(d+1+i,e,x,col));R[2].forEach((x,i)=>put(e,e-1-i,x,col));R[3].forEach((x,i)=>put(e-1-i,d,x,col));[[d,d],[d,e],[e,e],[e,d]].forEach(([r,k],i)=>put(r,k,v[d][i],"#fff"));});
  put(4,4,"Purna","#fde4d8");return wrap(656,464,T(328,16,"East",13,'font-weight="600"')+s+T(328,456,"West",13,'font-weight="600"'));},
 palm(){const M=[[104,152,"Jupiter"],[150,132,"Saturn"],[204,140,"Sun"],[256,164,"Mercury"],[84,212,"Mars"],[92,318,"Venus"],[256,300,"Moon"],[262,226,"Mars"]];
  let s=`<path d="M60 190C40 260 50 370 110 410L230 410C300 380 306 260 292 170L292 90a18 18 0 0 0-36 0L254 130L250 50a19 19 0 0 0-38 0L208 112L196 24a20 20 0 0 0-40 0L160 112L140 52a19 19 0 0 0-38 6L112 140C90 150 66 170 60 190Z" fill="#fbe9dc" stroke="#8a6a14" stroke-width="1.6"/><path d="M60 200C30 210 8 250 -4 282a18 18 0 0 0 30 20C50 280 60 270 66 262" transform="translate(14 0)" fill="#fbe9dc" stroke="#8a6a14" stroke-width="1.6"/>`;
  s+=`<g fill="none" stroke-width="3" stroke-linecap="round"><path d="M90 186C140 200 150 330 124 404" stroke="#2c6e49"/><path d="M90 184C150 200 210 222 262 262" stroke="#22379a"/><path d="M288 200C230 190 160 190 128 160" stroke="#a8322d"/><path d="M182 400C186 320 178 230 160 156" stroke="#8a6a14"/></g>`;
  M.forEach(([x,y,t])=>s+=`<circle cx="${x}" cy="${y-4}" r="21" fill="#fff" opacity=".7"/>`+T(x,y,t,11.5,'font-weight="600"'));
  const L=[["#a8322d","Heart line"],["#22379a","Head line"],["#2c6e49","Life line"],["#8a6a14","Fate line"]];L.forEach(([c,t],i)=>s+=`<rect x="330" y="${150+i*34}" width="26" height="5" fill="${c}"/><text x="366" y="${157+i*34}" font-size="14" ${F} fill="#2b2340">${w(t)}</text>`);
  return wrap(480,430,s);}
};};
