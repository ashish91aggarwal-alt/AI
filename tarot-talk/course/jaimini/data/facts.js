// Every table of the Jaimini course, printed with "%data NAME". The numbers come from jaimini.json, so a table can never disagree with a chart.
const read=dir=>JSON.parse(require("fs").readFileSync(dir+"/jaimini.json"));
const NINE="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split(" "),FWD=[0,1,2,6,7,8];
const looks=s=>s%3===0?[1,4,7,10].filter(x=>x!==(s+1)%12):s%3===1?[0,3,6,9].filter(x=>x!==(s+11)%12):[2,5,8,11].filter(x=>x!==s);
const EN={mon:"January February March April May June July August September October November December".split(" "),mode:["Movable","Fixed","Dual"],
 h:{planet:"Planet",sign:"Sign",deg:"Degrees gone in the sign",rank:"Place",kar:"Karaka",houseSign:"House and sign",nav:"Navamsha sign",kind:"Kind",looks:"Signs it looks at",house:"House",inside:"Planets inside",see:"Planets looking by sign",
  help:"Help comes from",block:"It is blocked from",res:"Result",lord:"Lord and its sign",count:"Count",first:"First answer",final:"Final Arudha",from:"House from the rising sign",period:"Period sign",dir:"Direction of the count",years:"Years",start:"Starts",end:"Ends",sub:"Sub-period sign",fromKL:"House from the Karakamsha",fromAL:"House from the Arudha Lagna",fromUL:"House from the Upapada",fromPS:"House from the period sign",pair:"Pair",planets:"Planets",link:"Link",kar8:"Karaka in the school of eight",shows:"What it shows",other:"House with the same topic",fixed:"Natural ruler with the same topic",five:"Lord of house 5",inbirth:"Birth chart",innav:"Navamsha",samep:"One planet",b0:"Together",b1:"By aspect",b2:"Angles",b3:"Trines",care:"Extra care",yescare:"**Yes**",nocare:"No"},
 pairs:1,k8:"Atmakaraka Amatyakaraka Bhratrikaraka Matrikaraka Pitrikaraka Putrakaraka Gnatikaraka Darakaraka".split(" "),together:"They sit in one sign",seeeach:"They look at each other",angleof:"They are in angles from each other",trineof:"They are in trines from each other",nolink:"No link",
 none:"None",house:n=>`House ${n}`,fw:"Forward",bw:"Backward",works:"The help works",blocked:"The help is blocked",equal:"Equal number, so compare strength",nobody:"No planet helps",ok:"No correction",same:"It is the same house, so take house 10 from it",sev:"It is house 7 from it, so take house 4 from it",arname:n=>n===1?"1 (Arudha Lagna)":n===12?"12 (Upapada)":String(n),
 karaka:[["Atmakaraka","The self and the main lesson of life","1","Sun"],["Amatyakaraka","Work, advisers and how the person earns","10","Saturn"],["Bhratrikaraka","Brothers, sisters, teachers and courage","3","Mars"],["Matrikaraka","Mother, home and care","4","Moon"],["Putrakaraka","Children, students and creative work","5","Jupiter"],["Gnatikaraka","Relatives, rivals, loans and struggle","6","Mars"],["Darakaraka","Spouse and close partners","7","Venus"]]};
