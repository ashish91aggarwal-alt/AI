// Words and tables of the Lal Kitab course in English and in Hinglish. facts(lang, master) gives the tables that a page prints with %data.
const L=require("./lk"),fs=require("fs"),path=require("path");
const EN={
 mark:{own:"Own",fixed:"Fixed",best:"Exalted",low:"Debilitated"},homesCap:"Purple is strong, light brown is debilitated",
 inHouse:(p,h)=>`${p} in house ${h}`,houseOf:(o,r)=>r==="self"?"Its own house. ":`House of ${o}, ${({friend:"a friend",enemy:"an enemy",equal:"an equal"})[r]}. `,
 good:"When it is good:",care:"When it is disturbed:",doit:"What to do:",
 rel:{friend:"friend",enemy:"enemy",equal:"equal",self:"itself"},grade:{full:"Full",half:"Half",quarter:"One quarter"},
 h:{planet:"Planet",house:"House",owner:"Owner",fixed:"Fixed house of",best:"Exalted here",low:"Debilitated here",bestin:"Exalted in house",lowin:"Debilitated in house",fixin:"Fixed house",own:"Own house",friends:"Friends",enemies:"Enemies",equals:"Equals",looks:"Looks at house",grade:"Strength of the look",waker:"Planet that wakes it",age:"Age when it wakes by itself",event:"Event that can wake it",people:"People",things:"Things",work:"Work and nature",day:"Weekday",time:"Time of day",sits:"Sits in",status:"Condition",result:"Result type",awake:"Awake or asleep",ages:"Ages",years:"Years",first:"First four months",second:"Middle four months",third:"Last four months",year:"Year",suffer:"Planet that suffers",cause:"Planets that cause it",houses:"In these houses",debt:"Debt",found:"Found in the chart, with its house",remedyof:"Remedy of this planet is done",both:"These two together",act:"Act like",person:"Person",birth:"House at birth",yearly:"House in the year",mean:"What the house covers",deity:"Worship",colour:"Colour",give:"Small things to give",help:"Everyday help",runage:"Running year of age"},
 none:"None",and:" and ",
 people:{Sun:"Father, the person's own self",Moon:"Mother, elderly women",Mars:"Brothers, close friends",Mercury:"Sister, daughter, aunt",Jupiter:"Grandfather, father, teacher",Venus:"Wife or husband",Saturn:"Uncles, workers, elders",Rahu:"In-laws",Ketu:"Son, nephew, grandson"},
 things:{Sun:"Wheat, jaggery, copper",Moon:"Water, milk, rice, silver",Mars:"Sweets, red lentils, honey",Mercury:"Whole green gram, books, tools of speech",Jupiter:"Turmeric, saffron, gram, peepal tree",Venus:"Curd, ghee, cotton, cows",Saturn:"Iron, oil, black gram, leather",Rahu:"Coal, barley, mustard, electrical goods",Ketu:"Sesame, blankets, dogs"},
 work:{Sun:"Government, honour, earning by oneself",Moon:"Peace, travel, inherited property",Mars:"Courage, food, protection",Mercury:"Trade, speech, writing",Jupiter:"Teaching, faith, respect",Venus:"Marriage, comfort, farming",Saturn:"Buildings, machines, hard work",Rahu:"Thought, worry, sudden events",Ketu:"Travel, advice, hearing"},
 time:{Sun:"Morning, before noon",Moon:"Moonlit night",Mars:"Noon",Mercury:"Afternoon",Jupiter:"Just after sunrise",Venus:"Dark night",Saturn:"A pitch dark night or a cloudy day.",Rahu:"Dusk",Ketu:"Before dawn"},
 day:{Sun:"Sunday",Moon:"Monday",Mars:"Tuesday",Mercury:"Wednesday",Jupiter:"Thursday",Venus:"Friday",Saturn:"Saturday",Rahu:"Thursday evening",Ketu:"Sunday before dawn"},
 event:{Jupiter:"Starting one's own work",Sun:"A link with the government",Moon:"Study",Venus:"Marriage",Mars:"Responsibility for a family",Mercury:"Trade, or a sister's marriage",Saturn:"Buying or building a house",Rahu:"A new link with in-laws",Ketu:"The birth of a child"},
 deity:{Sun:"Vishnu, Harivansh katha",Moon:"Shiva",Mars:"Hanuman",Mercury:"Durga",Jupiter:"Brahma, Hari",Venus:"Lakshmi",Saturn:"Bhairav",Rahu:"Saraswati",Ketu:"Ganesha"},
 colour:{Sun:"Wheat colour, copper",Moon:"White",Mars:"Red",Mercury:"Green",Jupiter:"Yellow",Venus:"Colour of curd",Saturn:"Black",Rahu:"Blue, smoke grey",Ketu:"Spotted, two colours"},
 give:{Sun:"Wheat, jaggery",Moon:"Rice, milk",Mars:"Red lentils, sweets",Mercury:"Whole green gram",Jupiter:"Gram lentils, turmeric",Venus:"Curd, camphor, ghee",Saturn:"Whole black gram, mustard oil",Rahu:"Mustard, radish",Ketu:"Sesame, a two-coloured blanket"},
 help:{Sun:"Eat something sweet and drink water before you start work.",Moon:"Take the blessing of your mother and of older people before work.",Mars:"Share something sweet with brothers and friends.",Mercury:"Keep your teeth clean and your words honest.",Jupiter:"Put a saffron or turmeric mark on the forehead.",Venus:"Keep your clothes clean and neat.",Saturn:"Pay workers on time and keep away from alcohol.",Rahu:"Stay on good terms with the family and the in-laws.",Ketu:"Care for a dog, or give food to a dog shelter."},
 house:["The person's own body, honour and earnings. It is also the seat of the king.","Respect, savings, the in-laws and the place of worship.","Brothers, courage, and money that goes out of the house.","Mother, home, water, travel and peace of mind.","Children, learning, faith and the future.","The mother's family, helpers, service and hidden enemies.","Marriage, partners, daily bread and trade.","Shocks, secrets, delay and repair.","Elders, faith, the family home and the start of fortune.","Work, father, property and the eyes of the world.","Income and everything that comes in.","Sleep, comfort, spending and the last word on every matter."],
 debt:{anc:"Debt to ancestors",self:"Debt to oneself",mother:"Debt to the mother",wife:"Debt to the wife",kin:"Debt to relatives",sister:"Debt to a sister or daughter",cruel:"Debt of harsh conduct",unborn:"Debt to the unborn",divine:"Debt to nature"},
 made:{good:"Mars, the good form",bad:"Mars, the bad form",ketu:"Saturn, with a nature like Ketu",rahu:"Saturn, with a nature like Rahu",high:p=>`${p} when exalted`,low:p=>`${p} when debilitated`},
 res:{fix:"Fixed",doubt:"Doubtful"},
 st:{own:"own house",fixed:"fixed house",best:"exalted",low:"debilitated",friend:o=>`house of a friend, ${o}`,enemy:o=>`house of an enemy, ${o}`,equal:o=>`house of an equal, ${o}`},
 aw:{fixed:"Awake, in its fixed house",sees:"Awake, a planet sits where it looks",seen:"Awake, a planet looks at it",asleep:"**Asleep**"},
 sent:s=>s.split(/\s+/).length>3?s+".":s,
};
const words={en:EN};
if(fs.existsSync(__dirname+"/words-hi.js"))words.hi={...EN,...require("./words-hi")};
const facts=(lang,M)=>{const X=words[lang],N=M.P,h=X.h,row=a=>"| "+a.join(" | ")+" |",lst=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+X.and+a[a.length-1],pl=s=>X.sent(lst((Array.isArray(s)?s:s.split(" ")).map(p=>N[p]))),H12=[...Array(12)].map((_,i)=>i+1),cap=s=>s[0].toUpperCase()+s.slice(1);
 const who=(tab,n)=>pl(L.P9.filter(p=>tab[p].includes(n)))||X.none,own=p=>H12.filter(n=>L.OWNER[n]===p||(p==="Rahu"&&n===12)||(p==="Ketu"&&n===6));
 const owner=n=>n===6?pl("Mercury Ketu"):n===12?pl("Jupiter Rahu"):N[L.OWNER[n]];
 const status=(p,n)=>{const m=L.marks(p,n);return m.length?cap(lst(m.map(k=>X.st[k]))):cap(X.st[L.rel(p,L.OWNER[n])](N[L.OWNER[n]]));};
 const K=require("./consult/facts"),C={...JSON.parse(fs.readFileSync(path.join(__dirname,"../basic/charts.json"))),...K.charts};
 const D={
  lk_houses:()=>[row([h.house,h.owner,h.mean]),...H12.map(n=>row([n,owner(n),X.house[n-1]]))],
  lk_homes:()=>[row([h.planet,h.own,h.fixin,h.bestin,h.lowin]),...L.P9.map(p=>row([N[p],lst(own(p)),lst(L.FIXED[p]),lst(L.BEST[p]),lst(L.LOW[p])]))],
  lk_byhouse:()=>[row([h.house,h.owner,h.fixed,h.best,h.low]),...H12.map(n=>row([n,owner(n),who(L.FIXED,n),who(L.BEST,n),who(L.LOW,n)]))],
  lk_rel:()=>[row([h.planet,h.friends,h.enemies,h.equals]),...L.P9.map(p=>row([N[p],pl(L.REL[p][0]),pl(L.REL[p][1]),pl(L.P9.filter(q=>q!==p&&L.rel(p,q)==="equal"))]))],
  lk_people:()=>[row([h.planet,h.people,h.things,h.work]),...L.P9.map(p=>row([N[p],X.sent(X.people[p]),X.sent(X.things[p]),X.sent(X.work[p])]))],
  lk_time:()=>[row([h.planet,h.day,h.time,h.colour]),...L.P9.map(p=>row([N[p],X.day[p],X.time[p],X.colour[p]]))],
  lk_looks:()=>[row([h.house,h.looks,h.grade]),...Object.keys(L.LOOK).map(n=>row([n,lst(L.LOOK[n]),X.grade[L.GRADE[n]]]))],
  lk_wake:()=>[row([h.house,h.waker]),...H12.map(n=>row([n,N[L.WAKER[n]]]))],
  lk_ages:()=>[row([h.planet,h.age,h.event]),...Object.keys(L.AGE).map(p=>row([N[p],L.AGE[p],X.sent(X.event[p])]))],
  lk_help:()=>[row([h.planet,h.sits,h.remedyof]),...L.HELP.map(([p,n,q])=>row([N[p],n,N[q]]))],
  lk_made:()=>[row([h.both,h.act]),...L.MADE.map(([p,ab,k])=>row([pl(ab),k?X.sent(typeof X.made[k]==="function"?X.made[k](N[p]):X.made[k]):N[p]]))],
  lk_cycle:()=>{let t=0;const r=[row([h.planet,h.years,h.runage+" 1",h.runage+" 2",h.runage+" 3"])];L.CYCLE.forEach(([p,y])=>{const a=t+1;t+=y;const f=k=>y===1?String(a+k):`${a+k} ${X.to||"to"} ${t+k}`;r.push(row([N[p],y,f(0),f(35),f(70)]));});return r;},
  lk_third:()=>[row([h.planet,h.first,h.second,h.third]),...L.P9.map(p=>row([N[p],...L.THIRD[p].split(" ").map(q=>N[q])]))],
  lk_minor:()=>[row([h.year,...H12]),row([h.house,...L.MINOR])],
  lk_debts:()=>[row([h.debt,h.suffer,h.cause,h.houses]),...L.DEBT.map(([k,o,hs,by])=>row([X.debt[k],N[o],pl(by),lst(hs)]))],
  lk_give:()=>[row([h.planet,h.deity,h.give,h.help]),...L.P9.map(p=>row([N[p],X.deity[p],X.sent(X.give[p]),X.help[p]]))],
 };
 const yt=(a,b)=>()=>[row([h.year,...H12]),...H12.length?[...Array(b-a+1)].map((_,i)=>row([a+i,...L.row12(a+i)])):[]];
 D.lk_year_a=yt(1,34);D.lk_year_b=yt(35,67);D.lk_year_c=yt(68,100);
 for(const [n,c] of Object.entries(C)){const T=L.teva(c);
  D["teva_"+n]=()=>[row([h.planet,h.house,h.status,h.result,h.awake]),...L.P9.map(p=>row([N[p],T[p],X.sent(status(p,T[p])),p==="Sun"||L.marks(p,T[p]).length&&p!=="Moon"?X.res.fix:X.res.doubt,X.sent(X.aw[L.awake(T,p)||"asleep"])]))];
  D["debts_"+n]=()=>[row([h.debt,h.suffer,h.found]),...L.debts(T).map(d=>row([X.debt[d.k],N[d.o],d.hit.map(([p,x])=>`${N[p]} (${x})`).join(", ")]))];}
 for(const [n,c] of Object.entries(C)){const T=L.teva(c);for(let y=1;y<=100;y++)D[`year_${n}_${y}`]=()=>{const Y=L.yearly(T,y);return [row([h.planet,h.birth,h.yearly,h.status]),...L.P9.map(p=>row([N[p],T[p],Y[p],X.sent(status(p,Y[p]))]))];};}
 return Object.assign(D,K.facts(lang,N,require("../kit/lang")[lang].signs,X));};
module.exports={words,facts};
