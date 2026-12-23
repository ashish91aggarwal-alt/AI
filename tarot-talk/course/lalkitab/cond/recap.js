// Combined results, common mistakes and points to remember of every chapter. build.js prints them into the main book and into the quick notes, so both always say the same.
//   en-recap.txt:  # 15              the chapter
//                  & A | B :: text    conditions of the lists that come together. A is a code (Sun@7) or the first words of a condition. "+asleep" takes 1 point away
//                  & =A :: text      a case in our own words, without conditions of the lists
//                  x mistake :: what to do instead
//                  * a point to remember
//   hi-recap.txt has the same lines in the same order. A line with & holds only the text, because the conditions come from hi-*.txt.
// The points in the chapters about planets follow the six steps of Chapter 25: a longer line about the same planets takes the place of the shorter one.
const fs=require("fs"),path=require("path"),L=require("../lk"),LISTS=require("./lists");
const norm=c=>c.split(" & ").map(p=>p.includes("+")&&!p.includes("@")?p.split("+").sort().join("+"):p.replace(/@([\d,]+)$/,(_,n)=>"@"+n.split(",").sort((a,b)=>a-b).join(","))).sort().join("&");
module.exports=lang=>{const hi=lang==="hi",t=(e,h)=>hi?h:e,flat=l=>LISTS.open(l).lists.flatMap(x=>x.rows),E=flat("en"),H=hi?flat("hi"):E,out={};
 const at=(ch,i)=>`recap, chapter ${ch}, "${i}"`;
 const find=(ch,ref)=>{const all=/^\w+@\d+ alone$/.test(ref),r=all?ref.slice(0,-6):ref,code=/[@+=]/.test(r),hit=E.map((x,i)=>[x,i]).filter(([x])=>code?x.code&&x.code.split(" or ").some(a=>norm(all?a.split(" & ")[0]:a)===norm(r)&&all===/alone/.test(x.words)):x.words.startsWith(r));
  const near=hit.filter(([x])=>ch>14&&ch<26&&x.ch>14&&x.ch<26),own=hit.some(([x])=>x.ch===ch)?hit.filter(([x])=>x.ch===ch):near,exact=(own.length?own:hit),e=exact.filter(([x])=>x.words===r);const f=e.length?e:exact;if(!f.length)throw Error(at(ch,ref)+" is not in the lists");if(f.length>1&&!code)throw Error(at(ch,ref)+" fits more than one line");return f[0][1];};
 const alt=x=>(x.code||"").split(" or ")[0].split(" & ").filter(p=>p&&p[0]!=="!");
 // a longer line about the same planets, true together with the shorter one
 const longer=(b,a)=>a.ps.length>0&&!b.look&&a.ps.every(p=>b.ps.includes(p))&&(b.ps.length>a.ps.length||alt(b).length>alt(a).length);
 const en=fs.readFileSync(path.join(__dirname,"en-recap.txt"),"utf8").trim().split("\n"),tx=hi?fs.readFileSync(path.join(__dirname,"hi-recap.txt"),"utf8").trim().split("\n"):en;
 if(en.length!==tx.length)throw Error(`hi-recap.txt has ${tx.length} lines, the English file has ${en.length}`);let ch;
 en.forEach((l,n)=>{const m=tx[n];if(l[0]!==m[0])throw Error(`recap line ${n+1} does not begin like the English line`);
  if(l[0]==="#"){ch=+l.slice(2);if(+m.slice(2)!==ch)throw Error(`recap line ${n+1}: chapter`);out[ch]={sum:[],bad:[],keep:[]};return;}
  const o=out[ch],body=m.slice(2).trim();if(l[0]==="*"){o.keep.push(body);return;}
  if(l[0]==="x"){const [a,b]=body.split(" :: ");if(!b)throw Error(at(ch,body));o.bad.push([a,b]);return;}
  if(l[2]==="="){const [a,b]=body.slice(1).split(" :: ");if(!b)throw Error(at(ch,body));o.sum.push({own:a,text:b,rows:[]});return;}
  const [refs,te]=l.slice(2).split(" :: "),text=hi?body:te,rows=refs.split(" | ").map(r=>{const sleep=/ \+asleep$/.test(r),i=find(ch,r.replace(/ \+asleep$/,"").trim());return {e:E[i],h:H[i],sleep};});
  rows.forEach(r=>{r.out=rows.some(b=>b!==r&&longer(b.e,r.e));r.n=Math.max(1,r.e.pts-(r.sleep?1:0));});check(ch,rows,refs);
  const live=rows.filter(r=>!r.out),S=live.filter(r=>r.e.tone!=="-").reduce((a,r)=>a+r.n,0),Q=live.filter(r=>r.e.tone!=="+").reduce((a,r)=>a+r.n,0);
  o.sum.push({rows,text,S,Q});});
 // can the places stand in one birth chart, and is there a longer line in the lists that should have been named?
 function check(ch,rows,refs){if(ch<15||ch>25)return;const T={};for(const r of rows)for(const p of alt(r.e)){const m=p.match(/^(\w+)@(\d+)/);if(m)T[m[1]]=+m[2];}
  for(const r of rows)for(const p of alt(r.e))if(/^\w+(\+\w+)+$/.test(p)){const a=p.split("+"),h=a.map(x=>T[x]).find(Boolean);if(h)a.forEach(x=>T[x]=h);}
  const far=(a,b)=>{const d=Math.abs(T[a]-T[b]);return Math.min(d,12-d);};if(T.Sun&&T.Mercury&&far("Sun","Mercury")>1||T.Sun&&T.Venus&&far("Sun","Venus")>2||T.Venus&&T.Mercury&&far("Venus","Mercury")>3)throw Error(at(ch,refs)+" cannot stand in one birth chart");
  const holds=c=>c.split(" & ").every(s=>{const q=s.replace(/^!/,""),w=q.match(/[A-Z][a-z]+/g)||[];return w.length&&w.every(p=>T[p])&&LISTS.open("en").holds({code:s},T);});
  for(const x of E)if(x.code&&!x.look&&!rows.some(r=>r.e===x||norm(r.e.code||"")===norm(x.code))&&x.ps.length>1&&x.code.split(" or ").some(holds)&&rows.some(r=>!r.out&&longer(x,r.e)))throw Error(at(ch,refs)+` leaves out the longer line "${x.words}"`);}
 const sum=s=>{const n=t(`Support ${s.S}, pressure ${s.Q}: `,`Support ${s.S}, pressure ${s.Q}: `);return n+(s.S+s.Q<3?t("this says too little.","yeh bahut kam batata hai."):s.S>=2*s.Q?t("the good side leads.","achhi side aage hai."):s.Q>=2*s.S?t("the hard side leads.","mushkil side aage hai."):t("both sides are true.","dono sides sach hain."));};
 // the lines of the kit for the end of a chapter. The points are added where Chapter 25 adds them, in the chapters about planets
 const lines=ch=>{const o=out[ch];if(!o)return null;const w=r=>r.h.words+(r.sleep?t(", and it sleeps",", aur yeh soya hai"):"");return [
  ...o.sum.map(s=>`!together ${s.own||s.rows.map(w).join(". ")} :: ${s.text}${s.rows.length&&ch>14&&ch<26?` **${sum(s)}**`:""} ^ Modern practice`),
  ...o.bad.map(x=>`!mistake ${x[0]} :: ${x[1]}`),...o.keep.map(x=>"!point "+x)];};
 return {data:out,lines};};
if(require.main===module){const R=module.exports(process.argv[2]||"en");for(const c in R.data)for(const s of R.data[c].sum)console.log(c,s.rows.map(r=>(r.out?"(out) ":"")+r.h.words+(r.sleep?" [asleep]":"")+` [${r.e.tone}${r.n}] ${r.e.mean}`).join("\n    & "),"\n    =>",`+${s.S} -${s.Q}`,s.text);}
