// Adds the points of every consultation (birth chart, dasha, gochar) and writes weigh.json, which the table %data sum_NAME prints.
// The lists and rows come from the %reading lines of the consultation, so the sum always belongs to the tables above it.
// Usage: node src/weigh.js   (after general.py and translate.py)
const fs=require("fs"),R=__dirname+"/..",K=R+"/../kit",J=f=>JSON.parse(fs.readFileSync(R+"/"+f));
const out={},langs=require(K+"/lang");
for(const g of ["en","hi"]){
 const main=fs.readdirSync(`${R}/${g}`).filter(f=>/^\d+\.txt$/.test(f)).map(f=>[f,fs.readFileSync(`${R}/${g}/${f}`,"utf8")]);
 const CO=require(K+"/conds")({W:langs[g],B:{today:"2026-12-22"},charts:J("charts.json"),score:J("score.json"),main});
 for(const [f,t] of main){let k="",s="";for(const l of t.split("\n")){let m;
  if(/^(@|===)/.test(l))k="";
  if(m=l.match(/^@client ([\w-]+)/)){k=m[1];(out[k]=out[k]||{})[g]={read:[0,0],dasha:[0,0],gochar:[0,0]};}
  else if(m=l.match(/^%step (\w+)/))s=m[1];
  else if(k&&(m=l.match(/^%reading (.+)/))){const o=Object.fromEntries(m[1].split(" ").map(x=>x.split("="))),w=CO.weigh(o.chart,o),a=out[k][g][s];a[0]+=w.S;a[1]+=w.Q;}}}
 for(const k in out){const a=out[k][g],S=a.read[0]+a.dasha[0]+a.gochar[0],Q=a.read[1]+a.dasha[1]+a.gochar[1];a.sum=[S,Q];a.say=CO.verdict(S,Q)[1];}
}
fs.writeFileSync(R+"/weigh.json",JSON.stringify(out,null,1));
for(const k in out)console.log(k,JSON.stringify(out[k].en));
