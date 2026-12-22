// Charts and diagrams, drawn in code. North Indian chart: house 1 is always the top diamond, counted anticlockwise.
const SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
const HI = {Sun:"Surya",Moon:"Chandra",Mars:"Mangal",Mercury:"Budh",Jupiter:"Guru",Venus:"Shukra",Saturn:"Shani",Rahu:"Rahu",Ketu:"Ketu"};
const POLY = {1:[[.5,0],[.75,.25],[.5,.5],[.25,.25]],2:[[0,0],[.5,0],[.25,.25]],3:[[0,0],[.25,.25],[0,.5]],4:[[.25,.25],[.5,.5],[.25,.75],[0,.5]],
 5:[[0,.5],[.25,.75],[0,1]],6:[[0,1],[.25,.75],[.5,1]],7:[[.5,.5],[.75,.75],[.5,1],[.25,.75]],8:[[.5,1],[.75,.75],[1,1]],9:[[1,1],[.75,.75],[1,.5]],
 10:[[1,.5],[.75,.75],[.5,.5],[.75,.25]],11:[[1,.5],[.75,.25],[1,0]],12:[[1,0],[.75,.25],[.5,0]]};
const MID = {1:[.5,.23],2:[.25,.085],3:[.088,.25],4:[.25,.5],5:[.088,.75],6:[.25,.915],7:[.5,.77],8:[.75,.915],9:[.9,.75],10:[.75,.5],11:[.9,.25],12:[.75,.085]};
const NUM = {1:[.5,.44],2:[.25,.19],3:[.2,.25],4:[.44,.5],5:[.2,.75],6:[.25,.81],7:[.5,.56],8:[.75,.81],9:[.8,.75],10:[.56,.5],11:[.8,.25],12:[.75,.19]};

function kundli(size, o) {
  const {fill={}, text={}, nums={}, line="#A8801A", bg="#fffdf7", ink="#2B2118", numInk="#8a6a14", font=14, numFont=13, extra="", sw=1.8} = o;
  const P = a => a.map(([x,y]) => `${(x*size).toFixed(1)},${(y*size).toFixed(1)}`).join(" ");
  let s = `<svg class="kundli" viewBox="-3 -3 ${size+6} ${size+6}" width="${size}" height="${size}" role="img">`;
  s += `<rect x="0" y="0" width="${size}" height="${size}" fill="${bg}"/>`;
  for (const h in fill) s += `<polygon points="${P(POLY[h])}" fill="${fill[h]}"/>`;
  for (let h=1;h<=12;h++) s += `<polygon points="${P(POLY[h])}" fill="none" stroke="${line}" stroke-width="${sw}" stroke-linejoin="round"/>`;
  s += `<rect x="0" y="0" width="${size}" height="${size}" fill="none" stroke="${line}" stroke-width="${sw*1.8}"/>`;
  for (const h in nums) { const [x,y]=NUM[h], numFont=[1,4,7,10].includes(+h)?o.numFont||13:Math.min(o.numFont||13,size/20); s += `<text x="${x*size}" y="${y*size+numFont*.36}" text-anchor="middle" font-size="${numFont}" fill="${numInk}" font-weight="600">${nums[h]}</text>`; }
  for (const h in text) { let L=[].concat(text[h]);const [x,y]=MID[h], lh=font*1.2;
    // three or more names in a top or bottom triangle: the wide row takes two or three of them
    if([2,6,8,12].includes(+h)&&L.length>2&&L.every(t=>typeof t==="string")){const n=L.length>4?3:2,up=+h===2||+h===12;L=up?[L.slice(0,n).join(" "),L.slice(n).join(" ")]:[L.slice(0,L.length-n).join(" "),L.slice(-n).join(" ")];}
    L.forEach((t,i)=>{ const it = typeof t==="string"?{t}:t; s += `<text x="${x*size}" y="${y*size+font*.36+(i-(L.length-1)/2)*lh}" text-anchor="middle" font-size="${it.f||(L.length&&[3,5,9,11].includes(+h)&&font<16?Math.min(font-1.5,size/22.5):font)}" fill="${it.c||ink}" font-weight="${it.w||600}">${it.t}</text>`; }); }
  return s + extra + "</svg>";
}
const allNums = lagnaIdx => Object.fromEntries([...Array(12)].map((_,i)=>[i+1,(lagnaIdx+i)%12+1]));

