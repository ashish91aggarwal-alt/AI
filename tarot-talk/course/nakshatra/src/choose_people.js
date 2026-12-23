// Chooses one made-up person for each nakshatra chapter: a chart in which several lines of that chapter are true, on both sides, with a new rising sign each time.
// Usage: node src/choose_people.js <folder of find_people.py>  -> people.json and src/star_people.json
const fs=require("fs"),path=require("path"),D=path.resolve(process.argv[2]),R=path.resolve(__dirname,".."),J=f=>JSON.parse(fs.readFileSync(f));
const NAMES="Advait Bhoomi Chinmay Devyani Ekansh Falguni Gaurav Harini Janki Kartik Leena Mayank Navya Parth Rashmi Siddharth Tanya Utkarsh Vaishali Yuvraj Zarina Abhay Chhaya Barun Dhara Nitin Swara".split(" ");
const W=require("../../kit/lang").en,charts=J(D+"/charts.json"),score=J(D+"/score.json"),people=J(D+"/people.json"),files=fs.readdirSync(R+"/en").filter(f=>/^(0[89]|[12]\d|3[0-4])\.txt$/.test(f)).sort();
const strip=s=>s.replace(/^%reading.*$/gm,""),CO=require("../../kit/conds")({W,B:{today:"2026-12-22"},charts,score,main:files.map(f=>[f,strip(fs.readFileSync(R+"/en/"+f,"utf8"))])});
const NAK=J(R+"/stars.json").nak,used={},out={_today:"2026-12-22"},sp={},usedPada={1:0,2:0,3:0,4:0},vd={};
NAK.forEach((N,i)=>{const slug=N.toLowerCase().replace(/ /g,"-"),list=[slug,slug+"-combos",slug+"-padas",slug+"-aspects"].filter(x=>CO.lists.some(l=>l.id===x)).join(",");let best=null;
 for(const k in charts)if(charts[k].nak===N){const w=CO.weigh(k,{list});const n=w.rows.length,b=(w.S>0)+(w.Q>0);const r=score[k].rising,v=w.verdict[0],co=w.rows.filter(x=>x.kind==="combo").length;
  const val=-Math.abs(n-6)*3+b*4+Math.min(co,3)*2-(used[r]||0)*4-usedPada[charts[k].pada]*.8-(vd[v]||0)*.4-(v==="low"?20:0)-(score[k].planets.filter(p=>p.burnt).length>2?3:0);if(!best||val>best.val)best={k,val,r,v,n};}
 const nm=NAMES[i].toLowerCase();out[nm]=people[best.k];sp[N]=[nm,charts[best.k].pada];used[best.r]=(used[best.r]||0)+1;usedPada[charts[best.k].pada]++;vd[best.v]=(vd[best.v]||0)+1;console.log(N,nm,"rising",best.r+1,"pada",charts[best.k].pada,"lines",best.n,best.v,JSON.stringify(people[best.k]));});
fs.writeFileSync(R+"/people.json",JSON.stringify(out,null,0).replace(/\],/g,"],\n"));fs.writeFileSync(R+"/src/star_people.json",JSON.stringify(sp));
