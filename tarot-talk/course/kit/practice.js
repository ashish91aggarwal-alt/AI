// The practice sheet book of a course. make.js calls this before it reads the pages, when book.json has "practice": true. Extra lines in the pages:
//   %sheet easy | 3, 7 | 10 | Count the houses      starts a new numbered sheet on a new page: level (easy, medium, hard), chapters to learn first, minutes, title
//   @@ any page line                                 belongs to the answer of this sheet
//   %drill name key=value ...                        questions and answers made from the chart data (drills.js here, or drills.js in the book folder)
//   %sheets                                          table of the sheets of this chapter
//   %answers                                         prints all answers that were not printed yet, each with a link back to its sheet
//   {s12} and {a12}                                  the page of sheet 12, and the page of its answer
// A sheet without an answer stops the build. "%sheet form | ..." makes a blank form, which needs no answer.
const fs=require("fs");
module.exports=({M,W,B,BD,charts,conds})=>{
 const lang=B.lang||"en",ctx={lang,charts,score:M.score,today:B.today,conds},D={...require("./drills")(M,ctx),...(fs.existsSync(BD+"/drills.js")?require(BD+"/drills.js")(M,ctx):{})};
 const S=W.practice,sheets=[],wait=[];let chapter=0;
 const main=B.mainCharts?JSON.parse(fs.readFileSync(require("path").resolve(BD,B.mainCharts))):{},born=new Set(Object.values(main).map(c=>c.birth));
 for(const [k,c] of Object.entries(charts))if(c.birth&&born.has(c.birth))throw Error("chart "+k+" is already used in the main book");
 function expand(txt,file){const out=[],L=txt.split("\n"),tables=[];let cur=null;
  const answer=l=>{if(!cur)throw Error(file+" answer line outside a sheet: "+l);cur.a.push(l);};
  L.forEach((l,i)=>{const at=file+":"+(i+1);let m;
   if(m=l.match(/^@ch (\d+)/)){chapter=+m[1];cur=null;}
   if(/^@(level|sec)/.test(l))cur=null;
   if(m=l.match(/^%sheet (easy|medium|hard|form) \|([^|]*)\|([^|]*)\|(.+)$/)){cur={n:sheets.length+1,level:m[1],learn:m[2].trim(),min:m[3].trim(),t:m[4].trim(),a:[],ch:chapter,at};sheets.push(cur);if(m[1]!=="form")wait.push(cur);out.push("====",`%sheethead ${cur.n} | ${cur.level} | ${cur.learn} | ${cur.min} | ${cur.t}`);return;}
   if(l.startsWith("@@ "))return answer(l.slice(3));
   if(l==="@@")return answer("");
   if(m=l.match(/^%drill (\w+)\s*(.*)$/)){if(!D[m[1]])throw Error(at+" no drill "+m[1]);const o={},re=/(\w+)=(\S+)/g;let x;while(x=re.exec(m[2]))o[x[1]]=x[2];const r=D[m[1]](o);out.push(...glue(r.q),"");[...glue(r.a),""].forEach(answer);return;}
   if(l==="%sheets"){tables.push([out.length,chapter]);out.push("");return;}
   if(l==="%answers"){cur=null;for(const s of wait.splice(0)){if(!s.a.some(x=>x.trim()))throw Error(s.at+" sheet "+s.n+" has no answer");out.push(`%answerhead ${s.n} | ${s.t}`,...s.a);}return;}
   out.push(l);});
  for(const [i,c] of tables)out[i]=["| "+[S.sheet,S.what,S.level,S.time,W.page[0].toUpperCase()+W.page.slice(1)].join(" | ")+" |",...sheets.filter(s=>s.ch===c).map(s=>`| ${s.n} | ${s.t}${/[.?!]$/.test(s.t)?"":"."} | ${S[s.level]} | ${s.min?s.min+" "+S.min:""} | {s${s.n}} |`)].join("\n");
  return out.join("\n");}
 const glue=a=>a.flatMap((l,i)=>i&&l.startsWith("| ")!==a[i-1].startsWith("| ")?["",l]:[l]);   // an empty line keeps two tables apart
 return {expand,sheets,left:()=>wait.map(s=>s.n)};};
