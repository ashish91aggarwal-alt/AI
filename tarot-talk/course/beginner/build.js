const fs=require("fs"),path=require("path"),{chromium}=require("playwright");
const D=require("./draw"),C=require("./content"),X=require("./example.json");
const fdir=path.join(__dirname,"node_modules/@fontsource");
const face=(fam,pkg,w,sub="latin",st="normal")=>`@font-face{font-family:"${fam}";font-weight:${w};font-style:${st};src:url(data:font/woff2;base64,${fs.readFileSync(`${fdir}/${pkg}/files/${pkg}-${sub}-${w}-${st}.woff2`).toString("base64")})}`;
const fonts=[face("Cinzel","cinzel",600),face("Cinzel","cinzel",700),...[400,500,600,700].map(w=>face("Poppins","poppins",w)),...[400,600,700,800].map(w=>face("Sora","sora",w)),face("Noto Sans Symbols","noto-sans-symbols",500,"symbols")].join("\n");
const css=fs.readFileSync(path.join(__dirname,"style.css"),"utf8");
const TOTAL=C.FRONT+C.PARTS.flatMap(p=>p.ch).reduce((a,c)=>a+ +c[1],0);
const col=n=>C.PARTS[n-1].color;

let pn=0;
function page({part=0,id="",cls="",run="",body}){pn++;
  const tabs=part?`<div class="tabs">${C.PARTS.map(p=>`<i style="background:${p.color}" class="${p.n===part?"on":""}">${p.n}</i>`).join("")}</div>`:"";
  return `<section class="page ${cls}" ${id?`id="${id}"`:""} style="--pc:${part?col(part):"#7A1F2B"}">${tabs}<div class="in">${body}</div><footer><span>Tarot Talk By Sakshi</span><span>${run}</span><b>${pn}</b></footer></section>`;}
const box=(k,t,b,src="")=>`<div class="box ${k}"><h4>${t}</h4><p>${b}</p>${src?`<cite>${src}</cite>`:""}</div>`;
const head=(kick,title,lead="")=>`<header><div class="kick">${kick}</div><h1>${title}</h1>${lead?`<p class="lead">${lead}</p>`:""}</header>`;

const pages=[];
// 1 cover
pages.push(page({cls:"cover",body:`<div class="brand">Tarot Talk By Sakshi</div>
 <div class="wheel">${D.wheel(235,{gold:"#d9b45a",pale:"#f6e7bf"})}<div class="hub">${D.kundli(150,{line:"#d9b45a",bg:"#4a1019",sw:1.6})}</div></div>
 <h1>Jyotish Course</h1><h2>Zero se consultation tak</h2>
 <p>Naye student ke liye poora course, aur consultation ke samay ki quick guide</p><div class="stamp">10-page sample</div>`}));
// 2 contents
let cn=0;
pages.push(page({id:"contents",cls:"toc",run:"Contents",body:head("Poora course",`Contents`,`${C.PARTS.flatMap(p=>p.ch).length} chapters, lagbhag ${TOTAL} pages. Har chapter ke aage uske pages ki ginti hai. <b class="lk">Rangeen naam</b> is sample mein khulte hain.`)+
 `<div class="cols"><div class="front">Shuruaati pages: <b>${C.FRONT}</b></div>${C.PARTS.map(p=>`<div class="tp" style="--pc:${p.color}"><h3><i>${p.n}</i><span>${p.name}<small>${p.sub}</small></span><b>${p.ch.reduce((a,c)=>a+ +c[1],0)}</b></h3>${p.ch.map(c=>{cn++;const t=`<span><em>${cn}</em>${c[0]}</span>`;return `<div class="tr">${c[2]?`<a href="#${c[2]}">${t}</a>`:t}<b>${c[1]}</b></div>`}).join("")}</div>`).join("")}</div>`}));
