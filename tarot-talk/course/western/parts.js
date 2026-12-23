// Drawings of the Western astrology course: the round chart, two charts in one wheel, the aspect grid and the signs of the planets and aspects.
// en/comps.js, hi/comps.js and the practice books load this file. The data comes from west.json, which west.py writes.
const fs=require("fs"),path=require("path");
const GL={Sun:"sun",Moon:"☽",Mercury:"☿",Venus:"♀",Mars:"♂",Jupiter:"♃",Saturn:"♄",Uranus:"♅",Neptune:"♆",Pluto:"♇",Chiron:"⚷",Lilith:"⚸",Node:"☊",Fortune:"lot"};
const ZG=["♈","♉","♊","♋","♌","♍","♎","♏","♐","♑","♒","♓"].map(g=>g+"\uFE0E");
const EL=["#b3341c","#2f6b4f","#8a6a14","#22379a"],ELB=["#f8d5c6","#d8ebdd","#f8e8c2","#dde3f7"];
const TEN="Sun Moon Mercury Venus Mars Jupiter Saturn Uranus Neptune Pluto".split(" ");
const AC={conjunction:"#8a6a14",sextile:"#2f6b4f",trine:"#2f6b4f",square:"#b3261e",opposition:"#b3261e"};
module.exports=(folders,lang)=>(K,M,W)=>{
 const D={};for(const f of [].concat(folders)){const p=path.resolve(__dirname,f,"west.json");if(fs.existsSync(p))Object.assign(D,JSON.parse(fs.readFileSync(p)));}
 const hi=lang==="hi",T=(e,h)=>hi?h:e;
 const PN={...W.planets,Uranus:"Uranus",Neptune:"Neptune",Pluto:"Pluto",Chiron:"Chiron",Lilith:"Lilith",Node:"North Node",Fortune:"Fortune",Asc:"Ascendant",MC:"Midheaven",Dsc:"Descendant",IC:"IC"};
 const rad=d=>d*Math.PI/180,sym=(g,x,y,s,c)=>g==="sun"?`<circle cx="${x}" cy="${y}" r="${s*.36}" fill="none" stroke="${c}" stroke-width="${s*.085}"/><circle cx="${x}" cy="${y}" r="${s*.09}" fill="${c}"/>`
  :g==="lot"?`<circle cx="${x}" cy="${y}" r="${s*.36}" fill="none" stroke="${c}" stroke-width="${s*.07}"/><path d="M${x-s*.25} ${y-s*.25}L${x+s*.25} ${y+s*.25}M${x+s*.25} ${y-s*.25}L${x-s*.25} ${y+s*.25}" stroke="${c}" stroke-width="${s*.07}"/>`
  :`<text x="${x}" y="${y+s*.36}" text-anchor="middle" font-size="${s}" font-family="Noto Sans Symbols" fill="${c}">${g}\uFE0E</text>`;
 const asp=(t,x,y,s,c=AC[t])=>{const r=s*.36,w=s*.09,p=(d)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round"/>`;
  if(t==="square")return `<rect x="${x-r*.85}" y="${y-r*.85}" width="${r*1.7}" height="${r*1.7}" fill="none" stroke="${c}" stroke-width="${w}"/>`;
  if(t==="trine")return p(`M${x} ${y-r}L${x+r} ${y+r*.75}L${x-r} ${y+r*.75}Z`);
  if(t==="sextile")return p([0,60,120].map(a=>`M${x+r*Math.cos(rad(a+90))} ${y+r*Math.sin(rad(a+90))}L${x-r*Math.cos(rad(a+90))} ${y-r*Math.sin(rad(a+90))}`).join(""));
  if(t==="conjunction")return `<circle cx="${x-r*.25}" cy="${y+r*.3}" r="${r*.55}" fill="none" stroke="${c}" stroke-width="${w}"/><path d="M${x+r*.15} ${y-r*.1}L${x+r} ${y-r}" stroke="${c}" stroke-width="${w}"/>`;
  return `<circle cx="${x-r*.6}" cy="${y+r*.6}" r="${r*.38}" fill="none" stroke="${c}" stroke-width="${w}"/><circle cx="${x+r*.6}" cy="${y-r*.6}" r="${r*.38}" fill="none" stroke="${c}" stroke-width="${w}"/><path d="M${x-r*.33} ${y+r*.33}L${x+r*.33} ${y-r*.33}" stroke="${c}" stroke-width="${w}"/>`;};
 // glyphs that stand too close to each other are moved apart along the circle
 const spread=(L,min)=>{const a=L.map(x=>({...x,at:x.lon})).sort((p,q)=>p.lon-q.lon);for(let k=0;k<240;k++){let moved=false;for(let i=0;i<a.length;i++){const p=a[i],q=a[(i+1)%a.length];if(a.length<2)break;const g=((q.at-p.at)%360+360)%360;if(g<min||g>359.9){const d=(min-(g>359.9?0:g))/2+.02;p.at-=d;q.at+=d;moved=true;}}if(!moved)break;}return a;};
 // o: size, only (list of bodies), lines (aspect lines), out (second set of planets outside), blank (no bodies), mark (houses to colour)
 function wheel(c,o={}){const S=+o.s||430,R=S/2,rot=c.angles.Asc.lon,out=o.out,k=S/430;const ang=l=>180-(((l-rot)%360+360)%360)*1,P=(l,r)=>[+(r*Math.cos(rad(ang(l)))*1).toFixed(1),+(-r*Math.sin(rad(ang(l)))*-1).toFixed(1)];
  // Ascendant on the left, the signs run anticlockwise
  const pt=(l,r)=>{const a=rad(180+(((l-rot)%360+360)%360));return [+(r*Math.cos(a)).toFixed(1),+(-r*Math.sin(a)).toFixed(1)];};
  const r1=out?R-54*k:R-20*k,r2=r1-30*k,r3=r2-58*k,r4=r3-17*k;let s=`<svg viewBox="${-R} ${-R} ${S} ${S}" width="${S}" height="${S}" class="west">`;
  const arc=(l0,l1,a,b,f)=>{const [x0,y0]=pt(l0,a),[x1,y1]=pt(l1,a),[x2,y2]=pt(l1,b),[x3,y3]=pt(l0,b),big=((l1-l0+360)%360)>180?1:0;return `<path d="M${x0} ${y0}A${a} ${a} 0 ${big} 0 ${x1} ${y1}L${x2} ${y2}A${b} ${b} 0 ${big} 1 ${x3} ${y3}Z" fill="${f}" stroke="#8d7a55" stroke-width=".8"/>`;};
  s+=`<circle r="${r1}" fill="#fffdf7"/>`;
  const mark=String(o.mark||"").split(",").filter(Boolean).map(Number);
  for(let i=0;i<12;i++){s+=arc(i*30,i*30+30,r1,r2,ELB[i%4]);const [x,y]=pt(i*30+15,(r1+r2)/2);s+=`<text x="${x}" y="${y+7*k}" text-anchor="middle" font-size="${19*k}" font-family="Noto Sans Symbols" fill="${EL[i%4]}">${ZG[i]}</text>`;}
  for(let d=0;d<360;d+=5){const [x,y]=pt(d,r2),[x1,y1]=pt(d,r2-(d%10?3:5)*k);s+=`<line x1="${x}" y1="${y}" x2="${x1}" y2="${y1}" stroke="#8d7a55" stroke-width=".7"/>`;}
  const cus=c.cusps.map(x=>x.lon);
  cus.forEach((l,i)=>{const n=cus[(i+1)%12];if(mark.includes(i+1))s+=arc(l,n,r2-6*k,r4,"#fbeec4");});
  cus.forEach((l,i)=>{const main=i%3===0,[x,y]=pt(l,r2),[x1,y1]=pt(l,r4),n=cus[(i+1)%12],m=l+(((n-l)%360+360)%360)/2,[hx,hy]=pt(m,(r3+r4)/2);
   s+=`<line x1="${x}" y1="${y}" x2="${x1}" y2="${y1}" stroke="${main?"#2B2118":"#b9a87f"}" stroke-width="${main?2:1}"/><text x="${hx}" y="${hy+4.6*k}" text-anchor="middle" font-size="${13*k}" font-weight="600" fill="#6d5a45">${i+1}</text>`;});
  s+=`<circle r="${r1}" fill="none" stroke="#6d5a45" stroke-width="1.4"/><circle r="${r3}" fill="none" stroke="#b9a87f"/><circle r="${r4}" fill="${"#fff"}" stroke="#b9a87f"/>`;
  if(!out){[["Asc","AC"],["MC","MC"],["Dsc","DC"],["IC","IC"]].forEach(([a,t])=>{const [x,y]=pt(c.angles[a].lon,r1+11*k);s+=`<text x="${x}" y="${y+5*k}" text-anchor="middle" font-size="${13*k}" font-weight="700" fill="#2B2118">${t}</text>`;});}
  const list=o.only?String(o.only).split(","):o.points?[...TEN,"Chiron","Lilith","Node","Fortune"]:TEN;
  if(!o.blank){const L=spread(list.map(n=>({n,...c.planets[n]})),(out?12:11.5));
   L.forEach(p=>{const col=TEN.includes(p.n)?"#22285e":"#7a4a86",[x,y]=pt(p.at,r2-17*k),[dx,dy]=pt(p.at,r2-37*k),[ax,ay]=pt(p.lon,r2),[bx,by]=pt(p.at,r2-7*k);
    s+=`<line x1="${ax}" y1="${ay}" x2="${bx}" y2="${by}" stroke="${col}" stroke-width="1"/>`+sym(GL[p.n],x,y,19*k,col)+(o.nodeg?"":`<text x="${dx}" y="${dy+4*k}" text-anchor="middle" font-size="${11.6*k}" font-weight="500" fill="#2B2118">${p.deg}°${p.retro?"r":""}</text>`);});}
  if(!o.blank&&!o.nolines&&!out)(c.aspects||[]).filter(a=>list.includes(a.a)&&list.includes(a.b)&&(!o.show||String(o.show).split(",").includes(a.a+"-"+a.b))).forEach(a=>{if(a.type==="conjunction")return;const [x,y]=pt(c.planets[a.a].lon,r4),[x1,y1]=pt(c.planets[a.b].lon,r4),h=a.type==="square"||a.type==="opposition";s+=`<line x1="${x}" y1="${y}" x2="${x1}" y2="${y1}" stroke="${AC[a.type]}" stroke-width="${a.orb<=2?1.9:1.1}" ${h?"":'stroke-dasharray="6 3"'}/>`;});
  if(out){spread(list.map(n=>({n,...out.planets[n]})),10).forEach(p=>{const [x,y]=pt(p.at,r1+17*k),[dx,dy]=pt(p.at,r1+37*k),[ax,ay]=pt(p.lon,r1),[bx,by]=pt(p.at,r1+7*k);s+=`<line x1="${ax}" y1="${ay}" x2="${bx}" y2="${by}" stroke="#9c2f5a"/>`+sym(GL[p.n],x,y,19*k,"#9c2f5a")+`<text x="${dx}" y="${dy+4*k}" text-anchor="middle" font-size="${11.6*k}" fill="#9c2f5a" font-weight="500">${p.deg}°</text>`;});}
  return s+"</svg>";}
 const opt=a=>{const o={};a.trim().split(/\s+/).forEach(t=>{const m=t.match(/^(\w+)=(.*)$/);if(m)o[m[1]]=m[2];else if(t)o[t]=true;});return o;};
 const get=n=>{if(!D[n])throw Error("no western chart "+n);return D[n];};
 const side=(svg,r,f)=>r?`<div class="ks"><div>${svg}</div><div>${r.split("//").map(x=>`<p>${f(x.trim())}</p>`).join("")}</div></div>`:`<div class="kc">${svg}</div>`;
 const icon=(g,s=30,c="#22285e")=>`<svg width="${s}" height="${s}" viewBox="0 0 30 30">${GL[g]?sym(GL[g],15,15,26,c):asp(g,15,15,26)}</svg>`;
 return {
  // %west chart=rohan s=430 mark=7 only=Sun,Moon show=Sun-Mars points nolines || text // text
  west(a,f){const [k,...r]=a.split("||"),o=opt(k),c=get(o.chart),t=r.join("||").trim();o.s=o.s||(t?380:460);if(o.with)o.out=o.ring==="return"?get(o.with).return:o.ring==="progressed"?get(o.with).progressed:get(o.with);if(o.ring==="progressed")o.only="Sun,Moon,Mercury,Venus,Mars";return side(wheel(c,o),t,f);},
  // %wgrid 2 chart=rohan s=300 :: words || chart=meera s=300 :: words
  wgrid(a,f){const m=a.match(/^(\d) (.*)$/),p=m[2].split("||");const n=+m[1],R=[];for(let i=0;i<p.length;i+=n)R.push(`<div class="grid" style="grid-template-columns:repeat(${n},1fr)">${p.slice(i,i+n).map(x=>{const [k,c=""]=x.split("::"),o=opt(k);return `<div>${wheel(o.ret?get(o.chart).return:get(o.chart),{s:300,...o})}${c.trim()?`<p>${f(c.trim())}</p>`:""}</div>`;}).join("")}</div>`);return R;},
  // aspect grid of one chart; "blank" leaves the boxes empty
  agrid(a){const o=opt(a),c=o.chart&&!o.blank?get(o.chart):{aspects:[]},s=42;let x=`<svg width="${s*11}" height="${s*10+8}" viewBox="0 0 ${s*11} ${s*10+8}">`;TEN.forEach((n,i)=>{for(let j=0;j<i;j++){x+=`<rect x="${j*s+4}" y="${i*s+2}" width="${s}" height="${s}" fill="#fffdf7" stroke="#b9a87f"/>`;const q=c.aspects.find(z=>z.a===TEN[j]&&z.b===n);if(q)x+=asp(q.type,j*s+4+s/2,i*s+2+s*.36,24)+`<text x="${j*s+4+s/2}" y="${i*s+s*.96}" text-anchor="middle" font-size="11.5">${q.orb.toFixed(1)}</text>`;}x+=`<rect x="${i*s+4}" y="${i*s+2}" width="${s}" height="${s}" fill="#ece8f6" stroke="#b9a87f"/>`+sym(GL[n],i*s+4+s/2,i*s+2+s/2,25,"#22285e");});return `<div class="kc">${x}</svg></div>`;},
  // table of the signs used in the wheel
  glyphs(){const g=[...TEN,"Chiron","Lilith","Node","Fortune"];return `<div class="wgl">${g.map(n=>`<div>${icon(n)}<b>${PN[n]}</b></div>`).join("")}</div>`;},
  aspglyphs(){const N={conjunction:[0,"Conjunction"],sextile:[60,"Sextile"],square:[90,"Square"],trine:[120,"Trine"],opposition:[180,"Opposition"]};return `<div class="wgl five">${Object.entries(N).map(([t,[d,n]])=>`<div>${icon(t)}<b>${n}</b><span>${d}°</span></div>`).join("")}</div>`;},
  signglyphs(){return `<div class="wgl six">${K.SH.map((n,i)=>`<div style="background:${ELB[i%4]}"><span style="font:26px Noto Sans Symbols;color:${EL[i%4]}">${ZG[i]}</span><b>${n}</b></div>`).join("")}</div>`;},
  // the year of the Sun: equinoxes and solstices
  seasons(){const Q=T(["Spring equinox|20 or 21 March|Aries begins","Summer solstice|21 June|Cancer begins","Autumn equinox|22 or 23 September|Libra begins","Winter solstice|21 or 22 December|Capricorn begins"],["Spring equinox|20 ya 21 March|Aries shuru","Summer solstice|21 June|Cancer shuru","Autumn equinox|22 ya 23 September|Libra shuru","Winter solstice|21 ya 22 December|Capricorn shuru"]).map(x=>x.split("|"));
   let s=`<svg width="620" height="350" viewBox="0 0 620 350"><rect width="620" height="350" rx="14" fill="#161c40"/><ellipse cx="310" cy="175" rx="190" ry="105" fill="none" stroke="#e8c97a" stroke-width="2"/><circle cx="310" cy="175" r="30" fill="#ffd36b"/><text x="310" y="180" text-anchor="middle" font-size="14" font-weight="600">${W.planets.Sun}</text>`;
   [[500,175,"start"],[310,70,"middle"],[120,175,"end"],[310,280,"middle"]].forEach(([x,y,an],i)=>{const tx=an==="start"?x+18:an==="end"?x-18:x,ty=i===1?y-50:i===3?y+26:y-14;s+=`<circle cx="${x}" cy="${y}" r="13" fill="#4d8bc4" stroke="#fff"/>`+Q[i].map((t,j)=>`<text x="${tx}" y="${ty+j*17}" text-anchor="${an}" font-size="13.4" fill="${j===2?"#f3d58a":"#fff"}" font-weight="${j?400:600}">${t}</text>`).join("");});
   return `<div class="kc">${s.replace('viewBox="0 0 620 350"','viewBox="-55 0 730 350"').replace('<rect width="620"','<rect x="-55" width="730"')}</svg></div>`;},
  // tropical and sidereal circles, 24 degrees apart
  twozodiacs(){const R=170;let s=`<svg width="430" height="430" viewBox="-215 -215 430 430">`;const pt=(l,r)=>{const a=rad(180+l);return [(r*Math.cos(a)).toFixed(1),(-r*Math.sin(a)).toFixed(1)];};[[R+34,R,0,"#dde3f7","#22379a"],[R-4,R-40,24.2,"#f8e8c2","#8a6a14"]].forEach(([a,b,off,bg,ink])=>{for(let i=0;i<12;i++){const l=i*30+off,[x0,y0]=pt(l,a),[x1,y1]=pt(l+30,a),[x2,y2]=pt(l+30,b),[x3,y3]=pt(l,b),[tx,ty]=pt(l+15,(a+b)/2);s+=`<path d="M${x0} ${y0}A${a} ${a} 0 0 0 ${x1} ${y1}L${x2} ${y2}A${b} ${b} 0 0 1 ${x3} ${y3}Z" fill="${i===0?"#fff":bg}" stroke="${ink}"/><text x="${tx}" y="${+ty+7}" text-anchor="middle" font-size="20" font-family="Noto Sans Symbols" fill="${ink}">${ZG[i]}</text>`;}});
   return `<div class="ks"><div>${s}<text y="-34" text-anchor="middle" font-size="15" font-weight="600" fill="#22379a">${T("Outer ring: tropical","Bahar: tropical")}</text><text y="-12" text-anchor="middle" font-size="14" fill="#22379a">${T("used in Western astrology","Western astrology mein")}</text><text y="22" text-anchor="middle" font-size="15" font-weight="600" fill="#8a6a14">${T("Inner ring: sidereal","Andar: sidereal")}</text><text y="44" text-anchor="middle" font-size="14" fill="#8a6a14">${T("used in Vedic astrology","Vedic astrology mein")}</text></svg></div><div>${arguments[0].split("//").map(x=>`<p>${arguments[1](x.trim())}</p>`).join("")}</div></div>`;},
  _wheel:wheel,_D:D,_icon:icon,_PN:PN};};
