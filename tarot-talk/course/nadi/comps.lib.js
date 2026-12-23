// Two drawings of the Nadi course.
//   %four chart=mukul        the Nadi chart: four direction groups with their three signs and the planets in them. %four blank leaves it empty
//   %path Saturn chart=mukul the twelve signs in a row, beginning with the sign of the planet that is read. %path blank leaves it empty, %path plan prints only the places
const L=require("./lib");
module.exports=()=>(K,M,W)=>{const hi=W.code==="hi",t=(e,h)=>hi?h:e,P=W.planets;
 const DIR=[[t("East","East"),t("fire","fire"),"#f8d5c6","#a5331b"],[t("South","South"),t("earth","earth"),"#f8e8c2","#8a6a14"],[t("West","West"),t("air","air"),"#dde3f7","#22379a"],[t("North","North"),t("water","water"),"#d8ebdd","#2f6b4f"]];
 const opt=s=>Object.fromEntries([...s.matchAll(/(\w+)=(\w+)/g)].map(m=>[m[1],m[2]])),chart=k=>{if(!K.charts[k])throw Error("no chart "+k);return K.charts[k];};
 const name=(Q,p)=>P[p]+(Q[p].retro?" (R)":"");
 const four=s=>{const o=opt(s),c=o.chart&&chart(o.chart),Q=c&&L.pos(c);
  return `<div class="four">${DIR.map((d,i)=>`<div style="--b:${d[2]};--i:${d[3]}"><h4>${d[0]} <small>${d[1]}</small></h4><div>${[i,i+4,i+8].map(x=>`<div class="fs"><i>${L.SG[x]}</i><b>${Q?L.PL.filter(p=>Q[p].s===x).sort((a,b)=>Q[a].deg-Q[b].deg).map(p=>name(Q,p)).join("<br>")||"&nbsp;":"&nbsp;"}</b></div>`).join("")}</div></div>`).join("")}</div>`;};
 const KC={1:"g",5:"g",9:"g",2:"y",7:"b",12:"n"},COL={g:"#d8ebdd",y:"#f8e8c2",b:"#dde3f7",n:"#efe9dc"},WORD={1:t("own","apna"),2:t("next","agla"),5:"group",7:t("opposite","saamne"),9:"group",12:t("behind","peeche")};
 const path=s=>{const o=opt(s),c=o.chart&&chart(o.chart),Q=c&&L.pos(c),p=s.trim().split(/\s+/)[0],st=Q?Q[p].s:0,blank=p==="blank";
  return `<div class="path">${[...Array(12)].map((_,i)=>{const n=i+1,x=(st+i)%12,who=Q?L.PL.filter(z=>Q[z].s===x).sort((a,b)=>Q[a].deg-Q[b].deg).map(z=>`<b${z===p?' class="who"':""}>${name(Q,z)}</b>`).join(""):"";return `<div style="background:${blank?"#fffdf7":COL[KC[n]]||"#fffdf7"}"><i>${n}</i>${Q?`<span>${L.SG[x].slice(0,x===8?11:20)}</span>`:""}${who||"<em>&nbsp;</em>"}<small>${blank?"":WORD[n]||""}</small></div>`;}).join("")}</div>`;};
 return {four,path};};