// Saturn's three aspects from house 1: to houses 3, 7 and 10
function shaniDrishti(size, c) {
  const at = h => MID[h].map(v=>v*size), [x0,y0]=[.5*size,.27*size];
  const arrow = (h,dx=0,dy=0) => { const [x,y]=at(h); return `<line x1="${x0}" y1="${y0}" x2="${x+dx}" y2="${y+dy}" stroke="${c.arrow}" stroke-width="3" marker-end="url(#ah${c.id})"/>`; };
  const extra = `<defs><marker id="ah${c.id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="${c.arrow}"/></marker></defs>`
   + arrow(3,size*.105,size*.0) + arrow(7,0,-size*.075) + arrow(10,-size*.06,-size*.075)
   + `<circle cx="${x0}" cy="${.17*size}" r="${size*.085}" fill="${c.disc}"/><text x="${x0}" y="${.17*size+4}" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">Shani</text>`;
  const t = (n)=>({t:n,c:c.label,f:22,w:700});
  return kundli(size,{fill:{1:c.f1,3:c.f2,7:c.f2,10:c.f2},text:{3:t("3"),7:t("7"),10:t("10")},line:c.line,bg:c.bg,extra});
}

// Zodiac wheel for the cover
function wheel(R, c) {
  const G = ["♈","♉","♊","♋","♌","♍","♎","♏","♐","♑","♒","♓"].map(g=>g+"\uFE0E");
  const N = ["Mesh","Vrishabh","Mithun","Kark","Simha","Kanya","Tula","Vrishchik","Dhanu","Makar","Kumbh","Meen"];
  const pt=(r,a)=>[(r*Math.cos(a)).toFixed(1),(r*Math.sin(a)).toFixed(1)], rad=d=>d*Math.PI/180;
  let s=`<svg viewBox="${-R-4} ${-R-4} ${2*R+8} ${2*R+8}" width="${2*R}" height="${2*R}">`;
  for (const [r,w] of [[R,2.5],[R-7,1],[R*.8,1],[R*.62,1.5]]) s+=`<circle r="${r}" fill="none" stroke="${c.gold}" stroke-width="${w}"/>`;
  for (let i=0;i<108;i++){const a=rad(i*360/108),[x1,y1]=pt(R-7,a),[x2,y2]=pt(R-(i%9?12:18),a);s+=`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c.gold}" stroke-width="1"/>`;}
  for (let i=0;i<12;i++){const b=rad(-90-i*30-15),a=rad(-90-i*30),[x1,y1]=pt(R*.62,b),[x2,y2]=pt(R-7,b);
    s+=`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c.gold}" stroke-width="1"/>`;
    const [gx,gy]=pt(R*.71,a),[nx,ny]=pt(R*.865,a);
    s+=`<text x="${gx}" y="${+gy+10}" text-anchor="middle" font-size="29" font-family="Noto Sans Symbols" fill="${c.pale}">${G[i]}</text>`;
    const deg=-i*30, flip=Math.abs(((deg%360)+360)%360-180)<89; // keep lower names upright
    s+=`<text transform="translate(${nx} ${ny}) rotate(${flip?deg+180:deg})" y="5" text-anchor="middle" font-size="14.5" letter-spacing=".6" fill="${c.pale}">${N[i]}</text>`;}
  return s+"</svg>";
}
module.exports={SIGNS,HI,kundli,allNums,shaniDrishti,wheel,MID};
