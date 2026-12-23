// Puts the condition lists (en-*.txt, hi-*.txt, read by lists.js), the worked weighings and the end of each chapter (recap.js) into the chapters of ../en or ../hi.
//   node build.js en         the lists stand between "%% cond" and "%% end cond", the weighings between "%% weigh rohan 10" and "%% end weigh". It can run again after every change
//   node build.js en show    prints the conditions that have no code
//   node build.js en weigh rohan 10     prints one weighing
const fs=require("fs"),path=require("path"),L=require("../lk"),[lang="en",cmd,a1,a2]=process.argv.slice(2),C=require("./lists").open(lang),recap=require("./recap")(lang),D=path.join(__dirname,"..",lang),hi=lang==="hi";
const charts={...JSON.parse(fs.readFileSync(path.join(__dirname,"../../basic/charts.json"))),...require("../consult/facts").charts},rows=C.lists.flatMap(l=>l.rows),free=rows.filter(r=>!r.code);
if(cmd==="show"){console.log(free.map(r=>r.ch+": "+r.words).join("\n"));process.exit();}
if(cmd==="weigh"){console.log(C.print(L.teva(charts[a1]),+a2).join("\n"));process.exit();}
const T=hi?["Agar yeh ho, to yeh matlab","Special combinations"]:["If this is present, it means this","Special combinations"];
for(const f of fs.readdirSync(D).filter(f=>/^\d+\.txt$/.test(f))){const file=path.join(D,f),ls=C.lists.filter(l=>l.ch===+f.slice(0,2)&&(l.ch===+f.slice(0,2)));let t=fs.readFileSync(file,"utf8"),was=t;
 t=t.replace(/(%% weigh (\w+) (\d+)\n)[\s\S]*?(%% end weigh\n)/g,(_,a,k,h,z)=>a+C.print(L.teva(charts[k]),+h).join("\n")+"\n"+z);
 if(ls.length){t=t.replace(/%% cond\n[\s\S]*?%% end cond\n/g,"");const body=["%% cond","## "+T[0]];
  for(const l of ls){const line=r=>`${C.conditionLine(r)} ^ ${l.src} =${r.tone}${r.pts}`,a=l.rows.filter(r=>!r.combo),b=l.rows.filter(r=>r.combo),many=ls.length>1;
   if(a.length)body.push(`%list ${l.id}${many||b.length?" | "+l.title:""}`,...a.map(line));if(b.length)body.push(`%list ${l.id}-combinations | ${many?l.title+": "+T[1].toLowerCase():T[1]}`,...b.map(line));}
  body.push("%% end cond","");const m=t.match(/^%% lists here\n/m);let at=m?m.index+m[0].length:t.search(/^## (Example|Two examples|Practice|Udaharan|Do example|Khud)/m);if(at<0)at=t.search(/^\?\?/m);if(at<0)throw Error(f+" has no place for the lists");
  t=t.slice(0,at)+body.join("\n")+t.slice(at);}
 const R=recap.lines(+f.slice(0,2));if(R)t=t.replace(/%% recap\n[\s\S]*?%% end recap\n/g,"").trimEnd()+"\n"+["%% recap",...R,"%% end recap",""].join("\n");
 if(t!==was)fs.writeFileSync(file,t);}
console.log(rows.length,"conditions,",free.length,"in free words");