const HI={...EN,
 h:{planet:"Planet",sign:"Sign",deg:"Sign mein kitni degree chala",rank:"Number",kar:"Karaka",houseSign:"House aur sign",nav:"Navamsha sign",kind:"Type",looks:"Kin signs ko dekhta hai",house:"House",inside:"Andar kaun hai",see:"Sign se kaun dekh raha hai",
  help:"Help kahan se aati hai",block:"Kahan se rukti hai",res:"Result",lord:"Lord aur uska sign",count:"Ginti",first:"Pehla answer",final:"Final Arudha",from:"Lagna se house",period:"Period ka sign",dir:"Ginti ki direction",years:"Saal",start:"Shuru",end:"Khatam",sub:"Sub-period ka sign",fromKL:"Karakamsha se house",fromAL:"Arudha Lagna se house",fromUL:"Upapada se house",fromPS:"Period ke sign se house",pair:"Jodi",planets:"Planets",link:"Link",kar8:"Aath karaka wale school mein",shows:"Kya dikhata hai",other:"Isi topic ka house",fixed:"Isi topic ka natural ruler",five:"House 5 ka lord",inbirth:"Birth chart",innav:"Navamsha",samep:"Ek hi planet",b0:"Saath mein",b1:"Nazar hai",b2:"Angle",b3:"Trine",care:"Extra dhyan",yescare:"**Haan**",nocare:"Nahi"},
 together:"Dono ek hi sign mein hain",seeeach:"Dono ek doosre ko dekhte hain",angleof:"Dono ek doosre se angle house mein hain",trineof:"Dono ek doosre se trine house mein hain",nolink:"Koi link nahi",none:"Koi nahi",fw:"Aage",bw:"Peeche",works:"Help kaam karti hai",blocked:"Help ruk jaati hai",equal:"Dono barabar hain, isliye strength dekhiye",nobody:"Koi planet help nahi karta",
 karaka:[["Atmakaraka","Client khud aur life ka main lesson","1","Sun"],["Amatyakaraka","Kaam, advisers aur kamai ka tareeka","10","Saturn"],["Bhratrikaraka","Bhai-behen, teacher aur himmat","3","Mars"],["Matrikaraka","Mother, ghar aur care","4","Moon"],["Putrakaraka","Bachche, students aur creative kaam","5","Jupiter"],["Gnatikaraka","Rishtedaar, rivals, loan aur struggle","6","Mars"],["Darakaraka","Life partner aur close partners","7","Venus"]]};
const make=(M,J)=>{const X=M.P.Sun==="Sun"?EN:HI,h=X.h,R=M.R,P=M.P,D={},end=x=>{x=String(x);return !/^[+−\d]/.test(x)&&!/[.?!:]\**$/.test(x)&&x.split(/\s+/).filter(w=>/[A-Za-z]/.test(w)).length>3?x+".":x;},row=a=>M.row(a.map((x,i)=>i?end(x):x));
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
  // the ten pairs of the raja yogas, with the lord of house 5, in the birth chart and in the Navamsha
  const five=M.SW[(j.rising+4)%12],who=x=>x==="five"?five:K[x],nm=x=>x==="five"?h.five:x,PAIRS=[["Atmakaraka","Amatyakaraka"],["Atmakaraka","Putrakaraka"],["Atmakaraka","five"],["Atmakaraka","Darakaraka"],["Amatyakaraka","Putrakaraka"],["Amatyakaraka","five"],["Amatyakaraka","Darakaraka"],["Putrakaraka","five"],["Putrakaraka","Darakaraka"],["five","Darakaraka"]];
  const bond=(m,p,q)=>{if(p===q)return h.samep;const s=m[p],t=m[q],d=(t-s+12)%12;return s===t?h.b0:looks(s).includes(t)?h.b1:[3,6,9].includes(d)?h.b2:[4,8].includes(d)?h.b3:X.nolink;};
  D["ten_"+n]=()=>[hd([h.pair,h.planets,h.inbirth,h.innav]),...PAIRS.map(([a,b])=>row([`${nm(a)}, ${b==="five"?nm(b)[0].toLowerCase()+nm(b).slice(1):nm(b)}`,`${P[who(a)]}, ${P[who(b)]}`,bond(j.so,who(a),who(b)),bond(j.nav,who(a),who(b))]))];
  // every karaka counted from a period sign, with the places 6, 8 and 12 marked
  for(let k=0;k<12;k++)D[`run_${n}_${k+1}`]=()=>[hd([h.kar,h.planet,h.fromPS,h.care]),...j.karaka.map(([a,p])=>{const z=hs(j.so[p],k);return row([a,P[p],z,[6,8,12].includes(z)?h.yescare:h.nocare]);})];
  D["eight_"+n]=()=>[hd([h.rank,h.planet,h.deg,h.kar8]),...j.eight.map((p,i)=>row([i+1,P[p],p==="Rahu"?j.rahu8:j.dms[p],X.k8[i]]))];
  D["arudha_"+n]=()=>[hd([h.house,h.sign,h.lord,h.count,h.first,h.final,h.from]),...j.arudha.map(a=>row([X.arname(a.h),R[a.sign],`${P[a.lord]}, ${R[a.at]}`,a.n,R[a.first],`**${R[a.res]}**`,a.house]))];
  const c=j.chara.filter(r=>r.cycle===1);
  D["chara_"+n]=()=>[hd([h.period,h.house,h.lord,h.dir,h.years,h.start]),...c.map(r=>row([R[r.sign],r.house,`${P[r.lord]}, ${R[r.at]}`,r.fwd?X.fw:X.bw,r.years,date(r.start)]))];
  c.forEach((r,i)=>{D[`sub_${n}_${i+1}`]=()=>[hd([h.sub,h.house,h.start,h.end]),...r.sub.map(z=>row([R[z[0]],hs(z[0],j.rising),date(z[1]),date(z[2])]))];});
  D["stronger_"+n]=()=>[hd([h.period,h.house,h.years,h.start,h.end]),...j.narayana.rows.map(z=>row([R[z[0]],hs(z[0],j.rising),z[1],date(z[2]),date(z[3])]))];
 }

 return D;};