// 3 how to use
pages.push(page({cls:"use",run:"Book ka istemal",body:head("Shuru karne se pehle","Is book ko kaise padhein","Pehle poora chapter padhiye. Baad mein sirf uska quick guide page kholiye.")+
 `<h2>Paanch box, har page par ek hi matlab</h2><div class="boxes">
 ${box("rule","Rule","Seedha niyam: “Agar yeh dikhe, to yeh sanket hai.” Neeche kitab ka naam likha hota hai.","Udaharan: BPHS 21.3")}
 ${box("example","Example","Niyam ko ek kalpanik (made-up) kundli par lagakar dikhata hai.")}
 ${box("caution","Caution","Yahan ruk jaiye. Yeh box galti, darr ya nuksaan se bachata hai.")}
 ${box("remedy","Remedy","Safe aur sasta upay, aur woh is grah ke liye kyun chuna gaya.")}
 ${box("remember","Remember","Ek line jo exam aur consultation dono mein kaam aayegi.")}</div>
 <h2>Is sample ke zaroori shabd</h2><dl class="wd">${C.WORDS.map(w=>`<div><dt>${w[0]}</dt><dd>${w[1]}</dd></div>`).join("")}</dl>
 <div class="truth"><h3>Jyotish guarantee nahi hai</h3><p>Jyotish ek paramparik vishwas (traditional belief system) hai. Client se “sanket hai” kahiye, “pakka hoga” nahi. Hamare apne test mein dasha aur gochar ke niyam lagbhag 10,000 asli ghatnaon par tukke se behtar nahi nikle. Isliye pakki tareekh kabhi mat dijiye.</p></div>`}));
