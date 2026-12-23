// Lo Shu grid: %lo 14/8/1992 fills it from a birth date, %lo empty prints it with its own numbers, %lo blank leaves the boxes empty
const L=require("./lib");
module.exports=()=>()=>{const box=(f,cap)=>`<div class="lo">${[4,9,2,3,5,7,8,1,6].map(n=>`<span>${f(n)}</span>`).join("")}</div>${cap?`<div class="locap">${cap}</div>`:""}`;
 return {lo:s=>`<div class="lorow">${s.split(";").map(x=>x.trim()).map(x=>{if(x==="empty")return `<div>${box(n=>n)}</div>`;if(x.startsWith("blank"))return `<div>${box(()=>"&nbsp;",x.slice(5).trim())}</div>`;const g=L.grid(...x.split("/").map(Number));return `<div>${box(n=>String(n).repeat(g.filter(y=>y===n).length)||"&nbsp;",x)}</div>`;}).join("")}</div>`};};
