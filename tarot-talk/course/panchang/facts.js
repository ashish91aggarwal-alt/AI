// Tables of the Panchang and Muhurta course, for both languages and all three books. Every date and time comes from data/calc.json or data/practice.json (gen.py).
//   module.exports = require("../facts")("en", "calc")
const fs=require("fs"),path=require("path");
const NK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",");
const YG="Vishkumbha,Priti,Ayushman,Saubhagya,Shobhana,Atiganda,Sukarma,Dhriti,Shula,Ganda,Vriddhi,Dhruva,Vyaghata,Harshana,Vajra,Siddhi,Vyatipata,Variyana,Parigha,Shiva,Siddha,Sadhya,Shubha,Shukla,Brahma,Indra,Vaidhriti".split(",");
const BADY=[1,6,9,10,13,15,17,19,27];
const TI="Pratipada,Dwitiya,Tritiya,Chaturthi,Panchami,Shashthi,Saptami,Ashtami,Navami,Dashami,Ekadashi,Dwadashi,Trayodashi,Chaturdashi".split(",");
const KR="Bava,Balava,Kaulava,Taitila,Gara,Vanija,Vishti".split(",");
const SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const WD="Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split(" "),PLN="Sun Moon Mars Mercury Jupiter Venus Saturn".split(" ");
const MO="Chaitra,Vaishakha,Jyeshtha,Ashadha,Shravana,Bhadrapada,Ashvina,Kartika,Margashirsha,Pausha,Magha,Phalguna".split(",");
const HIP={Sun:"Surya",Moon:"Chandra",Mars:"Mangal",Mercury:"Budh",Jupiter:"Guru",Venus:"Shukra",Saturn:"Shani",Rahu:"Rahu",Ketu:"Ketu"};
const TARA="Janma,Sampat,Vipat,Kshema,Pratyari,Sadhaka,Vadha,Maitra,Parama Maitra".split(",");
const ANA="Ananda,Kaladanda,Dhumra,Prajapati,Saumya,Dhwanksha,Dhwaja,Shrivatsa,Vajra,Mudgara,Chhatra,Mitra,Manasa,Padma,Lumbaka,Utpata,Mrityu,Kana,Siddhi,Shubha,Amrita,Musala,Gada,Matanga,Rakshasa,Chara,Sthira,Vardhamana".split(",");
const MUD="Raudra,Shveta,Maitra,Sarabhata,Savitra,Vairaja,Vishvavasu,Abhijit,Rohina,Bala,Vijaya,Nairrita,Varuna,Saumya,Bhaga".split(",");
const EM="January February March April May June July August September October November December".split(" ");
const T=n=>n===30?"Amavasya":n===15?"Purnima":TI[(n-1)%15];
const kar=n=>n===1?"Kimstughna":n<=57?KR[(n-2)%7]:["Shakuni","Chatushpada","Naga"][n-58];
module.exports=(lang,file="calc")=>{const hi=lang==="hi",t=(e,h)=>hi?h:e,pn=p=>hi?HIP[p]:p,D=JSON.parse(fs.readFileSync(path.join(__dirname,"data",file+".json"),"utf8"));
 const clock=s=>s.endsWith("+")?`${s.slice(0,5)} ${t("after midnight",file==="calc"?"raat 12 ke baad":"raat mein")}`:s,span=(a,b)=>`${clock(a)} ${t("to","se")} ${clock(b)}`;
 const half=n=>n<=15?t("bright half","bright half"):t("dark half","dark half");
 const Tn=n=>n===15||n===30?T(n):`${half(n)} ${(n-1)%15+1}, ${T(n)}`;
 const date=iso=>{const [y,m,d]=iso.split("-").map(Number);return `${d} ${EM[m-1]} ${y}`;},dm=iso=>{const [y,m,d]=iso.split("-").map(Number);return `${d} ${EM[m-1]}`;};
 const wdOf=iso=>WD[new Date(iso+"T12:00:00Z").getUTCDay()];
 const row=a=>"| "+a.join(" | ")+" |";
 const F={};
 for(const [k,d] of Object.entries(D.days||{})){
  const rows=(n,k2,f)=>d.seg[k2].map((x,i)=>row([i?"":n,f(x[0]),i===d.seg[k2].length-1?t("next day","agle din"):clock(x[2])]));
  F["day_"+k]=()=>[row([`${WD[d.wd]}, ${date(d.iso)}, ${d.place}`,`sunrise ${d.sunrise}, sunset ${d.sunset}`,t("Ends at","Kab tak")]),...rows("Tithi","tithi",Tn),...rows("Karana","karana",kar),...rows("Nakshatra","nakshatra",n=>NK[n-1]),...rows("Yoga","yoga",n=>YG[n-1]),...rows("Moon sign","sign",n=>SG[n-1]),row(["Lunar month",MO[d.month-1],""])];
  const abh=d.muh[7],br=k2=>k2;
  F["hours_"+k]=()=>[row([t("Period","Time ka hissa"),t("From","Kab se"),t("To","Kab tak")]),row(["Rahu Kaal",...d.rahu]),row(["Yamaganda",...d.yama]),row(["Gulika",...d.gulika]),row(["Abhijit",...abh])];
  F["chog_"+k]=()=>{const a=d.chog.filter(x=>x[0]==="day"),b=d.chog.filter(x=>x[0]==="night");return [row([t("Day part","Din ka part"),t("Time","Time"),t("Night part","Raat ka part"),t("Time","Time")]),...a.map((x,i)=>row([x[1],`${x[2]} ${t("to","se")} ${x[3]}`,b[i][1],span(b[i][2],b[i][3])]))];};
  F["hora_"+k]=()=>[row([t("Hour","Hora"),t("Lord","Lord"),t("Time","Time"),t("Hour","Hora"),t("Lord","Lord"),t("Time","Time")]),...d.hora.slice(0,12).map((x,i)=>{const y=d.hora[i+12];return row([i+1,pn(x[0]),`${x[1]} ${t("to","se")} ${x[2]}`,i+13,pn(y[0]),span(y[1],y[2])]);})];
  F["lagna_"+k]=()=>[row([t("Rising sign","Rising sign"),t("Time","Time"),t("Rising sign","Rising sign"),t("Time","Time")]),...(()=>{const L=d.lagna,n=Math.ceil(L.length/2);return [...Array(n).keys()].map(i=>row([L[i],L[i+n]].flatMap(x=>x?[SG[x[0]-1],span(x[1],x[2])]:["",""])));})()];
  F["deg_"+k]=()=>[row([t("At sunrise","Sunrise par"),pn("Sun"),pn("Moon")]),row([dm(d.iso),d.sun,d.moon]),row([t("next day","agla din"),d.sun2,d.moon2]),row([t("movement in the day","din ki movement"),((d.sun2-d.sun+360)%360).toFixed(2),((d.moon2-d.moon+360)%360).toFixed(2)])];
  F["muh_"+k]=()=>[row([t("Number","Number"),t("Name","Naam"),t("Day","Din"),t("Night","Raat")]),...d.muh.map((x,i)=>row([i+1,MUD[i],`${x[0]} ${t("to","se")} ${x[1]}`,span(...d.muhn[i])]))];
 }
 // fixed tables
 const LORD_T=["Agni","Brahma","Gauri","Ganesha","Naga","Kartikeya",hi?"Surya":"Sun","Shiva","Durga","Yama","Vishnu","Hari","Kama","Shankar",hi?"Chandra":"Moon"];
 const GR=["Nanda","Bhadra","Jaya","Rikta","Purna"];
 F.tithinames=()=>[row([t("Number","Number"),"Tithi",t("Group","Group"),t("Deity","Deity")]),...LORD_T.map((g,i)=>row([i+1,i===14?"Purnima, Amavasya":TI[i],GR[i%5],i===14?t("Moon, ancestors","Chandra, ancestors"):g]))];
 F.yogas=()=>[row(["1 "+t("to","se")+" 9","10 "+t("to","se")+" 18","19 "+t("to","se")+" 27"]),...[...Array(9).keys()].map(i=>row([i+1,i+10,i+19].map(n=>`${n} ${BADY.includes(n)?`**${YG[n-1]}**`:YG[n-1]}`)))];
 const cls=[["Dhruva",t("fixed","fixed"),[4,12,21,26]],["Chara",t("movable","movable"),[7,15,22,23,24]],["Kshipra",t("light","light"),[1,8,13]],["Mridu",t("soft","soft"),[5,14,17,27]],["Mishra",t("mixed","mixed"),[3,16]],["Ugra",t("fierce","fierce"),[2,10,11,20,25]],["Tikshna",t("sharp","sharp"),[6,9,18,19]]];
 F.classes=()=>[row([t("Class","Class")+"{12}",t("In simple words","Simple shabdon mein")+"{15}","Nakshatras"]),...cls.map(c=>row([c[0],c[1],c[2].map(n=>NK[n-1]).join(", ")]))];
 const MUKH=[[t("upward","upward"),[4,6,8,12,21,22,23,24,26]],[t("sideways","sideways"),[1,5,7,13,14,15,17,18,27]],[t("downward","downward"),[2,3,9,10,11,16,19,20,25]]];
 F.faces=()=>[row([t("Face","Face")+"{14}","Nakshatras"]),...MUKH.map(c=>row([c[0],c[1].map(n=>NK[n-1]).join(", ")]))];
 F.naknums=()=>[row(["1 "+t("to","se")+" 9","10 "+t("to","se")+" 18","19 "+t("to","se")+" 27"]),...[...Array(9).keys()].map(i=>row([i+1,i+10,i+19].map(n=>`${n} ${NK[n-1]}`)))];
 const EV=[[t("Wedding","Wedding"),[4,5,10,12,13,15,17,19,21,26,27],[]],[t("Home","Ghar"),[4,5,12,14,17,21,26,27],[7,8,13,22,24]],[t("Travel","Travel"),[1,5,7,8,13,17,22,23,27],[4,12,14,19,21,24]],
  [t("Shop","Dukaan"),[1,4,5,8,12,13,14,17,21,26,27],[]],["Job",[1,4,8,12,13,21,22,26,27],[5,7,17]],[t("Study","Study"),[5,6,7,8,13,14,15,22,23,24],[1,4,12,21,26,27]],[t("Land","Zameen"),[1,4,5,7,8,12,13,15,17,21,22,23,24,26],[]],
  ["Vehicle",[1,4,5,7,12,13,14,15,17,21,22,26,27],[]],[t("Care","Care"),[1,4,5,7,8,12,13,14,15,17,21,22,23,24,26,27],[]]];
 F.eventstar=()=>[row(["Nakshatra{24}",...EV.map(e=>e[0]+"{8}")]),...NK.map((n,i)=>row([(i+1)+" "+n,...EV.map(e=>e[1].includes(i+1)?"**"+t("yes","haan")+"**":e[2].includes(i+1)?"fair":"")]))];
 const dg=x=>SG[Math.floor(x/30+1e-9)%12]+" "+Math.floor(x%30+1e-9)+"°"+String(Math.round((x%30%1)*60)%60).padStart(2,"0")+"′";
 F.stardeg=()=>[row([t("Nakshatra","Nakshatra{34}"),t("Begins at","Shuru{26}"),t("Ends at","Khatam{26}"),t("End in degrees","Degrees")]),...NK.map((n,i)=>row([(i+1)+" "+n,dg(i*40/3),dg((i+1)*40/3),((i+1)*40/3).toFixed(2)]))];
 F.nakclass=()=>[row([t("Number","Number"),"Nakshatra",t("Class","Class"),t("Face","Face")]),...NK.map((n,i)=>row([i+1,n,cls.find(c=>c[2].includes(i+1))[0],MUKH.find(c=>c[1].includes(i+1))[0]]))];
 const RK=[8,2,7,5,6,4,3],YA=[5,4,3,2,1,7,6],GU=[7,6,5,4,3,2,1];
 F.parts8=()=>[row([t("Weekday","Weekday"),"Rahu Kaal","Yamaganda","Gulika"]),...WD.map((w,i)=>row([w,RK[i],YA[i],GU[i]]))];
 const CH=["Udveg","Char","Labh","Amrit","Kaal","Shubh","Rog"],DS=[0,3,6,2,5,1,4],NS=[["Shubh","Amrit","Char","Rog","Kaal","Labh","Udveg"]];const nseq=NS[0],nst={0:"Shubh",1:"Char",2:"Kaal",3:"Udveg",4:"Amrit",5:"Rog",6:"Labh"};
 F.chogday=()=>[row([t("Weekday","Weekday"),"1","2","3","4","5","6","7","8"]),...WD.map((w,i)=>row([w,...[...Array(8).keys()].map(k=>CH[(DS[i]+k)%7])]))];
 F.chognight=()=>[row([t("Night of","Raat"),"1","2","3","4","5","6","7","8"]),...WD.map((w,i)=>row([w,...[...Array(8).keys()].map(k=>nseq[(nseq.indexOf(nst[i])+k)%7])]))];
 const HO=["Sun","Venus","Mercury","Moon","Saturn","Jupiter","Mars"],DL=["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn"];
 F.horaday=()=>[row([t("Weekday{16}","Weekday{16}"),...[1,2,3,4,5,6,7].map(String)]),...WD.map((w,i)=>row([w,...[...Array(7).keys()].map(k=>pn(HO[(HO.indexOf(DL[i])+k)%7]))]))];
 F.taras=()=>[row([t("Count","Ginti"),"Tara",t("Stars","Stars"),t("For work","Kaam ke liye")]),...TARA.map((n,i)=>row([i+1,n,`${i+1}, ${i+10}, ${i+19}`,[0,2,4,6].includes(i)?t("avoid","avoid"):t("good","good")]))];
 F.karanahalves=()=>[row(["Tithi",t("First half","Pehla half"),t("Second half","Doosra half"),"Tithi",t("First half","Pehla half"),t("Second half","Doosra half")]),...[...Array(15).keys()].map(i=>row([Tn(i+1).replace(/, .*/,""),kar(2*i+1),kar(2*i+2),Tn(i+16).replace(/, .*/,""),kar(2*i+31),kar(2*i+32)].map(x=>x==="Vishti"?"**Vishti**":x)))];
 F.anandadi=()=>[row([t("Weekday","Weekday"),t("Count starts at","Ginti yahan se")]),...["Ashwini","Mrigashira","Ashlesha","Hasta","Anuradha","Uttara Ashadha","Shatabhisha"].map((n,i)=>row([WD[i],n]))];
 F.ananames=()=>[row(["1 "+t("to","se")+" 7","8 "+t("to","se")+" 14","15 "+t("to","se")+" 21","22 "+t("to","se")+" 28"]),...[...Array(7).keys()].map(i=>row([i,i+7,i+14,i+21].map(n=>`${n+1} ${[1,2,8,9,14,15,16,17,22,24].includes(n)?`**${ANA[n]}**`:ANA[n]}`)))];
 const GH=[1,5,9,2,6,10,3,7,4,8,11,12],GT=[[1,6,11],[5,10,15],[2,7,12],[2,7,12],[3,8,13],[5,10,15],[4,9,14],[1,6,11],[3,8,13],[4,9,14],[3,8,13],[5,10,15]],GW=[0,6,1,3,6,6,4,5,5,2,4,5],GN=["Magha","Hasta","Swati","Anuradha","Mula","Shravana","Shatabhisha","Revati","Bharani","Rohini","Ardra","Ashlesha"];
 F.ghata=()=>[row([t("Birth Moon sign","Birth Moon sign"),t("Moon sign of the day","Din ka Moon sign"),"Tithis",t("Weekday","Weekday"),"Nakshatra"]),...SG.map((s,i)=>row([s,SG[(i+GH[i]-1)%12],GT[i].join(", "),WD[GW[i]],GN[i]]))];

 // weekday with star (Kalaprakasika 35) and weekday with tithi (Kalaprakasika 35)
 const U=[12,21,26],PU=[11,20,25],WS=[
  {Siddha:[...U,13,27,22,19],middling:[4,5,24,15,14,7,2,6,9,3,23,...PU],Nasa:[1,10,16,17,18]},
  {Amrita:[4,5,15,22,7],Shobhana:[1,2,3,6,8,9,10,11,25,23,24,13,27,17,18,19],Nasa:[...U,16,14,20]},
  {Siddha:[1,12,26,27],Amrita:[7,8,9,10,11,5,13,14,15],middling:[18,19,20,4,22,2,3],Nasa:[23,24,25,6,21,16]},
  {Siddha:[17,3,12,21,...PU],Amrita:[6,7,8,9,10,13,14,15,16,22],Shubha:[4,24,18,26],Nasa:[23,19,2,27,1]},
  {Amrita:[1,7,8,10,15],Shubha:[2,9,16,17,18,19,20,21,22,23],middling:[13,14,25,26],Dagdha:[3,4,5,6,12,24]},
  {Amrita:[1,2,11,27],Siddha:[17,12,13,14,15,20,21,22,23,24,25,26],Sri:[5,6,7,3],Nasa:[4,8,9,10,16,18]},
  {Amrita:[3,4,24,15],Shubha:[1,2,5,6,8,10,16,17,18,19,12,23,22,25,26],Mrityu:[7,9,11,13,14,20,21,27]}];
 const ws=(w,n)=>{const k=Object.keys(WS[w]).find(k=>WS[w][k].includes(n));return k||"";},SH=WD.map(w=>w.slice(0,w==="Thursday"||w==="Tuesday"?w.length:w.length));
 F.weekstar=()=>[row(["Star{15}",...SH]),...NK.map((n,i)=>row([n,...WD.map((_,w)=>{const x=ws(w,i+1);return ["Nasa","Dagdha","Mrityu"].includes(x)?`**${x}**`:x;})]))];
 const SI=[null,null,2,1,4,0,3],DG=[[12,15],[11],[5],[2],[6],[8],[9]],VI=[[],[6],[2],[7],[8],[9],[]];
 F.weektithi=()=>[row(["Tithi{10}",...WD]),...[...Array(15).keys()].map(i=>row([i+1,...WD.map((_,w)=>[SI[w]===i%5?"Siddha":"",DG[w].includes(i+1)?"**Dagdha**":"",VI[w].includes(i+1)?"**Visha**":""].filter(Boolean).join(", "))]))];
 F.anaall=()=>[row(["Star{15}",...WD]),...NK.map((n,i)=>row([n,...WD.map((_,w)=>{const a=((i<=20?i:i+1)-[0,4,8,12,16,20,24][w]+28)%28;return [1,2,8,9,14,15,16,17,22,24].includes(a)?`**${ANA[a]}**`:ANA[a];})]))];
 // year tables
 if(D.festivals){
  F.sankranti=()=>[row([t("Sun enters","Surya kis sign mein jaata hai"),t("Date","Date"),t("Time","Time")]),...D.sankranti.map(x=>row([SG[x[0]-1],dm(x[1].slice(0,10)),x[1].slice(11)]))];
  F.festivals=()=>[row([t("Date in 2027","2027 mein date"),t("Weekday","Weekday"),t("Festival","Festival")]),...D.festivals.map(x=>row([dm(x[0]),wdOf(x[0]),x[1].replace(/ and /g,", ").replace(" in the north"," (north)").replace(" in the west"," (west)")]))];
  const m2=["Papmochani,Kamada","Varuthini,Mohini","Apara,Nirjala","Yogini,Devshayani","Kamika,Putrada","Aja,Parivartini","Indira,Papankusha","Rama,Dev Uthani","Utpanna,Mokshada","Saphala,Pausha Putrada","Shattila,Jaya","Vijaya,Amalaki"].map(x=>x.split(","));
  F.ekadashis=()=>{const a=D.vrat.filter(x=>x[1]==="Ekadashi").map(x=>[dm(x[0]),x[2]===11?m2[x[3]-1][1]:m2[x[3]%12][0]]),n=Math.ceil(a.length/2);return [row([t("Date","Date"),"Ekadashi",t("Date","Date"),"Ekadashi"]),...[...Array(n).keys()].map(i=>row([...a[i],...(a[i+n]||["",""])]))];};
  F.moons=()=>{const P=D.vrat.filter(x=>x[1]==="Purnima"),A=D.vrat.filter(x=>x[1]==="Amavasya"),n=Math.max(P.length,A.length);return [row(["Purnima",t("Weekday","Weekday"),"Amavasya",t("Weekday","Weekday")]),...[...Array(n).keys()].map(i=>row([P[i],A[i]].flatMap(x=>x?[dm(x[0]),wdOf(x[0])]:["",""])))];};
  F.months=()=>[row([t("Lunar month","Lunar month"),t("Season","Season"),t("In 2027 the bright half begins","2027 mein bright half ki shuruaat")]),...MO.map((m,i)=>{const x=D.sunrise.findIndex((s,j)=>s[4]===i+1&&s[1]<=2&&(j===0||D.sunrise[j-1][4]!==i+1));return row([m,t(["spring","summer","rainy season","autumn","early winter","late winter"],["spring","summer","rainy season","autumn","early winter","late winter"])[Math.floor(i/2)],x<0?"":dm(D.sunrise[x][0])]);})];
 }
 if(D.births){const w=JSON.parse(fs.readFileSync(path.join(__dirname,"data/names.json"),"utf8"));
  F.births=()=>[row([t("Person","Person"),t("Weekday","Weekday"),"Tithi","Nakshatra","Yoga","Karana"]),...Object.entries(D.births).filter(([k])=>w[k]).map(([k,b])=>row([w[k],WD[b.wd],Tn(b.tithi).replace(/, .*/,""),NK[b.nakshatra-1],YG[b.yoga-1],kar(b.karana)]))];
  for(const [k,b] of Object.entries(D.births))F["birth_"+k]=()=>[row([t("Part","Hissa")+"{22}",`${date(b.date)}, ${b.time}, ${b.place}`]),row([t("Weekday","Weekday"),b.before?t(`It is ${WD[b.wd]}, because the birth is before sunrise.`,`${WD[b.wd]} hai, kyunki birth sunrise se pehle hai.`):WD[b.wd]]),row(["Tithi",Tn(b.tithi)]),row(["Nakshatra",NK[b.nakshatra-1]]),row(["Yoga",YG[b.yoga-1]]),row(["Karana",kar(b.karana)]),row([t("Month and season","Month aur season"),`${MO[b.month-1]}, ${["spring","summer","rainy season","autumn","early winter","late winter"][Math.floor((b.month-1)/2)]}`])];}
 const out=()=>F;out.D=D;out.N={ws,WS,SI,DG,VI,NK,YG,TI,KR,SG,WD,MO,HIP,TARA,ANA,MUD,BADY,T,kar,Tn,date,dm,clock,span,CH,DS,nseq,nst,HO,DL,RK,YA,GU,cls,MUKH,EV,GH,GT,GW,GN,LORD_T,GR,ANAS:[0,4,8,12,16,20,24]};return out;};