// The tables of the complete consultations: making the chart, Vimshottari dasha, the clocks of today and the transits.
//   nine_NAME  moon_NAME  now_NAME  transit_NAME     (%make, %dashas and %gochar of the kit print the basic tables)
const T_EN={p:["Point","Degrees and sign","Part of nine","Navamsha sign","Karaka"],rise:"Rising sign",
 moon:["Step","Result"],m:["Place of the Moon","Nakshatra and its lord","Gone in this nakshatra","Years of the lord","Years left at birth"],of:(a,b)=>`${a} of 13°20'`,ym:(y,m)=>`${y} ${y===1?"year":"years"} and ${m} ${m===1?"month":"months"}`,
 
 now:["Clock","Running now","Until","House from the rising sign"],n:["Vimshottari main period","Vimshottari sub-period","Chara dasha period","Chara dasha sub-period"],
 tr:["Planet and sign","From","To","House from the rising sign","House from the Moon","Karakas it meets or looks at"],since:"Now",at:"meets",nobody:"None"};
const T_HI={p:["Point","Degree aur sign","Nau mein se part","Navamsha sign","Karaka"],rise:"Lagna",
 moon:["Step","Result"],m:["Chandra ki jagah","Nakshatra aur uska lord","Is nakshatra mein kitna chala","Lord ke saal","Birth par bache hue saal"],of:(a,b)=>`13°20' mein se ${a}`,ym:(y,m)=>`${y} saal aur ${m} mahine`,
 
 now:["Clock","Abhi kya chal raha hai","Kab tak","Lagna se house"],n:["Vimshottari main period","Vimshottari sub-period","Chara dasha period","Chara dasha sub-period"],
 tr:["Planet aur sign","Kab se","Kab tak","Lagna se house","Chandra se house","Kin karakas ke saath hai ya kinhe dekhta hai"],since:"Abhi","nobody":"Koi nahi"};
const NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(","),VORD="Ketu Venus Sun Moon Mars Rahu Jupiter Saturn Mercury".split(" "),VY={Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17};
const CONSULT=(M,dir)=>{const hi=M.P.Sun!=="Sun",X=hi?HI:EN,T=hi?T_HI:T_EN,R=M.R,P=M.P,D={},rd=f=>JSON.parse(require("fs").readFileSync(dir+"/"+f)),J=read(dir),C=rd("charts.json"),TR=Object.fromEntries(Object.entries(JSON.parse(require("fs").readFileSync(__dirname+"/../../kit/transits.json"))).map(([p,a])=>[p,a.map(([x,...z])=>[["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"].indexOf(x),...z])])),today=rd("people.json")._today;
 const date=s=>{const [y,m,d]=s.split("-");return `${+d} ${X.mon[m-1]} ${y}`;},sec=s=>{const [d,m,x]=s.match(/\d+/g).map(Number);return d*3600+m*60+x;},dm=x=>`${Math.floor(x/3600)}°${String(Math.floor(x%3600/60)).padStart(2,"0")}'`,row=a=>M.row(a);
 for(const [n,j] of Object.entries(J)){const c=C[n],h=s=>(s-j.rising+12)%12+1,K=Object.fromEntries(j.karaka.map(([k,p])=>[p,k])),part=x=>Math.floor(x/12000)+1;
  D["nine_"+n]=()=>[row(T.p),row([T.rise,`${c.lagna.degree_in_sign} ${R[j.rising]}`,part(sec(c.lagna.degree_in_sign)),R[j.navRising],T.nobody]),...NINE.map(p=>row([P[p],`${j.dms[p]} ${R[j.so[p]]}`,part(sec(j.dms[p])),R[j.nav[p]],K[p]||T.nobody]))];
  const lon=j.so.Moon*108000+sec(j.dms.Moon),i=Math.floor(lon/48000),gone=lon-i*48000,l=VORD[i%9],left=Math.round(VY[l]*12*(1-gone/48000));
  D["moon_"+n]=()=>[row(T.moon),...[[T.m[0],`${j.dms.Moon} ${R[j.so.Moon]}`],[T.m[1],`${NAK[i]}, ${P[l]}`],[T.m[2],T.of(dm(gone))],[T.m[3],VY[l]],[T.m[4],T.ym(Math.floor(left/12),left%12)]].map(row)];
  const q=j.chara.find(x=>x.start<=today&&today<x.end),z=q&&q.sub.find(x=>x[1]<=today&&today<x[2]);
  if(q)D["now_"+n]=()=>[row(T.now),row([T.n[0],P[c.md[0]],date(c.md[2]),X.house(h(j.so[c.md[0]]))]),row([T.n[1],P[c.ad[0][0]],date(c.ad[0][2]),X.house(h(j.so[c.ad[0][0]]))]),row([T.n[2],R[q.sign],date(q.end),X.house(q.house)]),row([T.n[3],R[z[0]],date(z[2]),X.house(h(z[0]))])];
  const hit=s=>j.karaka.filter(([k,p])=>j.so[p]===s||looks(s).includes(j.so[p])).map(([k,p])=>j.so[p]===s?`**${k}**`:k).join(", ")||T.nobody;
  D["transit_"+n]=()=>[row(T.tr),...["Jupiter","Saturn","Rahu"].flatMap(p=>TR[p].filter(a=>a[2]>today&&a[1]<"2028-03-01").map(a=>row([`${P[p]}, ${R[a[0]]}`,a[1]<=today?T.since:date(a[1]),date(a[2]),h(a[0]),(a[0]-j.so.Moon+12)%12+1,hit(a[0])])))];
 }
 return D;};
const CONDS=(M,dir)=>{const D={},J=read(dir),rd=f=>JSON.parse(require("fs").readFileSync(dir+"/"+f)),C=require("./conditions")(M.P.Sun==="Sun"?"en":"hi",{J,charts:rd("charts.json"),score:rd("score.json")});for(const k in J)for(const s in C.SETS)D[`weigh_${k}_${s}`]=()=>C.table(C.set(k,s));return D;};   // the worked weighings
module.exports=M=>({...make(M,read(__dirname)),...CONDS(M,__dirname),...CONSULT(M,__dirname)});
module.exports.from=dir=>M=>make(M,read(dir));   // the practice book has its own people in another folder
