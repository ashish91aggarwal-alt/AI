// The quick notes use the same tables as the full book. The zone table is made shorter.
module.exports=M=>{const F=require("../hi/facts.js")(M);return {...F,zones_quick:()=>F.zones().map(r=>{const c=r.split("|").map(x=>x.trim());return `| ${[c[1],c[2],c[4],c[5]].join(" | ")} |`;})};};
