// The one place for every fact that appears on more than one page. Chapters print it with "%data <name>", so two pages can never disagree.
const R="Mesh Vrishabh Mithun Kark Simha Kanya Tula Vrishchik Dhanu Makar Kumbh Meen".split(" ");
// grah: [ek shabd, karak, apni rashi, uchch, neech, din]
const GRAH={Surya:["Izzat","Pita, aatma, sarkari kaam",[5],1,7,"Ravivaar"],Chandra:["Mann","Maa, neend, bhavna",[4],2,8,"Somvaar"],Mangal:["Himmat","Bhai, zameen, urja",[1,8],10,4,"Mangalvaar"],
 Budh:["Buddhi","Padhai, baat, vyapaar",[3,6],6,12,"Budhvaar"],Guru:["Gyaan","Bachche, dhan, salah",[9,12],4,10,"Guruvaar"],Shukra:["Pyaar","Jeevansaathi, sukh, gaadi",[2,7],12,6,"Shukravaar"],
 Shani:["Mehnat","Naukri, der, seva",[10,11],7,1,"Shanivaar"],Rahu:["Bhookh","Videsh, nayi cheez, bhram"],Ketu:["Tyaag","Khoj, dhyan"]};
const TAT=["Aag","Mitti","Hawa","Paani"],CH=["Char","Sthir","Dvi-swabhav"],SW="Mangal Shukra Budh Chandra Surya Budh Shukra Mangal Guru Shani Shani Guru".split(" ");
const RASHI=["Sabse pehle kadam","Tikaoo sukh","Baat aur jodi","Ghar aur mamta","Manch aur maan","Sudhaar aur seva","Taraazu aur rishta","Gehrai aur raaz","Door ka nishana","Pahaad ki chadhai","Bheed aur vichaar","Samundar"];
// ghar: [naam, vishay, karak, group]
const GHAR=[["Main khud","Sharir, chehra, swabhav","Surya","Kendra aur trikon"],["Paisa aur parivar","Bachat, vaani, khana","Guru","Kisi mein nahi"],["Himmat aur bhai-behen","Haath ka hunar, chhoti yatra","Mangal","Upachay"],["Ghar aur maa","Sukh, zameen, gaadi","Chandra","Kendra"],["Bachche aur buddhi","Padhai, pyaar, rachna","Guru","Trikon"],["Mukabla aur seva","Rog, karz, dushman, naukri","Mangal","Dusthan aur upachay"],["Jeevansaathi","Shaadi, saajhedaari, grahak","Shukra","Kendra"],["Badlaav aur raaz","Sasural, khoj, achanak mod","Shani","Dusthan"],["Kismat aur dharm","Guru, pita, lambi yatra","Guru","Trikon"],["Kaam aur naam","Pad, izzat, zimmedari","Surya, Budh, Guru, Shani","Kendra aur upachay"],["Labh aur dost","Kamai, ichchha, bade bhai-behen","Guru","Upachay"],["Kharch aur mukti","Neend, videsh, tyaag","Shani","Dusthan"]];
// one colour per house group, everywhere
const COL=n=>[1,5,9].includes(n)?"g":[4,7,10].includes(n)?"b":[6,8,12].includes(n)?"r":"y";
// client ka sawaal: [mukhya ghar, saath mein, karak, zoom, chapter]
const SAWAAL=[["Sehat","1","6, 8","Surya, Chandra","D9",23],["Shaadi, rishta","7","2, 4, 8","Shukra, Guru","D9",24],["Pyaar","5","7","Shukra","D9",24],["Bachche","5","9, 2","Guru","D7",25],["Naukri","10","6, 11","Shani, Surya","D10",26],["Pad, promotion","10","11","Surya","D10",26],["Apna vyapaar","7","10, 11","Budh","D10",26],["Paisa, bachat","2","11, 9, 12","Guru","D9",27],["Karz","6","11, 2","Mangal, Shani","D9",27],["Sasural","8","7, 2","Shukra","D9",28],["Saas","10","8, 4","Chandra","D9",28],["Bhai-behen, himmat","3","11","Mangal","D9",28],["Court case","6","7, 1, 10","Mangal, Shani","D9",29],["Darr, bechaini","1","4, 12","Chandra","D9",30],["Makaan, zameen","4","11, 2","Mangal","D9",31],["Gaadi","4","11, 2","Shukra","D9",31],["Padhai, exam","5","4, 6, 11","Budh, Guru","D9",32],["Videsh","12","9, 7, 4","Rahu","D9",33]];
const row=a=>"| "+a.join(" | ")+" |";const rn=n=>n?`${R[n-1]} (${n})`:"";
const G=Object.entries(GRAH);
const DATA={
 grah:()=>[row(["Grah","Ek shabd","Apni rashi","Uchch","Neech"]),...G.map(([k,v])=>row(v[2]?[k,v[0],v[2].map(rn).join(", "),rn(v[3]),rn(v[4])]:[k,v[0],"Kitaabon mein mat-bhed","",""]))],
 grah_poora:()=>[row(["Grah","Karak","Apni rashi","Uchch","Neech","Din"]),...G.map(([k,v])=>row(v[2]?[k,`**${v[0]}**: ${v[1]}`,v[2].map(n=>R[n-1]).join(", "),R[v[3]-1],R[v[4]-1],v[5]]:[k,`**${v[0]}**: ${v[1]}`,"","","",""]))],
 uchch:()=>[row(["Grah","Uchch","Neech","Apni rashi"]),...G.filter(x=>x[1][2]).map(([k,v])=>row([k,rn(v[3]),rn(v[4]),v[2].map(rn).join(", ")]))],
 rashi:()=>[row(["No.","Rashi","Swami","Tatva","Chaal","Ek shabd"]),...R.map((r,i)=>row([i+1,r,SW[i],TAT[i%4],CH[i%3],RASHI[i]]))],
 ghar:()=>[row(["Ghar","Ek shabd","Kya dekhein","Karak","Group"]),...GHAR.map((g,i)=>row([i+1,...g]))],
 taakat:()=>[row(["Jaanch","Plus","Minus"]),row(["1. Rashi","Uchch, apni +2; dost +1","Neech −2; dushman −1"]),row(["2. Ghar","1, 2, 4, 5, 7, 9, 10, 11 mein +1; Surya, Mangal, Shani ko 3 aur 6 mein bhi","8, 12 mein −1; 6 mein Chandra, Budh, Guru, Shukra ko −1"]),row(["3. Surya se doori","Ast nahi: 0","Ast −1"]),row(["4. Saath, nazar","Guru, Shukra, badhta Chandra +1","Mangal, Shani; Rahu, Ketu saath −1"]),row(["Kul","+2 ya zyada **Mazboot**; 0, +1 **Beech ka**","−1 ya kam **Kamzor**"]),row(["Note: chaal, disha","Vakri. Disha: Budh, Guru 1; Chandra, Shukra 4; Shani 7; Surya, Mangal 10",""])],
 sawaal:()=>[row(["Client ka sawaal","Mukhya ghar","Saath mein","Karak"]),...SAWAAL.map(s=>row(s.slice(0,4)))],
 sawaal_poora:()=>[row(["Client ka sawaal","Mukhya ghar","Saath mein","Karak","Zoom","Chapter"]),...SAWAAL.map(s=>row(s))],
 karak:()=>[row(["Vishay","Karak"]),...[["Pita, aatma, izzat, pad","Surya"],["Mann, maa","Chandra"],["Bhai, zameen, himmat, mukadma","Mangal"],["Padhai, baat, vyapaar","Budh"],["Bachche, gyaan, paisa, salah","Guru"],["Shaadi, pyaar, gaadi","Shukra"],["Naukri, mehnat, der, seva","Shani"],["Videsh, nayi cheez","Rahu"],["Dhyan, khoj, tyaag","Ketu"]].map(row)]
};
// lagna: [madadgaar, parakhne wale, yogkarak, beech wali baat] from BPHS 34.19-44; the lagna swami is always shown apart
const LAG=[["Guru Surya","Shani Budh Shukra","Koi ek nahi"],["Shani Surya Budh","Guru Shukra Chandra","**Shani** (9 aur 10 ka swami)"],["Shukra","Mangal Guru Surya","Koi ek nahi"],["Mangal Guru Chandra","Shukra Budh","**Mangal** (5 aur 10 ka swami)"],["Mangal Guru Surya","Budh Shukra Shani","**Mangal** (4 aur 9 ka swami)"],["Budh Shukra","Mangal Guru Chandra","Budh aur Shukra saath"],["Shani Budh","Guru Surya Mangal","**Shani** (4 aur 5 ka swami); Chandra aur Budh saath bhi"],["Guru Chandra","Shukra Budh Shani","Surya aur Chandra saath"],["Mangal Surya","Shukra","Surya aur Budh saath"],["Shukra Budh","Mangal Guru Chandra","**Shukra** (5 aur 10 ka swami)"],["Shukra Shani","Guru Chandra Mangal","**Shukra** (4 aur 9 ka swami)"],["Mangal Chandra","Shani Shukra Surya Budh","Mangal aur Guru saath"]].map((x,i)=>({swami:SW[i],mad:x[0].split(" "),par:x[1].split(" "),yk:x[2]}));
const SAAT=Object.keys(GRAH).slice(0,7),gh=(li,g)=>[...Array(12).keys()].filter(h=>SW[(li+h)%12]===g).map(h=>h+1);
const kaam=(li,g)=>g===LAG[li].swami?(LAG[li].par.includes(g)?"Lagna swami, aap khud (mehnat ke saath)":"Lagna swami, aap khud"):LAG[li].mad.includes(g)?"Madadgaar":LAG[li].par.includes(g)?"Parakhne wala":"Beech ka";
const kinko=(li,t)=>SAAT.filter(g=>kaam(li,g)===t).join(", ")||"Koi nahi";
LAG.forEach((_,li)=>{DATA["lagna"+(li+1)]=()=>[row(["Grah","Kin gharon ka swami","Is lagna ke liye"]),...SAAT.map(g=>row([g,gh(li,g).join(", "),kaam(li,g)]))];});
DATA.lagna_sab=()=>[row(["Lagna","Lagna swami (aap khud)","Madadgaar","Parakhne wale","Beech ke"]),...LAG.map((x,li)=>row([`${li+1} ${R[li]}`,x.swami,kinko(li,"Madadgaar"),kinko(li,"Parakhne wala"),kinko(li,"Beech ka")]))];
DATA.yogkarak=()=>[row(["Lagna","Yogkarak"]),...LAG.map((x,li)=>row([`${li+1} ${R[li]}`,x.yk]))];
// quick guide versions: rashi as numbers, terms explained in place
const EN={Surya:"Sun",Chandra:"Moon",Mangal:"Mars",Budh:"Mercury",Guru:"Jupiter",Shukra:"Venus",Shani:"Saturn",Rahu:"Chandra ka upari chhaya bindu",Ketu:"Chandra ka neeche ka chhaya bindu"},ENR="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
DATA.grah_quick=()=>[row(["Grah","Ek shabd","Karak","Apni rashi","Uchch","Neech"]),...G.map(([k,v])=>row([`[[${k}|${EN[k]}]]`,v[0],v[1],v[2]?v[2].join(", "):"",v[3]||"",v[4]||""]))];
DATA.lagna_quick=()=>[row(["No.","Rashi","Swami","Madadgaar","Parakhne wale"]),...LAG.map((x,li)=>row([li+1,`[[${R[li]}|${ENR[li]}]]`,x.swami,kinko(li,"Madadgaar").replace((x.yk.match(/\*\*(\w+)\*\*/)||[])[1]||"~",m=>`**${m}**`),kinko(li,"Parakhne wala")]))];
DATA.ghar_quick=()=>[row(["Ghar","Ek shabd","Kya dekhein","Karak"]),...GHAR.map((g,i)=>row([i+1,...g.slice(0,3)]))];
// score card tables, computed by score.py
for(const [n,v] of Object.entries(JSON.parse(require("fs").readFileSync(__dirname+"/score.json"))))DATA["score_"+n]=()=>v.table.split("\n");
module.exports={LAG,kaam,SW,TAT,CH,R,GRAH,RASHI,GHAR,SAWAAL,COL,DATA};
