// Every table of the Jaimini course, printed with "%data NAME". The numbers come from jaimini.json, so a table can never disagree with a chart.
const J=JSON.parse(require("fs").readFileSync(__dirname+"/jaimini.json"));
const NINE="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split(" "),FWD=[0,1,2,6,7,8];
const looks=s=>s%3===0?[1,4,7,10].filter(x=>x!==(s+1)%12):s%3===1?[0,3,6,9].filter(x=>x!==(s+11)%12):[2,5,8,11].filter(x=>x!==s);
const EN={mon:"January February March April May June July August September October November December".split(" "),mode:["Movable","Fixed","Dual"],
 h:{planet:"Planet",sign:"Sign",deg:"Degrees gone in the sign",rank:"Place",kar:"Karaka",houseSign:"House and sign",nav:"Navamsha sign",kind:"Kind",looks:"Signs it looks at",house:"House",inside:"Planets inside",see:"Planets looking by sign",
  help:"Help comes from",block:"It is blocked from",res:"Result",lord:"Lord and its sign",count:"Count",first:"First answer",final:"Final Arudha",from:"House from the rising sign",period:"Period sign",dir:"Direction of the count",years:"Years",start:"Starts",end:"Ends",sub:"Sub-period sign",fromKL:"House from the Karakamsha",fromAL:"House from the Arudha Lagna",fromUL:"House from the Upapada",fromPS:"House from the period sign",pair:"Pair",planets:"Planets",link:"Link",kar8:"Karaka in the school of eight",shows:"What it shows",other:"House with the same topic",fixed:"Natural ruler with the same topic"},
 pairs:1,k8:"Atmakaraka Amatyakaraka Bhratrikaraka Matrikaraka Pitrikaraka Putrakaraka Gnatikaraka Darakaraka".split(" "),together:"They sit in one sign",seeeach:"They look at each other",angleof:"They are in angles from each other",trineof:"They are in trines from each other",nolink:"No link",
 none:"None",house:n=>`House ${n}`,fw:"Forward",bw:"Backward",works:"The help works",blocked:"The help is blocked",equal:"Equal number, so compare strength",nobody:"No planet helps",ok:"No correction",same:"It is the same house, so take house 10 from it",sev:"It is house 7 from it, so take house 4 from it",arname:n=>n===1?"1 (Arudha Lagna)":n===12?"12 (Upapada)":String(n),
 karaka:[["Atmakaraka","The self and the main lesson of life","1","Sun"],["Amatyakaraka","Work, advisers and how the person earns","10","Saturn"],["Bhratrikaraka","Brothers, sisters, teachers and courage","3","Mars"],["Matrikaraka","Mother, home and care","4","Moon"],["Putrakaraka","Children, students and creative work","5","Jupiter"],["Gnatikaraka","Relatives, rivals, loans and struggle","6","Mars"],["Darakaraka","Spouse and close partners","7","Venus"]]};
const HI={...EN,
 h:{planet:"Planet",sign:"Sign",deg:"Sign mein kitni degree chala",rank:"Number",kar:"Karaka",houseSign:"House aur sign",nav:"Navamsha sign",kind:"Type",looks:"Kin signs ko dekhta hai",house:"House",inside:"Andar kaun hai",see:"Sign se kaun dekh raha hai",
  help:"Help kahan se aati hai",block:"Kahan se rukti hai",res:"Result",lord:"Lord aur uska sign",count:"Ginti",first:"Pehla jawab",final:"Final Arudha",from:"Lagna se house",period:"Period ka sign",dir:"Ginti ki direction",years:"Saal",start:"Shuru",end:"Khatam",sub:"Sub-period ka sign",fromKL:"Karakamsha se house",fromAL:"Arudha Lagna se house",fromUL:"Upapada se house",fromPS:"Period ke sign se house",pair:"Jodi",planets:"Planets",link:"Link",kar8:"Aath karaka wale school mein",shows:"Kya dikhata hai",other:"Isi topic ka house",fixed:"Isi topic ka natural ruler"},
 together:"Dono ek hi sign mein hain",seeeach:"Dono ek doosre ko dekhte hain",angleof:"Dono ek doosre se angle house mein hain",trineof:"Dono ek doosre se trine house mein hain",nolink:"Koi link nahi",none:"Koi nahi",fw:"Aage",bw:"Peeche",works:"Help kaam karti hai",blocked:"Help ruk jaati hai",equal:"Dono barabar hain, isliye strength dekhiye",nobody:"Koi planet help nahi karta",
 karaka:[["Atmakaraka","Client khud aur life ka main lesson","1","Sun"],["Amatyakaraka","Kaam, advisers aur kamai ka tareeka","10","Saturn"],["Bhratrikaraka","Bhai-behen, teacher aur himmat","3","Mars"],["Matrikaraka","Mother, ghar aur care","4","Moon"],["Putrakaraka","Bachche, students aur creative kaam","5","Jupiter"],["Gnatikaraka","Rishtedaar, rivals, loan aur struggle","6","Mars"],["Darakaraka","Life partner aur close partners","7","Venus"]]};
