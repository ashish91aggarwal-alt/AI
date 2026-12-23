// node pairs.js : the two editions must have the same skeleton (same drawings, tables, sources, questions) line by line
const fs=require("fs");let bad=0;const sig=l=>{const k=(l.match(/^(@\w+|%\w+|!\w+|\?\?|>>|#+|\^|\||- |\d+\. |====)/)||["text"])[0];
 let x=k;if(/^%(teva|pair|kundli|homes|in|data|emptychart|blank|quizfrom)/.test(l))x+=l.split("||")[0].replace(/^%\w+/,"").replace(/c\d=\S+/g,"").trimEnd();if(k==="|")x+=l.split("|").length;if(k==="^")x=l;if(k==="!rule"||k==="!remedy")x+=l.split("::")[0];if(/^%(steps|cards|vs|flow)/.test(l))x+=l.split("||").length;return x;};
for(let i=0;i<48;i++){const f=String(i).padStart(2,"0")+".txt",r=d=>fs.readFileSync(`${__dirname}/${d}/${f}`,"utf8").trimEnd().split("\n"),a=r("en"),b=r("hi");
 for(let j=0;j<Math.max(a.length,b.length);j++)if(sig(a[j]||"")!==sig(b[j]||"")){console.log(f,j+1,"\n  EN",(a[j]||"").slice(0,110),"\n  HI",(b[j]||"").slice(0,110));bad++;break;}
 // same numbers in both editions
 a.forEach((l,j)=>{if(!b[j])return;const n=s=>(s.match(/\d+(:\d+)?/g)||[]).sort().join();if(n(l)!==n(b[j]))console.log("num",f,j+1,"\n  EN",l.slice(0,230),"\n  HI",b[j].slice(0,230));});}
