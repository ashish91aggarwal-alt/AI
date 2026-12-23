// Tables of the course, worked out from lib.js. en/facts.js and hi/facts.js call this with their language.
// Keys that carry a value: %data nw_MEERA_JOSHI, bd_14_8_1992, pd_MEERA (every word on its own), num_9876501234, qt_girl (quarter of the birth star of a chart), yr_6_12 (three personal years)
const L=require("./lib"),fs=require("fs"),path=require("path");
module.exports=(lang,dir)=>M=>{const hi=lang==="hi",t=(e,h)=>hi?h:e,P=p=>hi?{Sun:"Surya",Moon:"Chandra",Mars:"Mangal",Mercury:"Budh",Jupiter:"Guru",Venus:"Shukra",Saturn:"Shani",Rahu:"Rahu",Ketu:"Ketu"}[p]:p;
 const row=a=>"| "+a.join(" | ")+" |",plus=a=>a.join(" + "),steps=n=>L.chain(n).join(", "),D={};
 const N=[1,2,3,4,5,6,7,8,9];
 D.letters=()=>[row([t("Value","Value")+"{14}",t("Letters","Letters"),t("Planet","Planet")]),...N.slice(0,8).map(v=>row([v,Object.keys(L.VAL).filter(k=>L.VAL[k]===v).sort().join(", "),P(L.PLANET[v])]))];
 D.pyth=()=>[row(["Value{14}",t("Letters in the other table","Doosri table ke letters")]),...N.map(v=>row([v,"ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("").filter((_,i)=>i%9+1===v).join(", ")]))];
 D.alpha=()=>{const A="ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");return [row(["A","B","C","D","E","F","G","H","I","J","K","L","M"]),row(A.slice(0,13).map(c=>L.VAL[c])),"",row(A.slice(13)),row(A.slice(13).map(c=>L.VAL[c]))];};
 const F={same:t("same","same"),good:t("friend","friend"),easy:t("easy","easy"),plain:"",care:t("care","care")};
 D.friends=()=>[row([t("Birth number","Birth number")+"{18}",t("Best numbers","Best numbers"),t("Also easy","Yeh bhi easy"),t("No special link","Koi khaas link nahi"),t("Take care with","Dhyan rakhiye")]),
  ...N.map(o=>{const g=k=>N.filter(n=>L.fit(n,o)===k).join(", ")||t("None","Koi nahi");return row([o,o===4||o===8?g("good"):[o,...N.filter(n=>L.fit(n,o)==="good")].join(", "),o===5?t("All others","Baaki sab"):o===4||o===8?t("None","Koi nahi"):g("easy"),g("plain"),g("care")]);})];
 // for every Mulank and Bhagyank: the Mulank decides, the Bhagyank breaks a tie
 const S={same:3,good:2,easy:1,plain:0,care:-2},W=(n,o)=>(o===4||o===8)&&L.fit(n,o)==="good"?3:S[L.fit(n,o)];
 const best=(m,b)=>{const a=N.map(n=>[n,W(n,m)*2+W(n,b)]).filter(([n])=>L.fit(n,m)!=="care").sort((x,y)=>y[1]-x[1]||x[0]-y[0]);const tops=[...new Set(a.map(x=>x[1]))];return a.filter(x=>x[1]>=tops[1]).slice(0,3).map(x=>x[0]);};
 L.best=best;
 D.pairs=()=>[row([t("Mulank","Mulank")+"{12}",...N]),...N.map(m=>row([m,...N.map(b=>best(m,b).join(", "))]))];
 D.compounds=()=>[row([t("One digit","Ek digit")+"{16}",t("Compound numbers that lead to it","Is par jaane wale compound numbers")]),...N.map(n=>row([n,Array.from({length:52},(_,i)=>i+1).filter(x=>x>9&&L.one(x)===n).join(", ")]))];
 D.alias=()=>{const A={33:24,34:25,35:26,36:27,38:29,39:30,40:31,41:32,42:24,44:26,45:27,46:37,47:29,48:30,49:31,50:32,52:43},k=Object.keys(A);
  return [row([t("Number{11}","Number{11}"),t("Read as","Yeh padhiye"),t("Number{11}","Number{11}"),t("Read as","Yeh padhiye"),t("Number{11}","Number{11}"),t("Read as","Yeh padhiye")]),...[0,1,2,3,4,5].map(i=>row([k[i],A[k[i]],k[i+6],A[k[i+6]],k[i+12]||"",A[k[i+12]]||""]))];};
 D.syll=()=>{const c=i=>[L.NAK[i],...[0,1,2,3].map(j=>`${L.SY[i][j]} <i class="dv">${L.DV[i][j]}</i>`)];return [row(["Star{16}","1","2","3","4"]),...L.NAK.map((_,i)=>row(c(i)))];};
 const half=(a,b)=>()=>D.syll().filter((_,i)=>!i||i>a&&i<=b);
 D.syll1=half(0,14);D.syll2=half(14,27);
 D.signsyl=()=>[row(["Sign{17}",t("The nine sounds","Nau sounds")]),...L.SIGN.map((s,i)=>row([s,Array.from({length:9},(_,k)=>i*9+k).map(q=>L.SY[Math.floor(q/4)][q%4]).join(", ")]))];
 D.groups=()=>[row([t("Number","Number")+"{12}",t("Group","Group"),t("Letters","Letters"),t("Sign of the group","Group ka symbol"),"Direction"]),...L.GROUP.map((g,i)=>row([i+1,g[0],g[3],hi?["Garuda","Billi","Sher","Kutta","Saanp","Chooha","Hiran","Bhed"][i]:g[1],g[2]]))];
 const TI={a:["Nanda","1, 6, 11"],i:["Bhadra","2, 7, 12"],u:["Jaya","3, 8, 13"],e:["Rikta","4, 9, 14"],o:["Purna",t("5, 10, 15","5, 10, 15")]};
 D.swara=()=>[row(["Vowel{13}",t("First sounds of the name","Naam ki pehli sounds"),t("Tithi group","Tithi group"),"Tithis"]),...Object.entries(L.VOWEL).map(([v,l])=>row([v,l.split(" ").join(", "),...TI[v]]))];
 const V=["a","i","u","e","o"],ST=hi?["Bachpan","Jawaani","Full","Budhaapa","Rest"]:["Child","Youth","Full","Old","Rest"];
 D.stages=()=>[row([t("Vowel of the name","Naam ka vowel")+"{24}",...V.map(v=>TI[v][0])]),...V.map((v,i)=>row([v,...V.map((w,j)=>ST[(j-i+5)%5])]))];
 const nw=n=>{const x=L.name(n);return [row([t("Word","Word")+"{20}",t("Letters and values","Letters aur values"),"Total{12}",t("One digit","Ek digit")+"{14}"]),...x.w.map(w=>row([`**${w.w}**`,w.l.map(a=>a.join(" ")).join(", "),w.s,w.one])),
  ...(x.w.length>1?[row([`**${t("Full name","Poora naam")}**`,plus(x.w.map(w=>w.one)),`**${x.c}**`,`**${x.one}**`])]:[])];};
 const bd=(d,m,y)=>{const x=L.date(d,m,y);return [row([t("Birth number","Birth number")+"{20}",t("What is added","Kya jodte hain"),"Total{20}",t("One digit","Ek digit")+"{14}"]),row(["**Mulank**",d>9?plus(L.digits(d)):t(`The day is ${d}.`,`Din ${d} hai.`),d>9?steps(L.sum(L.digits(d))):d,`**${x.mul}**`]),row(["**Bhagyank**",plus(x.dig.filter(Boolean)),steps(x.total),`**${x.bhag}**`])];};
 const T=JSON.parse(fs.readFileSync(path.join(__dirname,"charts.json"))),SI=L.SIGN;
 const qt=k=>{const c=T[k],m=c.planets[1],[a,b]=m.degree_in_sign.match(/\d+/g).map(Number),lon=SI.indexOf(m.sign)*30+a+b/60,q=L.quarter(lon);
  return [row([t("Step","Step")+"{26}",t("Result","Result")]),row([t("Place of the Moon","Chandra ki jagah"),`${m.sign}, ${a} degrees ${b} minutes`]),row([t("Birth star and quarter","Birth star aur quarter"),`${L.NAK[q.star]}, ${t("quarter","quarter")} ${q.pada}`]),row([t("Naming letter","Naming letter"),`${q.syl} <i class="dv">${q.dv}</i>`]),row([t("Sounds of the whole star","Poore star ki sounds"),L.SY[q.star].join(", ")]),row([t("Sounds of the whole sign","Poore sign ki sounds"),Array.from({length:9},(_,i)=>q.sign*9+i).map(i=>L.SY[Math.floor(i/4)][i%4]).join(", ")])];};
 const pd=l=>[row([t("Name","Naam")+"{26}",t("Letters added","Letters ka total"),"Total{12}",t("One digit","Ek digit")+"{14}"]),...l.map(n=>{const x=L.name(n);return row([`**${n[0]+n.slice(1).toLowerCase().replace(/ (.)/g,(_,c)=>" "+c.toUpperCase())}**`,x.w.length>1?plus(x.w.map(w=>w.one)):plus(x.w[0].l.map(a=>a[1])),x.c,x.one]);})];
 const num=s=>{const x=L.num(s);return [row([t("Digits","Digits")+"{50}","Total",t("One digit","Ek digit")]),row([plus(L.digits(s).filter(Boolean)),steps(x.t),`**${x.one}**`])];};
 const yr=(d,m)=>[row([t("Year","Saal")+"{16}",t("What is added","Kya jodte hain"),"Total{20}",t("Personal year","Personal year")+"{18}"]),...[2026,2027,2028].map(y=>{const a=L.digits(""+d+m+y);return row([y,plus(a.filter(Boolean)),steps(L.sum(a)),`**${L.one(L.sum(a))}**`]);})];
 // only the keys that a page asks for
 const text=fs.readdirSync(dir).filter(f=>f.endsWith(".txt")).map(f=>fs.readFileSync(dir+"/"+f,"utf8")).join("\n");
 for(const m of text.matchAll(/^%data ((nw|bd|qt|pd|num|yr)_(\w+))$/gm)){const a=m[3].split("_");D[m[1]]={nw:()=>nw(a.join(" ")),bd:()=>bd(...a.map(Number)),qt:()=>qt(m[3]),pd:()=>pd(m[3].split("__").map(x=>x.replace(/_/g," "))),num:()=>num(a[0]),yr:()=>yr(...a.map(Number))}[m[2]];}
 return D;};
