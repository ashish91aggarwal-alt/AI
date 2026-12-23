// Tables of the Nadi course, worked out from charts.json, sky.json and lib.js. en/facts.js and hi/facts.js call this with their language.
// Keys: nadi_NAME (who acts on whom), group_NAME, meet_NAME (first contact of every planet), swap_NAME, round_NAME (yearly round), srund_NAME, gochar_NAME, main_NAME, sub_NAME, part_NAME, count_NAME
const L=require("./lib"),fs=require("fs"),path=require("path");
const make=(lang,folder)=>{const hi=lang==="hi",t=(e,h)=>hi?h:e;
 const HP={Sun:"Surya",Moon:"Chandra",Mars:"Mangal",Mercury:"Budh",Jupiter:"Guru",Venus:"Shukra",Saturn:"Shani"},P=p=>hi?HP[p]||p:p,the=p=>!hi&&(p==="Sun"||p==="Moon")?"the "+p:P(p);
 const CH=JSON.parse(fs.readFileSync(path.join(__dirname,folder,"charts.json"))),row=a=>"| "+a.join(" | ")+" |",AND=t(" and "," aur ");
 const list=a=>!a.length?t("None","Koi nahi"):a.length<2?a.join(""):a.slice(0,-1).join(", ")+AND+a[a.length-1];
 const MO="January February March April May June July August September October November December".split(" "),dt=s=>{const [y,m,d]=L.day(s);return `${d} ${MO[m-1]} ${y}`;},my=s=>{const [y,m]=L.day(s);return `${MO[m-1]} ${y}`;};
 const HALF=x=>String(x).replace(".5","½");
 const today=JSON.parse(fs.readFileSync(path.join(__dirname,folder,"people.json")))._today,T={};
 const DIR=[t("East, fire","East, fire"),t("South, earth","South, earth"),t("West, air","West, air"),t("North, water","North, water")];
 const at=c=>{const Q=L.pos(c);return s=>L.PL.filter(p=>Q[p].s===s).sort((a,b)=>Q[a].deg-Q[b].deg);};
 const nm=(c,p)=>P(p)+(L.pos(c)[p].retro?" (R)":"");
 // for every planet: who shares its direction group, who is next, opposite and behind
 T.nadi=c=>{const Q=L.pos(c);return [row([t("Planet","Planet")+"{13}","Sign{14}",t("Same direction","Same direction"),t("Next sign","Agla sign")+"{17}",t("Opposite","Saamne")+"{17}",t("Behind","Peeche")+"{16}"]),
  ...L.PL.map(p=>{const A=L.acts(c,p),g=k=>list(A.filter(o=>k.includes(o.k)).map(o=>P(o.x)));return row([`**${nm(c,p)}**`,L.SG[Q[p].s],g(["same","group"]),g(["next"]),g(["face"]),g(["behind"])]);})];};
 T.place=c=>{const Q=L.pos(c),q=c.planets;return [row([t("Planet","Planet")+"{20}","Sign",t("Degrees","Degrees"),t("Movement","Chaal")+"{22}"]),...q.map(p=>row([`**${P(p.name)}**`,p.sign,p.degree_in_sign,L.node(p.name)?t("always backward","hamesha ulti"):p.retrograde?t("retrograde","retrograde"):t("forward","seedhi")]))];};
 T.group=c=>{const A=at(c);return [row([t("Direction","Direction")+"{20}",t("Its signs","Iske signs")+"{34}",t("Planets in it, by sign","Iske planets, sign ke hisaab se")]),...[0,1,2,3].map(i=>{const ss=[i,i+4,i+8];const x=ss.filter(s=>A(s).length).map(s=>`${L.SG[s]}: ${list(A(s).map(p=>nm(c,p)))}`);return row([`**${DIR[i]}**`,ss.map(s=>L.SG[s]).join(", "),x.length?x.join(". ")+".":t("Empty","Khaali")]);})];};
 // the first planet that every planet meets when it moves forward
 T.meet=c=>[row([t("Planet","Planet")+"{22}",t("First planet ahead","Aage pehla planet"),t("How far","Kitni door")+"{34}"]),...L.PL.slice(0,7).map(p=>{const f=L.first(c,p);return row([`**${P(p)}**`,list(f.a.map(P)),f.n===2?t("in the next sign","agle sign mein"):t(`${f.n-1} signs ahead`,`${f.n-1} sign aage`)]);})];
 T.swap=c=>{const Q=L.pos(c),s=L.swaps(c);return [row([t("Exchange","Exchange")+"{34}",t("First place","Pehli jagah"),t("Second place","Doosri jagah")]),...(s.length?s.map(([a,b])=>row([`**${P(a)}${AND}${P(b)}**`,t(`${P(a)} is in ${L.SG[Q[a].s]}, and ${P(b)} is in ${L.SG[Q[b].s]}.`,`${P(a)} ${L.SG[Q[a].s]} mein hai, aur ${P(b)} ${L.SG[Q[b].s]} mein hai.`),t(`${P(a)} is also read in ${L.SG[Q[b].s]}, and ${P(b)} in ${L.SG[Q[a].s]}.`,`${P(a)} ko ${L.SG[Q[b].s]} mein bhi padhte hain, aur ${P(b)} ko ${L.SG[Q[a].s]} mein.`)])):[row([t("None","Koi nahi"),t("Every planet has one place.","Har planet ki ek hi jagah hai."),t("There is no second place.","Doosri jagah nahi hai.")])])];};
 // what a moving planet touches when it stands in sign s
 const touch=(c,s,skip)=>{const Q=L.pos(c);const g=n=>L.PL.filter(p=>L.count(Q[p].s,s)===n&&p!==skip).map(P);return {on:g(1),tri:[...g(5),...g(9)],face:g(7)};};
 T.round=c=>{const n=L.years(c,today),[y,m,d]=L.birth(c),MM=x=>`${d} ${MO[m-1]} ${x}`;return [row([t("Year of life","Umar ka saal")+"{13}",t("From this birthday","Is birthday se")+"{23}","Sign{15}",t("Planets in this sign","Is sign ke planets"),t("Planets in the same direction","Isi direction ke planets")]),
  ...[0,1,2,3].map(k=>{const s=L.round(c,n+1+k),x=touch(c,s);return row([n+1+k,MM(y+n+k),L.SG[s],list(x.on),list(x.tri)]);})];};
 // Saturn: one sign for two and a half years, Rahu: one sign backward for one and a half years, both from the birth sign
 T.slow=c=>{const n=L.years(c,today),Q=L.pos(c),f=(p,len,dir)=>{const k=Math.floor(n/len),r=[];for(const j of [k,k+1]){const s=L.mod(Q[p].s+dir*j,12),x=touch(c,s);r.push(row([`**${P(p)}**`,t(`age ${HALF(j*len)} to ${HALF((j+1)*len)}`,`umar ${HALF(j*len)} se ${HALF((j+1)*len)} saal`),L.SG[s],list(x.on),list(x.tri)]));}return r;};
  return [row([t("Planet","Planet")+"{12}",t("Age","Umar")+"{27}","Sign{15}",t("Planets in this sign","Is sign ke planets"),t("Same direction","Same direction")]),...f("Saturn",2.5,1),...f("Rahu",1.5,-1)];};
 // the real movement in the next years
 const walk=years=>c=>{const S=L.sky(),end=`${+today.slice(0,4)+years}${today.slice(4)}`,r=[];for(const p of ["Jupiter","Saturn","Rahu"])for(const [s,a,b] of S[p])if(b>today&&a<end){const x=touch(c,L.SG.indexOf(s));r.push(row([`**${P(p)}**`,s,`${dt(a)} ${t("to","se")} ${dt(b)}`,list(x.on),list(x.tri),list(x.face)]));}
  return [row(["Planet{11}","Sign{13}",t("Time","Time")+"{27}",t("Over","Upar"),t("Same direction","Same direction"),t("Opposite","Saamne")]),...r];};
 T.gochar=walk(3);T.near=walk(1);   // near: only the next year, for a consultation
 T.main=c=>[row([t("Mahadasha","Mahadasha")+"{30}",t("From","Kab se"),t("To","Kab tak")]),...c.mds.slice(0,-1).map((m,i)=>[m,c.mds[i+1][1]]).filter(([m,e])=>+e.slice(0,4)<=L.birth(c)[0]+96&&e>L.birth(c).map(x=>String(x).padStart(2,"0")).join("-")).map(([m,e])=>row([m[1]<=today&&e>today?`**${P(m[0])}**`:P(m[0]),+m[1].slice(0,4)<L.birth(c)[0]||m[1]<L.birth(c).map(x=>String(x).padStart(2,"0")).join("-")?t("birth","birth"):dt(m[1]),dt(e)]))];
 // how the lord of the antardasha stands to the lord of the mahadasha
 const KW={same:t("It is in the same sign.","Yeh usi sign mein hai."),group:t("It is in the same direction.","Yeh same direction mein hai."),next:t("It is in the next sign.","Yeh agle sign mein hai."),face:t("It is opposite.","Yeh saamne hai."),behind:t("It is behind.","Yeh peeche hai."),side:t("It is on the side, in sign 3 or 11.","Yeh side mein hai, sign 3 ya 11 mein.")};
 const rel=(c,x,ref)=>{if(x===ref)return t("It is the same planet.","Yeh wahi planet hai.");const Q=L.pos(c),n=L.count(Q[x].s,Q[ref].s);return KW[L.KIND(n,x)]||t("There is no contact.","Koi contact nahi hai.");};
 T.sub=c=>{const R=L.running(c,today);return [row([t("Antardasha","Antardasha")+"{26}",t("From","Kab se")+"{22}",t("To","Kab tak")+"{22}",t(`Seen from ${the(R.md)}, the lord of the mahadasha`,`Mahadasha ke lord ${P(R.md)} se dekhne par`)]),...R.S.slice(R.j,R.j+4).map((s,i)=>row([i?P(s[0]):`**${P(s[0])}**`,dt(s[1]),dt(s[2]),rel(c,s[0],R.md)]))];};
 T.allsub=c=>{const R=L.running(c,today);return [row([t("Antardasha","Antardasha")+"{26}",t("From","Kab se")+"{22}",t("To","Kab tak")+"{22}",t(`Seen from ${the(R.md)}, the lord of the mahadasha`,`Mahadasha ke lord ${P(R.md)} se dekhne par`)]),...R.S.map((s,i)=>row([i===R.j?`**${P(s[0])}**`:P(s[0]),dt(s[1]),dt(s[2]),rel(c,s[0],R.md)]))];};
 // the small part of the rising degree and of the Moon
 const dm=x=>{const m=x.match(/\d+/g).map(Number);return [m[0],m[1]];};
 T.part=c=>{const NM=Object.fromEntries(Object.entries(L.names()).map(([k,v])=>[v.n,k])),f=(w,sg,q)=>{const [d,m]=dm(q),s=L.SG.indexOf(sg),deg=d+m/60,tot=d*60+m,i=L.part(deg),n=L.nadiNo(s,deg);return row([`**${w}**`,`${sg}, ${t(`${d} degrees ${m} minutes`,`${d} degrees ${m} minutes`)}`,`${d} × 60 + ${m} = ${tot}`,`${tot} ÷ 12 = ${Math.floor(tot/12)} ${t("and a rest","aur kuch bacha")}`.replace(/ (and a rest|aur kuch bacha)$/,tot%12?"$&":""),i,s%3===0?`${n}`:s%3===1?`151 − ${i} = ${n}`:i+75>150?`${i} + 75 − 150 = ${n}`:`${i} + 75 = ${n}`]);};
  const m=c.planets.find(p=>p.name==="Moon");return [row([t("Point","Point")+"{14}",t("Place","Jagah")+"{25}",t("Minutes","Minutes")+"{20}",t("Divide by 12","12 se divide"),t("Part","Part")+"{8}",t("Number","Number")+"{20}"]),f(t("Rising degree","Lagna"),c.lagna.sign,c.lagna.degree_in_sign),f(P("Moon"),m.sign,m.degree_in_sign)];};
 // Mahadashas counted from birth with the nine names
 const NINE=["Janma","Sampat","Vipat","Kshema","Pratyak","Sadhaka","Vadha","Maitra","Parama Maitra"];
 T.count=c=>[row([t("Count","Ginti")+"{12}",t("Name of the count","Ginti ka naam")+"{26}",t("Mahadasha","Mahadasha"),t("From","Kab se")]),...c.mds.slice(0,8).map((m,i)=>row([i+1,NINE[i],m[1]<=today&&c.mds[i+1]&&c.mds[i+1][1]>today?`**${P(m[0])}**`:P(m[0]),i?dt(m[1]):t("birth","birth")]))];
 // fixed tables that need no chart
 T.sky=()=>{const S=L.sky(),r=[];for(const p of ["Jupiter","Saturn","Rahu"])for(const [s,a,b] of S[p])if(b>today&&a<"2032-01-01")r.push(row([`**${P(p)}**`,s,dt(a),dt(b)]));return [row(["Planet{20}","Sign",t("Enters","Andar aata hai"),t("Leaves","Bahar jaata hai")]),...r];};
 T.names=()=>{const N=L.names(),k=Object.keys(N).sort((a,b)=>N[a].n-N[b].n),g=n=>[n,n<=0?0:151-n,L.mod(n-76,150)+1],r=[];const col=[t("Name","Naam"),t("Movable","Movable")+"{11}","Fixed{10}","Dual{10}"];const h=Math.ceil(k.length/2);
  for(let i=0;i<h;i++)r.push(row([...[k[i],...g(N[k[i]].n)],...(k[i+h]?[k[i+h],...g(N[k[i+h]].n)]:["","","",""])]));return [row([...col,...col]),...r];};
 return {T,CH};};
module.exports=(lang,dir,folder=".")=>Object.assign(M=>{const {T,CH}=make(lang,folder),text=fs.readdirSync(dir).filter(f=>f.endsWith(".txt")).map(f=>fs.readFileSync(dir+"/"+f,"utf8")).join("\n"),D={};
 for(const [,k] of text.matchAll(/%data (\w+)/g)){const [,a,b]=k.match(/^([a-z]+)(?:_(\w+))?$/)||[];if(!T[a])continue;if(b&&!CH[b])throw Error("no chart for "+k);D[k]=()=>T[a](b&&CH[b]);}
 return D;},{one:(M,key,name)=>{const {T,CH}=make(lang,folder);return T[key](CH[name]);}});