module.exports=M=>{const X=M.P.Sun==="Sun"?EN:HI,h=X.h,R=M.R,P=M.P,D={},end=x=>{x=String(x);return !/^[+−\d]/.test(x)&&!/[.?!:]\**$/.test(x)&&x.split(/\s+/).filter(w=>/[A-Za-z]/.test(w)).length>3?x+".":x;},row=a=>M.row(a.map((x,i)=>i?end(x):x));
 const date=s=>{const [y,m,d]=s.split("-");return `${+d} ${X.mon[m-1]} ${y}`;},list=a=>a.map(p=>P[p]).join(", ")||X.none,hs=(s,from)=>(s-from+12)%12+1;
 const hd=a=>M.row(a);
 D.looks=()=>[hd([h.sign,h.kind,h.looks]),...R.map((r,i)=>row([`${i+1} ${r}`,X.mode[i%3],looks(i).map(x=>R[x]).join(", ")]))];
 D.karaka_names=()=>[hd([h.rank,h.kar,h.shows,h.other,h.fixed]),...X.karaka.map((k,i)=>row([i+1,k[0],k[1],k[2],P[k[3]]]))];
 for(const [n,j] of Object.entries(J)){
  const inD1=s=>NINE.filter(p=>j.so[p]===s),inD9=s=>NINE.filter(p=>j.nav[p]===s),see1=s=>NINE.filter(p=>looks(j.so[p]).includes(s)),see9=s=>NINE.filter(p=>looks(j.nav[p]).includes(s));
  const sg=(s)=>`${X.house(hs(s,j.rising))}, ${R[s]}`,rk=Object.fromEntries(j.karaka.map((k,i)=>[k[1],i+1]));
  D["degrees_"+n]=()=>[hd([h.planet,h.sign,h.deg,h.rank]),...NINE.slice(0,7).map(p=>row([P[p],R[j.so[p]],j.dms[p],rk[p]]))];
  D["karakas_"+n]=()=>[hd([h.kar,h.planet,h.deg,h.houseSign,h.nav]),...j.karaka.map(([k,p])=>row([k,P[p],j.dms[p],sg(j.so[p]),R[j.nav[p]]]))];
  const all=(from,inn,see,first)=>()=>[hd([first,h.sign,h.inside,h.see]),...[...Array(12).keys()].map(i=>{const s=(from+i)%12;return row([i+1,R[s],list(inn(s)),list(see(s))]);})];
  D["seen_"+n]=all(j.rising,inD1,see1,h.house);D["kl_"+n]=all(j.kl,inD9,see9,h.fromKL);D["al_"+n]=all(j.arudha[0].res,inD1,see1,h.fromAL);D["ul_"+n]=all(j.arudha[11].res,inD1,see1,h.fromUL);
  for(let k=0;k<12;k++)D[`from_${n}_${k+1}`]=all(k,inD1,see1,h.fromPS);
  for(let k=1;k<=12;k++)D[`argala_${n}_${k}`]=()=>{const at=z=>inD1((j.rising+k-1+z-1)%12),w=z=>X.house((k+z-2)%12+1);return [hd([h.help,h.inside,h.block,h.inside,h.res]),...[[2,12],[4,10],[11,3],[5,9]].map(([a,b])=>{const A=at(a),B=at(b);return row([w(a),list(A),w(b),list(B),!A.length?X.nobody:A.length>B.length?X.works:A.length<B.length?X.blocked:X.equal]);})];};
  const K=Object.fromEntries(j.karaka),pair=(a,b)=>{const p=K[a],q=K[b],s=j.so[p],t=j.so[q],d=(t-s+12)%12;return row([`${a}, ${b}`,`${P[p]}, ${P[q]}`,s===t?X.together:looks(s).includes(t)?X.seeeach:[3,6,9].includes(d)?X.angleof:[4,8].includes(d)?X.trineof:X.nolink]);};
  D["links_"+n]=()=>[hd([h.pair,h.planets,h.link]),...[["Atmakaraka","Amatyakaraka"],["Atmakaraka","Putrakaraka"],["Atmakaraka","Darakaraka"],["Amatyakaraka","Putrakaraka"],["Amatyakaraka","Darakaraka"],["Putrakaraka","Darakaraka"]].map(a=>pair(...a))];
  D["eight_"+n]=()=>[hd([h.rank,h.planet,h.deg,h.kar8]),...j.eight.map((p,i)=>row([i+1,P[p],p==="Rahu"?j.rahu8:j.dms[p],X.k8[i]]))];
  D["arudha_"+n]=()=>[hd([h.house,h.sign,h.lord,h.count,h.first,h.final,h.from]),...j.arudha.map(a=>row([X.arname(a.h),R[a.sign],`${P[a.lord]}, ${R[a.at]}`,a.n,R[a.first],`**${R[a.res]}**`,a.house]))];
  const c=j.chara.filter(r=>r.cycle===1);
  D["chara_"+n]=()=>[hd([h.period,h.house,h.lord,h.dir,h.years,h.start,h.end]),...c.map(r=>row([R[r.sign],r.house,`${P[r.lord]}, ${R[r.at]}`,r.fwd?X.fw:X.bw,r.years,date(r.start),date(r.end)]))];
  c.forEach((r,i)=>{D[`sub_${n}_${i+1}`]=()=>[hd([h.sub,h.house,h.start,h.end]),...r.sub.map(z=>row([R[z[0]],hs(z[0],j.rising),date(z[1]),date(z[2])]))];});
  D["stronger_"+n]=()=>[hd([h.period,h.house,h.years,h.start,h.end]),...j.narayana.rows.map(z=>row([R[z[0]],hs(z[0],j.rising),z[1],date(z[2]),date(z[3])]))];
 }
 return D;};