// 4-5 Shani, style A
const S=C.SHANI, A={line:"#A8801A",bg:"#fffdf7",arrow:"#7A1F2B",disc:"#22379a",label:"#7A1F2B",f1:"#dfe4f6",f2:"#f7e6c4"};
const strip=S.dignity.map(d=>`<div class="dg ${d[3]}"><h4>${d[0]}</h4><strong>${d[1]}</strong><p>${d[2]}</p></div>`).join("");
const ul=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join("")}</ul>`;
const orb=(id,a,b)=>`<svg class="orb" viewBox="0 0 200 130" width="200" height="130"><defs><radialGradient id="g${id}" cx=".35" cy=".3"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient></defs><g transform="rotate(-14 100 65)"><ellipse cx="100" cy="65" rx="90" ry="22" fill="none" stroke="#d9b45a" stroke-width="7"/><ellipse cx="100" cy="65" rx="74" ry="16" fill="none" stroke="#d9b45a" stroke-width="2.5"/><circle cx="100" cy="65" r="43" fill="url(#g${id})"/><path d="M10 65A90 22 0 0 0 190 65" fill="none" stroke="#e8c97a" stroke-width="7"/><path d="M26 65A74 16 0 0 0 174 65" fill="none" stroke="#e8c97a" stroke-width="2.5"/></g></svg>`;
pages.push(page({part:1,id:"grah",cls:"shani1",run:"Chapter 2: Nau grah",body:`<div class="hero">${head("Grah 7","Shani (Saturn)")}${orb("a","#7f8fd6","#1a2560")}</div><p class="lead">${S.intro}</p>
 <div class="facts">${S.facts.map(f=>`<div><small>${f[0]}</small><b>${f[1]}</b></div>`).join("")}</div>
 <h2>Shani kin cheezon ka karak hai</h2><div class="two">${ul(S.rules.slice(0,3))}${ul(S.rules.slice(3))}</div>
 <h2>Shani kis rashi mein kitna majboot hai</h2><div class="dgs">${strip}</div>
 <h2>Shani ke dost aur dushman</h2><div class="rel">${S.rel.map(r=>`<div><small>${r[0]}</small><b>${r[1]}</b></div>`).join("")}</div>
 <p class="src">Srot: Phaladeepika 2.7, 2.16, 2.28, 2.30 aur 15.16; Saravali 3.35-36; dosti Uttara Kalamrita 2.2; dasha BPHS 46.15. Sharir ke ang: Phaladeepika 2.14, 2.32, 14.8 aur Jataka Parijata 2.80. Intro: parampara.</p>`}));
pages.push(page({part:1,cls:"shani2",run:"Chapter 2: Nau grah",body:`<h1 class="sm">Shani ke do pehlu</h1>
 <div class="gb"><div class="g"><h3>Achha pehlu</h3><p>Jab Shani majboot ho</p>${ul(S.good)}</div><div class="h"><h3>Kathin pehlu</h3><p>Jab Shani kamzor ho</p>${ul(S.hard)}</div></div>
 <div class="dr"><div>${D.shaniDrishti(230,{...A,id:"a"})}</div><div><h2>Shani ki drishti</h2><p>${S.drishti}</p><p>Chitra mein number house ka hai. Shani 1st house mein hai, isliye uski nazar 3rd, 7th aur 10th par hai.</p><p class="src">Srot: Brihat Jataka 2.13</p></div></div>
 <div class="bx2">${box("rule","Rule",S.rule,S.ruleSrc)}${box("caution","Caution",S.caution,S.cautionSrc)}</div>
 ${box("remedy","Remedy",S.remedy,S.remedySrc)}${box("remember","Remember",S.remember)}
 <p class="src">Do pehlu ka srot: BPHS 47.53-56, Saravali 30.83, Phaladeepika 2.7 aur 14.8</p>`}));
// 6 method
pages.push(page({part:2,id:"method",cls:"method",run:"Chapter 11: 7-step method",body:head("Har sawaal ka ek hi tareeka","7-step reading method","Sawaal koi bhi ho, kadam yahi rahenge. Sirf house, karak aur divisional chart badlenge.")+
 `<div class="flow">${C.STEPS.map((s,i)=>`<div class="st"><i>${i+1}</i><div><h3>${s[0]}</h3><p>${s[1]}</p></div><aside>${s[2]}</aside></div>`).join("")}
 <div class="st last"><i>7</i><div><h3>Aakhri jawab, bharose ke saath</h3><p>Ginti kijiye: <b>janm kundli</b> (step 1 se 4), <b>divisional chart</b> (step 5) aur <b>dasha-gochar</b> (step 6). Kitni jagah se “haan” mila? Aadha haan poora haan nahi hai.</p></div></div></div>
 <div class="conf"><div class="hi"><b>High</b>Teeno se haan</div><div class="me"><b>Medium</b>Do se haan</div><div class="lo"><b>Low</b>Ek ya koi nahi</div></div>
 <p class="src">Bharose ka yeh scale is course ka apna tareeka hai. Yeh kisi shastra ka niyam nahi hai.</p>`}));
// 7 profession: map + questions
const hl={10:"#f3c9b6",6:"#dfe4f6",7:"#dcebe1",2:"#f7e6c4",11:"#f7e6c4"};
pages.push(page({part:3,id:"prof",cls:"prof1",run:"Chapter 17: Profession",body:head("Consultation chapter","Profession: naukri ya business","Client poochta hai: “Mere liye kaunsa kaam sahi hai, aur kab aage badhunga?”")+
 `<h2>Kaunse house dekhein (number house ka hai)</h2><div class="map"><div>${D.kundli(262,{fill:hl,font:21,text:{10:"10",6:"6",7:"7",2:"2",11:"11"}})}</div>
 <dl><dt style="--c:#f3c9b6">10</dt><dd><b>Karma.</b> Kaam, pad aur samman. Sabse zaroori ghar.</dd><dt style="--c:#dfe4f6">6</dt><dd><b>Seva.</b> Naukri aur roz ka kaam.</dd><dt style="--c:#dcebe1">7</dt><dd><b>Vyapaar.</b> Business aur partner.</dd><dt style="--c:#f7e6c4">2, 11</dt><dd><b>Dhan aur aay.</b> 2nd bachat hai, 11th kamai hai.</dd></dl></div>
 <h2>Kaunse grah aur chart dekhein</h2>
 <table><tr><th>10th house ka swami</th><td>Sabse pehle isi ko dekhiye.</td></tr><tr><th>Karak grah</th><td>BPHS Budh ko maanta hai. Phaladeepika Surya, Budh, Guru aur Shani, chaaron ko maanti hai.</td></tr><tr><th>D9 (navamsha)</th><td>Kaam ka prakar batata hai.</td></tr><tr><th>D10 (dashamsha)</th><td>Career ki baariki, aur naukri ya business.</td></tr></table>
 <h2>Client se kya poochhein</h2><ol class="q"><li>Aap abhi kya kaam karte hain, aur kitne saal se?</li><li>Aapki padhai aur sabse achhi skill kya hai?</li><li>Aap naukri badalna chahte hain ya apna kaam shuru karna chahte hain?</li><li>Ghar ka kharcha kitne mahine bina kamai ke chal sakta hai?</li><li>Kya aapka janm samay birth certificate se liya gaya hai?</li></ol>
 <p class="src">Srot: BPHS 11.3-11.12 aur 32.31-34; Phaladeepika 1.10-1.16, 5.1 aur 15.17; 6th house se naukri: KP Reader 3 (modern)</p>`}));
// 8 rules
pages.push(page({part:3,cls:"rules",run:"Chapter 17: Profession",body:head("Consultation chapter","Profession ke 6 seedhe niyam")+
 C.RULES.map((r,i)=>`<div class="rl"><i>${i+1}</i><div><p><b>Agar</b> ${r.if}, <b>to</b> ${r.then}</p><p class="wk"><b>Kab kamzor:</b> ${r.weak}</p><cite>${r.src}</cite></div></div>`).join("")+
 box("caution","Caution","Ek niyam se jawab mat dijiye. Kam se kam do niyam ek baat kahein, tab boliye.")}));
// 9 solved example
const li=D.SIGNS.indexOf(X.lagna.sign), txt={};
const P=Object.fromEntries(X.planets.map(p=>[p.name,p]));
X.planets.forEach(p=>(txt[p.house]=txt[p.house]||[]).push({t:D.HI[p.name],c:p.house===10?"#7A1F2B":p.name==="Jupiter"?"#22379a":"#2B2118"}));
txt[1]=[{t:"Lagna",c:"#8a6a14"}];
const ex=(n,t,b)=>`<div class="ex"><i>${n}</i><p><b>${t}</b> ${b}</p></div>`;
pages.push(page({part:3,cls:"solved",run:"Chapter 17: Profession",body:head("Solved example","Rohan ka career")+
 `<div class="top"><div>${D.kundli(262,{fill:{1:"#fdf3d6",10:"#f8dccf",7:"#e6eaf8"},nums:D.allNums(li),text:txt,font:14})}</div><div class="who"><p><b>Rohan ek kalpanik vyakti hai.</b> Janm: 6 December 1996, shaam 7:10 baje, Lucknow. Lagna Mithun hai.</p><p><b>Sawaal:</b> “Mera career kaisa rahega? Naukri karun ya business?”</p><p class="note">Chart mein number rashi ka hai: 3 Mithun hai, 12 Meen hai. Laal hissa 10th house hai. Neele hisse mein uska swami Guru baitha hai.</p></div></div>
 ${ex(1,"House:","10th house mein Meen rashi hai. Mangal, Rahu aur ghatta Chandra (teeno paap grah) use dekh rahe hain, isliye raaste mein rukawat hai.")}
 ${ex(2,"Swami:","Guru 7th house mein apni rashi Dhanu mein hai, Budh ke saath. Niyam 1 aur 3 lagte hain. Lekin Mithun lagna ke liye BPHS Guru ko shubh nahi maanta, isliye poore number nahi.")}
 ${ex(3,"Baithe grah:","10th mein Shani hai, isliye niyam 4 lagta hai. Saath mein Ketu hai aur Mangal ki drishti hai, isliye phal kamzor hai aur rukawat aa sakti hai.")}
 ${ex(4,"Karak:","Budh lagna ka swami bhi hai aur Guru ke saath kendra mein hai. Yeh sahara hai. <b>Janm kundli: haan, par kamzori ke saath.</b>")}
 ${ex(5,"D9 aur D10:","D9 mein Guru Mangal ki rashi mein hai: dhatu ya zameen ka kaam. Chandra se ginein to Budh (hisaab, lekhan) aur Surya se Shani (shram, shilp) aata hai, isliye ek pesha pakka nahi. D10 mein Shani 2nd aur Shukra 6th mein apni rashi mein hain: naukri. Par janm 5 minute pehle hota to yahi grah 3rd aur 7th mein aate: business. <b>Divisional chart: aadha haan.</b>")}
 ${ex(6,"Dasha, gochar:","10th ke swami Guru ki mahadasha February 2035 tak hai. Abhi Ketu ki antardasha hai. 30 December 2026 se Shukra ki hogi, jo apni rashi mein hai. Gochar ka Guru November 2027 tak Simha ya Kark mein hai. Yeh uski janm rashi Dhanu aur navamsha Vrishchik se 9th hain. <b>Dasha-gochar: haan.</b>")}
 <div class="ex fin"><i>7</i><p><b>Jawab: Medium</b>, kyunki teeno poore haan nahi hain. “Career ka sanket achha hai, par rukawat bhi hai. Zameen ya dhatu, hisaab ya lekhan, aur shilp mein se apni skill wala kaam chuniye. Naukri ya business ka jawab pakka nahi, isliye naukri rakhkar business chhote level par test kijiye.”</p></div>
 <p class="src">Ginti 22 December 2026 ki hai, Lahiri ayanamsha (rashi naapne ka Bharat ka standard). Srot: BPHS 21.2, 21.4, 34.25-26, 48.1, 56.39-43; Phaladeepika 2.27, 5.1-5.8, 15.1, 16.32; Saravali 30.83; Bhrigu Sutras 7.44-45</p>`}));
// 10 quick guide
const qg=[["10th house","Shubh grah ya apne swami ki drishti","Paap grah baithe hon ya dekhein (Shani ke liye niyam 4)"],["10th ka swami","Apni ya uchch rashi; 1 se 5, 7, 9, 10, 11 mein","Neech, ast; 6, 8, 12 mein"],["Shani 10th mein","Shubh grah saath: leadership","Paap grah saath: rukawat"],["D10","2, 6, 10: naukri. 3, 7, 11: apna kaam","Janm samay pakka na ho to mat dekhiye"],["Dasha","10th ke majboot swami ki dasha","10th ke kamzor swami ki dasha"]];
pages.push(page({part:3,cls:"quick",run:"Chapter 17: Profession",body:`<div class="qh"><h1>Quick guide: Profession</h1><p>Consultation ke samay yahi page kholiye.</p></div>
 <table class="qt"><tr><th>Dekhiye</th><th class="y">Achha sanket</th><th class="n">Dhyan dijiye</th></tr>${qg.map(r=>`<tr><th>${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td></tr>`).join("")}</table>
 <div class="qc"><div><h2>Kaam ka prakar</h2><p class="mt0">D9 mein 10th ka swami kis grah ki rashi mein hai?</p><table class="wt">${C.WORK.map(w=>`<tr><th>${w[0]}</th><td>${w[1]}</td></tr>`).join("")}</table></div>
 <div><h2>Bharosa</h2><div class="conf v"><div class="hi"><b>High</b>Kundli, D9-D10, dasha: teeno haan</div><div class="me"><b>Medium</b>Teen mein se do haan</div><div class="lo"><b>Low</b>Ek ya koi nahi</div></div>
 <h2>Pehle yeh poochhein</h2>${ul(["Abhi ka kaam","Padhai aur skill","Kitne mahine ki bachat","Janm samay pakka hai?"])}</div></div>
 <div class="say"><div class="g"><h3>Yeh kahiye</h3><p>“Kundli is taraf sanket deti hai. Chhote kadam se shuru kijiye.”</p></div><div class="h"><h3>Yeh kabhi mat kahiye</h3><p>“Naukri chhod do.” “Is tareekh ko promotion pakka hai.”</p></div></div>
 <p class="src">Srot: page 8 ke niyam; BPHS 24.109-120, 48.1; Phaladeepika 5.2-5.8, 15.1; Brihat Jataka 10.2-3</p>`}));
// Style B of pages 4-5
pages.push(page({cls:"b b1",run:"Shani, design style 2",body:`<div class="bh"><div><small>Page 4 aur 5 ka doosra design</small><h1>Shani</h1><span>Saturn</span></div>${orb("b","#ffd98a","#e58a1f")}</div><div class="bi"><p>${S.intro}</p></div>
 <div class="bf">${S.facts.map(f=>`<div><small>${f[0]}</small><b>${f[1]}</b></div>`).join("")}</div>
 <h2>Shani kin cheezon ka karak hai</h2><div class="chips">${S.rules.map((x,i)=>`<div><i>${i+1}</i>${x}</div>`).join("")}</div>
 <h2>Shani ke dost aur dushman</h2><div class="rel">${S.rel.map(r=>`<div><small>${r[0]}</small><b>${r[1]}</b></div>`).join("")}</div>
 <h2>Taakat ka meter</h2><div class="meter">${[["Neech",32,"down"],["Swarashi",74,"own"],["Uchch",100,"up"]].map(m=>{const d=S.dignity.find(x=>x[0]===m[0]);return `<div class="m ${m[2]}"><b>${d[0]}<small>${d[1]}</small></b><span><i style="width:${m[1]}%"></i><em>${d[2]}</em></span></div>`}).join("")}</div>
 <p class="src">Meter sirf tulna ke liye hai. Srot: Phaladeepika 2.7, 2.16, 2.28, 2.30, 15.16; Saravali 3.35-36; Uttara Kalamrita 2.2; BPHS 46.15. Sharir: Phaladeepika 2.14, 2.32, 14.8; Jataka Parijata 2.80. Intro: parampara.</p>`}));
pages.push(page({cls:"b b2",run:"Shani, design style 2",body:`<h1>Shani ke do pehlu</h1><div class="gb"><div class="g"><h3>Achha pehlu</h3><p>Jab Shani majboot ho</p>${ul(S.good)}</div><div class="h"><h3>Kathin pehlu</h3><p>Jab Shani kamzor ho</p>${ul(S.hard)}</div></div>
 <div class="dr"><div>${D.shaniDrishti(220,{line:"#1f2a5c",bg:"#fff",arrow:"#e0641c",disc:"#1f2a5c",label:"#1f2a5c",f1:"#d8ddf3",f2:"#ffe3b8",id:"b"})}</div><div><h2>Shani ki drishti</h2><p>${S.drishti}</p><p>Chitra mein number house ka hai. Shani 1st house mein hai, isliye uski nazar 3rd, 7th aur 10th par hai.</p></div></div>
 <div class="bx2">${box("rule","Rule",S.rule,S.ruleSrc)}${box("caution","Caution",S.caution,S.cautionSrc)}${box("remedy","Remedy",S.remedy,S.remedySrc)}${box("remember","Remember",S.remember)}</div>
 <p class="src">Srot: BPHS 47.53-56; Saravali 30.83; Phaladeepika 2.7, 14.8; drishti: Brihat Jataka 2.13</p>`}));

(async()=>{
  const html=`<!doctype html><html lang="hi-Latn"><head><meta charset="utf-8"><title>Jyotish Course: 10-page sample, Tarot Talk By Sakshi</title><style>${fonts}\n${css}</style></head><body>${pages.join("\n")}</body></html>`;
  fs.mkdirSync("out",{recursive:true});fs.writeFileSync("out/sample.html",html);
  const b=await chromium.launch(),p=await b.newPage({viewport:{width:794,height:1123}});
  await p.setContent(html);await p.evaluate(()=>document.fonts.ready);await p.emulateMedia({media:"print"});
  const rep=await p.evaluate(()=>[...document.querySelectorAll(".page")].map((pg,i)=>{
    const inn=pg.querySelector(".in"),b=inn.getBoundingClientRect();let bottom=0,wide=[],small=[];
    inn.querySelectorAll("*").forEach(e=>{const r=e.getBoundingClientRect();if(!r.width||e.closest('svg'))return;bottom=Math.max(bottom,r.bottom);
      if(!e.closest('.bh,.bi')&&r.right>b.right+1.5||!e.closest('.bh,.bi')&&r.left<b.left-1.5)wide.push(e.tagName+"."+(e.getAttribute("class")||""));
      if(e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&getComputedStyle(e).display!=="inline")wide.push("clip:"+e.tagName);
      if(["P","LI","TD","DD"].includes(e.tagName)&&!e.classList.contains("src")&&parseFloat(getComputedStyle(e).fontSize)<16)small.push(e.tagName+":"+e.textContent.slice(0,25));});
    return {page:i+1,free:Math.round(b.bottom-bottom),wide:[...new Set(wide)],small};}));
  rep.forEach(r=>console.log(JSON.stringify(r)));
  await p.pdf({path:"out/sample.pdf",format:"A4",printBackground:true,preferCSSPageSize:true,outline:true,tagged:true});
  await b.close();console.log("course total",TOTAL);
  if(rep.some(r=>r.free<0||r.wide.length||r.small.length))process.exitCode=1;
})();
