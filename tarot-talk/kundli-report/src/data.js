// ================= data.js : tables (tradition text, written for this engine) =================
const VERSION = "1.3.0";
// --- every remedy table comes from the rulebook (astro-engine/rules/remedy_rulebook.json); none is written here
const RB = RULEBOOK.planets, byP = k => Object.fromEntries(Object.entries(RB).map(([p, v]) => [p, v[k]]));
const PERSONA = byP("persona"), DIRECTION = byP("direction"), VASTU_TIP = byP("vastu_tip"), LK_PAKKA = byP("lk_pakka_ghar"),
  LK_REL = byP("lk_relatives"), PL_DAY = byP("day"), PL_COLOUR = byP("colour"), FREE_REMEDY = byP("free_remedy");
const T_CARE = RULEBOOK.transit.care, T_USE = RULEBOOK.transit.use, T_LEAVE = RULEBOOK.transit.leave;
const SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
const SIGNS_HI = ["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"];
const SIGN_LORD = ["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"];
const ELEMENT = ["Fire","Earth","Air","Water"];
const PL = ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"];
const PL_HI = {Sun:"सूर्य",Moon:"चंद्र",Mars:"मंगल",Mercury:"बुध",Jupiter:"गुरु",Venus:"शुक्र",Saturn:"शनि",Rahu:"राहु",Ketu:"केतु"};
const ABBR = {Sun:"Su",Moon:"Mo",Mars:"Ma",Mercury:"Me",Jupiter:"Ju",Venus:"Ve",Saturn:"Sa",Rahu:"Ra",Ketu:"Ke"};
const PL_KEY = {Sun:"self, authority, father",Moon:"mind, mother, emotions",Mars:"energy, courage, property",Mercury:"speech, skill, business",
  Jupiter:"wisdom, children, guidance",Venus:"love, comfort, arts",Saturn:"duty, discipline, time",Rahu:"ambition, the new and foreign",Ketu:"detachment, intuition"};
const MALEFIC = new Set(["Sun","Mars","Saturn","Rahu","Ketu"]);
const EXALT = {Sun:0,Moon:1,Mars:9,Mercury:5,Jupiter:3,Venus:11,Saturn:6};
const OWN = {Sun:[4],Moon:[3],Mars:[0,7],Mercury:[2,5],Jupiter:[8,11],Venus:[1,6],Saturn:[9,10]};
const FRIENDS = {Sun:["Moon","Mars","Jupiter"],Moon:["Sun","Mercury"],Mars:["Sun","Moon","Jupiter"],Mercury:["Sun","Venus"],Jupiter:["Sun","Moon","Mars"],Venus:["Mercury","Saturn"],Saturn:["Mercury","Venus"]};
const ENEMIES = {Sun:["Venus","Saturn"],Moon:[],Mars:["Mercury"],Mercury:["Moon"],Jupiter:["Mercury","Venus"],Venus:["Sun","Moon"],Saturn:["Sun","Moon","Mars"]};
const DIG = {Sun:10,Mars:10,Moon:4,Venus:4,Mercury:1,Jupiter:1,Saturn:7};
const YOGAKARAKA = {1:"Saturn",6:"Saturn",3:"Mars",4:"Mars",9:"Venus",10:"Venus"};
const NAK = [["Ashwini","अश्विनी","Ashwini Kumars","swift help, fresh starts"],["Bharani","भरणी","Yama","responsibility, carrying things through"],
 ["Krittika","कृत्तिका","Agni","sharp, purifying, direct"],["Rohini","रोहिणी","Brahma","growth, charm, creativity"],["Mrigashira","मृगशिरा","Soma","searching, curious, gentle"],
 ["Ardra","आर्द्रा","Rudra","storm first, clarity after"],["Punarvasu","पुनर्वसु","Aditi","return, renewal, second chances"],["Pushya","पुष्य","Brihaspati","nourishing, protective, steady"],
 ["Ashlesha","आश्लेषा","Nagas","insight, holding close, strategy"],["Magha","मघा","Pitris (ancestors)","lineage, respect, a sense of throne"],["Purva Phalguni","पूर्व फाल्गुनी","Bhaga","enjoyment, creativity, rest"],
 ["Uttara Phalguni","उत्तर फाल्गुनी","Aryaman","friendship, agreements, helpfulness"],["Hasta","हस्त","Savitar","skill of the hands, craft"],["Chitra","चित्रा","Vishvakarma","design, brilliance, building"],
 ["Swati","स्वाति","Vayu","independence, trade, flexibility"],["Vishakha","विशाखा","Indra and Agni","single-minded goals"],["Anuradha","अनुराधा","Mitra","devotion, friendship, teamwork"],
 ["Jyeshtha","ज्येष्ठा","Indra","seniority, protection, responsibility"],["Mula","मूल","Nirriti","going to the root of things"],["Purva Ashadha","पूर्वाषाढ़ा","Apas (waters)","conviction, flow, persuasion"],
 ["Uttara Ashadha","उत्तराषाढ़ा","Vishvedevas","lasting victory through ethics"],["Shravana","श्रवण","Vishnu","listening, learning, connecting"],["Dhanishta","धनिष्ठा","Vasus","rhythm, wealth, teamwork"],
 ["Shatabhisha","शतभिषा","Varuna","healing, privacy, research"],["Purva Bhadrapada","पूर्व भाद्रपद","Aja Ekapada","intensity, ideals, transformation"],["Uttara Bhadrapada","उत्तर भाद्रपद","Ahir Budhnya","depth, patience, calm"],
 ["Revati","रेवती","Pushan","safe journeys, care, completion"]];
const DASHA_SEQ = ["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"];
const DASHA_YRS = {Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17};
const TITHI = ["Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami","Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi","Chaturdashi"];
const YOGA27 = ["Vishkambha","Priti","Ayushman","Saubhagya","Shobhana","Atiganda","Sukarma","Dhriti","Shula","Ganda","Vriddhi","Dhruva","Vyaghata","Harshana","Vajra","Siddhi","Vyatipata","Variyana","Parigha","Shiva","Siddha","Sadhya","Shubha","Shukla","Brahma","Indra","Vaidhriti"];
const WEEKDAY = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
const VAAR_LORD = ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn"];
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const MONTHS_FULL = ["January","February","March","April","May","June","July","August","September","October","November","December"];

const LAGNA_TXT = ["Direct, energetic and quick to start. You lead by doing.","Steady, patient and comfort-loving. You build slowly and keep what you build.",
 "Curious, talkative and quick-minded. You learn by connecting people and ideas.","Caring, protective and intuitive. Home and the people you love drive your choices.",
 "Warm, proud and generous. You want to do work that carries your name.","Careful, practical and helpful. You notice details that others miss.",
 "Balanced, charming and fair. You do your best work in partnership.","Intense, private and determined. You go deep or not at all.",
 "Optimistic, principled and freedom-loving. You need a purpose to follow.","Disciplined, patient and ambitious. You climb step by step.",
 "Independent, thoughtful and people-minded. You think in systems and causes.","Gentle, imaginative and giving. You feel more than you say."];
const MOON_TXT = ["The mind is quick and restless. You feel better after action.","The mind is calm and steady. Comfort, good food and routine settle you.",
 "The mind is curious and chatty. You process feelings by talking.","The mind is soft and protective. Family moods affect you deeply.",
 "The mind is proud and warm. Appreciation keeps you bright.","The mind analyses everything. Order and being useful calm you.",
 "The mind seeks harmony. You dislike conflict and unfairness.","The mind is deep and guarded. Trust comes slowly and loyalty stays long.",
 "The mind is hopeful and open. Travel and learning lift your mood.","The mind is serious and dutiful. You feel safe when work is in order.",
 "The mind is detached and idea-driven. You need space and a cause.","The mind is dreamy and kind. Music, prayer and water soothe you."];
const SUN_KEY = ["initiative","stability","versatility","care","leadership","precision","diplomacy","intensity","vision","discipline","originality","compassion"];
const HOUSE_KEY = ["self, body, personality","family, savings, speech","courage, siblings, skills, short travel","home, mother, property, peace",
 "learning, children, creativity, romance","daily work, debts, health habits, rivals","marriage, partners, clients","sudden change, joint money, research",
 "luck, father, teachers, long travel","career, status, authority","gains, friends, wishes","expenses, foreign lands, sleep, letting go"];
const PIH = {
Sun:["strong sense of self and leadership; wants to be seen for own work","pride in family and speech; money linked with authority or the father's line","bold in effort and communication; self-made through initiative",
 "attached to home and roots; property and inner peace are key themes","creative, confident mind; pride in children, learning and giving advice","wins over competition and problems through steady service and routine",
 "partner matters to identity; learn to share the stage","drawn to hidden matters, research and deep change; keeps life private","guided by principles, father and teachers; respect grows through right conduct",
 "at its strongest by direction; career, authority and public role stand out","gains through influential circles, seniors and long-term goals","works behind the scenes; foreign lands, retreats and inner work call"],
Moon:["sensitive, responsive nature; mood shows on the face; cares for others","comfort from family, food and savings; soft, persuasive speech","restless, curious mind; many short journeys; close to siblings",
 "at its strongest by direction; deep bond with mother, home and comfort","emotional, creative mind; fond of children, romance and learning","mind works through service and routine; keep worry and daily habits in check",
 "seeks emotional security through the partner; liked by the public","deep, private feelings; strong intuition and interest in the unseen","faith, travel and teachers shape the mind; luck through mother figures",
 "public life and changing roles; work that serves or nurtures people","many friends and wishes; gains come through people","rich inner life; needs quiet time, sleep and retreat; foreign connection"],
Mars:["energetic, direct, quick to act","sharp, frank speech; earns through effort; keep words soft in family","courage and skill at their best; hands-on ability; loyal to siblings",
 "energy goes into home, land and vehicles; keep peace indoors","competitive mind; sport, strategy and bold ideas","a classic winner's seat; beats rivals, debts and obstacles by effort",
 "passionate, driven partnerships; choose a partner who matches your pace","stamina for crisis and research; handle joint money and risk with care","fights for beliefs; active travel; energetic guides",
 "at its strongest by direction; ambition, command and action-led career","strong drive for gains; goals reached through bold moves and allies","energy spent in private or far places; plan expenses and rest"],
Mercury:["at its strongest by direction; quick wit and a natural communicator","skilled with words and numbers; earns through speech, trade or accounts","writer, messenger, marketer; learns by doing",
 "a thinking household; study at home; property papers","sharp intellect; advice, teaching, mantra and playful creativity","analytical problem-solver; good at detail work, audits and service",
 "partner is a friend to talk to; business through dialogue","research mind; digs into data, finance and the occult","student of philosophy and law; learns from teachers and travel",
 "career through communication, commerce, analysis or technology","gains through networks, trade and ideas","imaginative, private thinker; foreign languages; write things down"],
Jupiter:["at its strongest by direction; wise, generous, protective presence","blesses family, speech and savings; values-led wealth","guidance through writing, teaching and siblings; effort needs focus",
 "peace at home and respect for learning; comfort grows with age","one of its best seats; wisdom, children, mantra and good counsel","service-minded; solves problems for others; avoid over-commitment and loose borrowing",
 "a wise, supportive partner; growth through marriage and fair deals","protection in sudden change; interest in deep study","its natural home; faith, teachers, father and fortune are highlighted",
 "ethical and respected in career; teaching, advising, guiding roles","generous gains; helpful elders and friends; wishes fulfilled over time","spiritual by nature; charity, pilgrimage, foreign lands and inner growth"],
Venus:["charming, artistic, pleasant manner; values harmony","sweet speech; love of good food and fine things; family comforts","talent in arts, media and design; affectionate with siblings and friends",
 "at its strongest by direction; lovely home, vehicles and comforts","romantic, creative mind; love of music, cinema and children","love shown through service; keep balance in habits and workplace bonds",
 "its natural seat; partnership, marriage and beauty are central","deep, private bonds; gains through the partner","fortune through arts and refined teachers; loves travel",
 "career in beauty, arts, luxury, hospitality or people-facing work","gains through arts and social circles; pleasures fulfilled","private joys, comforts and foreign travel"],
Saturn:["serious, responsible, a late bloomer; discipline shapes the personality","careful with money and words; savings built slowly; duty to family","patient effort and persistence; skills mature with time",
 "duty at home; older property; peace comes through steady routines","structured mind; slow, deep learning; patience in children's matters","a strong seat; outlasts rivals and problems through steady hard work",
 "at its strongest by direction; mature, lasting partnerships after patience","endurance and depth; research; slow, lasting change","duty-led beliefs; fortune rises after effort",
 "career built brick by brick; authority through discipline and time","a reward seat; slow but lasting gains; loyal older friends","solitude, service and foreign lands; plan expenses and sleep routine"],
Rahu:["unconventional, ambitious, magnetic; wants to stand apart","big appetite for wealth; unusual family mix; stay truthful with words","bold, media-savvy risk-taker; thrives in communication and technology",
 "restless about home; modern or foreign influence in property and comfort","inventive, speculative mind; an unusual path in learning","a strong seat; clever at defeating rivals and solving messy problems",
 "unusual or cross-cultural partnerships; strong pull toward business deals","interest in secrets, the occult and sudden gains; stay clean in money matters","questions tradition; foreign teachers and long travel",
 "worldly ambition; rises through technology, politics or mass reach","a reward seat; large gains through networks and new-age fields","foreign lands, dreams and hidden spending; a spiritual hunger underneath"],
Ketu:["detached, intuitive, private; a seeker's personality","few words, simple needs; detached from family wealth","quiet courage, intuitive skills; works well alone",
 "inner distance from home comforts; seeks peace within","intuitive mind; mantra and inherited skills; an unusual path in studies","a strong seat; quietly overcomes rivals and old problems",
 "seeks a calm, low-drama bond; give the partner attention and space","natural research and occult ability; deep intuition","inner faith over ritual; a pilgrim's heart",
 "work with a detached or spiritual touch; technical or healing skills","a reward seat; gains without chasing; few but true friends","its natural seat; meditation and letting go"]};
const MD_TXT = {Sun:"A period about identity, authority and father figures. Use it to take responsibility and step into visible roles.",
 Moon:"A period about home, mother, emotions and the public. Use it to build emotional security and care for people.",
 Mars:"A period about action, courage, property and siblings. Use it for bold, well-planned effort and keep temper in check.",
 Rahu:"A period about ambition, new worlds, technology and foreign links. Use it to grow fast, and stay honest and grounded.",
 Jupiter:"A period about learning, children, teachers and expansion. Use it to study, teach, advise and build on values.",
 Saturn:"A period about duty, structure and long-term work. Use it to build slowly. Results follow discipline.",
 Mercury:"A period about skills, business, communication and study. Use it to learn, trade, write and network.",
 Ketu:"A period about simplifying, spirituality and letting go. Use it for inner work and finishing old chapters.",
 Venus:"A period about relationships, comfort, arts and wealth. Use it to build partnerships and enjoy with balance."};
const MULANK_PLANET = {1:"Sun",2:"Moon",3:"Jupiter",4:"Rahu",5:"Mercury",6:"Venus",7:"Ketu",8:"Saturn",9:"Mars"};
const MULANK_TXT = {1:"independent, proud, wants to be first",2:"sensitive, imaginative, caring, moody at times",3:"disciplined, ambitious, teacher-like, dislikes taking orders",
 4:"unconventional, hard-working, questions rules, sees sudden ups and downs",5:"quick, adaptable, business-minded, loves change",6:"charming, artistic, loves comfort and people",
 7:"thoughtful, spiritual, a researcher who needs time alone",8:"serious, patient, works hard early and rises late",9:"energetic, brave, protective, quick-tempered"};
const PYEAR_TXT = {1:"new starts and fresh plans",2:"patience and partnerships",3:"expression, learning and social life",4:"hard work and foundations",5:"change, travel and new contacts",
 6:"home, family and responsibility",7:"study, rest and inner work",8:"money, authority and results of past effort",9:"completion and letting go"};
const CHALDEAN = {A:1,I:1,J:1,Q:1,Y:1,B:2,K:2,R:2,C:3,G:3,L:3,S:3,D:4,M:4,T:4,E:5,H:5,N:5,X:5,U:6,V:6,W:6,O:7,Z:7,F:8,P:8};
// --- links layer from the model (rules/links.py): Vastu, Lal Kitab, basics ---
// --- gochar (transit from Moon) table from the model: Phaladeepika good houses + weights ---
const GOOD = {Sun:[3,6,10,11],Moon:[1,3,6,7,10,11],Mars:[3,6,11],Mercury:[2,4,6,8,10,11],Jupiter:[2,5,7,9,11],Venus:[1,2,3,4,5,8,9,11,12],Saturn:[3,6,11],Rahu:[3,6,10,11],Ketu:[3,6,11]};
const GW = {Jupiter:3,Saturn:3,Rahu:2,Ketu:1,Mars:1.5,Venus:1.5,Mercury:1.5,Sun:1,Moon:0.5};
const MONTH_AREAS = [
 ["Work",["Saturn","Sun","Mercury","Rahu","Jupiter"],["Effort gets noticed. A good month to ask, present and finish.","A steady month. Finish pending tasks before starting new ones.","Go slow at work. Double-check papers and avoid ego clashes."]],
 ["Money",["Jupiter","Venus","Mercury","Saturn","Rahu"],["Inflow and savings are supported. Plan, don't splurge.","Income is steady. Keep expenses written down.","Avoid lending, new loans and impulse buys this month."]],
 ["Family",["Moon","Jupiter","Venus","Mars"],["Warmth at home. A good time for family decisions.","Listen more at home. Small matters settle with patience.","Keep words soft at home and give elders time."]],
 ["Love",["Venus","Mars","Moon","Jupiter"],["Closeness grows. Plan time together.","Talk openly and don't assume.","Avoid arguments on old topics. Give space."]],
 ["Learning and children",["Jupiter","Sun","Ketu","Mercury"],["Good focus for study and children's matters.","Keep a fixed study routine.","Be patient with children and exams. Avoid pressure."]],
 ["Decisions",["Jupiter","Mercury","Saturn"],["Thinking is clear. Good for commitments.","Take advice before big decisions.","Delay big commitments if you can. Sleep over them."]],
 ["Travel",["Moon","Rahu","Jupiter","Saturn"],["Travel is supported and useful.","Travel with planning and keep buffer time.","Travel only if needed. Keep documents in order."]]];
const LIFE_AREAS = [
 ["Career and work",10,["Saturn","Sun","Mercury"],"Pick one skill and stay with it for 12 months. Keep seniors informed in writing."],
 ["Money and savings",2,["Jupiter","Venus"],"Keep written accounts. Separate business money and home money."],
 ["Gains and network",11,["Jupiter"],"Stay in touch with five people who are ahead of you. Ask clearly for what you need."],
 ["Marriage and partnerships",7,["Venus"],"Keep one unhurried conversation every week. Discuss money openly."],
 ["Home, mother and property",4,["Moon"],"Sit with your mother or elders regularly. Fix what is broken at home."],
 ["Children and learning",5,["Jupiter"],"Keep a fixed study hour. Teach someone what you learn."],
 ["Luck, father and guidance",9,["Jupiter","Sun"],"Find one mentor and meet regularly."],
 ["Daily routine and wellbeing",6,["Saturn","Mars"],"Keep fixed sleep and meal times. See a doctor for any health concern."],
 ["Foreign links and inner life",12,["Ketu","Rahu"],"Budget for travel in advance. Keep ten quiet minutes daily."]];
const DEPTH_INFO = [null,
 {label:"Name only",gives:"Name number"},
 {label:"Date of birth",gives:"Numbers, planets in signs, Moon sign (if it did not change that day), yearly and monthly themes"},
 {label:"Date and time",gives:"Exact Moon sign and nakshatra, birth panchang, dasha periods, Moon chart"},
 {label:"Date, time and place",gives:"Lagna, full kundli with houses, yogas, life areas from lagna, Lal Kitab and Vastu notes"}];
const SCOPES = {complete:"Full report",month:"One month",year:"One year",transition:"Year change",general:"Basics",overall:"My chart",life:"Life areas",periods:"Major periods",remedy:"Remedy plan",phal:"Kundli Phal"};
const TIER_LABEL = {calc:"Calculated",A:"Classical text",B:"Established practice",C:"Popular belief"};
// --- reading order: what matters to the reader comes first ---
const PLAN = {snapshot:[10,"a"],questions:[15,"q"],nowperiod:[20,"b"],closing:[21,"b"],month:[22,"b"],year:[24,"b"],year2:[25,"b"],life:[30,"c"],remedies:[40,"d"],signature:[50,"e"],janmaphal:[50.5,"e"],identity:[51,"e"],numbers:[52,"e"],basics:[54,"e"],
 chart:[61,"f"],placements:[62,"f"],lords:[62.5,"f"],strength:[63,"f"],yogas:[64,"f"],elements:[65,"f"],panchang:[66,"f"],dasha:[70,"g"],sadesati:[72,"g"],evidence:[88,"h"],astro:[89,"h"],about:[90,"h"]};
// one-line summary under each chapter title (summary first: NN/g long-form formatting guidance)
const CHAPTER_LEAD = {a:"The whole report in one look.",q:"Your questions, what in your chart is behind them, and one plan to act on.",
 b:"The period you are in now and the months ahead.",c:"Each part of life and how your chart supports it.",d:"Small, free steps for the planets that matter most right now.",
 e:"Your nature, numbers and favourable basics.",f:"The chart itself, for those who want the detail.",g:"The big periods of your life from today on.",h:"How this report is made and how to read it."};
const CHAPTERS = {a:["Your snapshot","सार"],q:["Your questions","आपके सवाल"],b:["Where you are now","अभी का समय"],c:["Your life areas","जीवन के क्षेत्र"],d:["What to do","उपाय"],e:["Who you are","आपकी पहचान"],
 f:["Your chart in detail","कुंडली विवरण"],g:["Your life timeline","दशा और साढ़े साती"],h:["About this report","रिपोर्ट के बारे में"]};
// --- areas of life for month and year readings. Wording changes with what the person told us about themselves ---
const AREA_DEF = [
 {id:"love",short:"Love",key:"relation",label:{_:"Love and relationships",single:"Love and finding a partner",committed:"Love and commitment",married:"Marriage"},planets:{_:["Venus","Mars","Moon","Jupiter"]},
  lines:{_:["Closeness grows. Plan time together.","Talk openly and don't assume.","Avoid arguments on old topics. Give space."],
   single:["A good time to meet people and say yes to introductions.","Stay open, but take your time before deciding about someone.","Don't rush into or chase a connection now. Work on yourself first."],
   committed:["Good for honest talks about the future and for meeting families.","Keep small promises. Clear doubts by talking, not guessing.","Avoid ultimatums and comparing. Give the bond breathing space."],
   married:["Warmth with your spouse. Plan something together.","Share the load at home and listen first.","Keep old issues and in-law matters out of arguments. Stay patient."]}},
 {id:"work",short:"Work",key:"work",shortBy:{student:"Study",business:"Biz"},label:{_:"Work and career",student:"Studies",job:"Career and job",business:"Business",homemaker:"Home and your own plans",notworking:"Finding work"},
  planets:{_:["Saturn","Sun","Mercury","Rahu","Jupiter"],student:["Mercury","Jupiter","Sun","Saturn"],business:["Mercury","Saturn","Jupiter","Rahu","Venus"]},
  lines:{_:["Effort gets noticed. A good time to ask, present and finish.","A steady time. Finish pending tasks before starting new ones.","Go slow at work. Double-check papers and avoid ego clashes."],
   student:["Focus is strong. Take on the hard subjects and tests.","Keep a fixed study routine and revise.","Distraction is likely. Cut screen time and study in short, fixed slots."],
   business:["Good for pitching, new clients and launching offers.","Keep operations tight. Follow up on payments.","Avoid big stock, new partners and credit sales for now. Keep accounts written."],
   homemaker:["Your plans for home and for yourself move well.","Take one thing at a time and ask for help.","Don't carry everyone's load. Keep time for your own rest."],
   notworking:["A good window for applications, interviews and asking contacts.","Keep applying and build one skill meanwhile.","Replies may be slow. Keep the routine and don't lose heart."]}},
 {id:"money",short:"Money",label:{_:"Money"},planets:{_:["Jupiter","Venus","Mercury","Saturn","Rahu"]},
  lines:{_:["Inflow and savings are supported. Plan, don't splurge.","Income is steady. Keep expenses written down.","Avoid lending, new loans and impulse buys."]},
  debt:[" A good time to pay extra toward the costliest loan."," Keep every EMI on time."," Don't take a new loan to close an old one. Talk to the lender early if an EMI is tight."]},
 {id:"health",short:"Health",label:{_:"Health and routine"},planets:{_:["Sun","Mars","Saturn","Moon"]},
  lines:{_:["Energy is good. Build one habit now: a daily walk or sleeping on time.","Keep meals and sleep on time.","Energy may dip. Rest more, avoid overwork, and see a doctor for any concern."]}},
 {id:"family",short:"Family",label:{_:"Family and home"},planets:{_:["Moon","Jupiter","Venus","Mars"]},
  lines:{_:["Warmth at home. A good time for family decisions.","Listen more at home. Small matters settle with patience.","Keep words soft at home and give elders time."]},
  kids:[" Children's matters go well."," Give the children steady time."," Be patient with the children. Avoid pressure."]},
 {id:"growth",short:"Self",label:{_:"Personal growth"},planets:{_:["Jupiter","Ketu","Saturn","Mercury"]},
  lines:{_:["Thinking is clear. Good for learning, decisions and new commitments.","Take advice before big decisions. Keep learning one thing.","Delay big commitments if you can. Use the time for prayer, reading and reflection."]}}];
const FOCUS_HOUSE = {love:7,work:10,money:2,health:6,family:4,growth:9};
const PROFILE_WORD = {single:"Single",committed:"In a relationship",married:"Married",student:"Student",job:"Job",business:"Business",homemaker:"Homemaker",notworking:"Looking for work"};
// --- what each technical word means, with its source (owner, 15 Dec 2026: no keyword without its meaning, effect, remedy and expected result)
const TERMS = {
  exalted: { name: "Exalted (uchcha)", means: "the sign where a planet is at its strongest, so its good results come easily", src: "BPHS 3" },
  own: { name: "Own sign (swakshetra)", means: "a planet in a sign it rules is at home: steady and sure of itself", src: "BPHS 3" },
  debilitated: { name: "Debilitated (neecha)", means: "the sign where a planet is at its weakest, like a person working where they do not fit; its results come only with effort", src: "BPHS 3" },
  retrograde: { name: "Retrograde (vakri)", means: "seen from Earth the planet seems to move backwards; the texts give it extra motional strength (cheshta bala), and its matters come back for a second round", src: "BPHS 27" },
  combust: { name: "Combust (asta)", means: "the planet is so close to the Sun that the Sun's glare hides it, so its matters work under another's shadow", src: "BPHS 3, Surya Siddhanta 9" },
  vargottama: { name: "Vargottama", means: "the planet is in the same sign in the birth chart and in the navamsa (the D9 chart of inner strength), which steadies it like its own sign", src: "Saravali 3" },
  pushkara: { name: "Pushkara (lucky degree)", means: "a set of degrees the texts call nourishing; a planet there gets extra support", src: "Jataka Parijata 1" },
  neecha_bhanga: { name: "Neecha bhanga", means: "the fall of a debilitated planet is cancelled by other planets, so early struggle turns into a rise later", src: "Phaladeepika 7" },
  shubha_kartari: { name: "Shubha kartari", means: "good planets sit on both sides of it, like guards, and protect what it gives", src: "BPHS / Jaimini (kartari)" },
  papa_kartari: { name: "Papa kartari (hemmed in)", means: "hard planets sit on both sides of it, like scissors, and squeeze what it gives", src: "BPHS / Jaimini (kartari)" },
  afflicted: { name: "Afflicted (pidit)", means: "a hard planet sits with it or looks at it, so its matters meet friction", src: "BPHS 26" },
  hidden_house: { name: "Hidden house (dusthana)", means: "the 6th, 8th and 12th houses are the hard, hidden houses; a planet there works behind the scenes or through strain", src: "BPHS 34" },
  hard_lord: { name: "Lord of a hard house", means: "the planet rules the 6th, 8th or 12th house, so it carries that house's strain (debts, sudden turns, expenses) into what it touches", src: "BPHS 34" },
  weak: { name: "Weak (low strength)", means: "the planet scores low on the classical strength measures, so it gives less on its own", src: "BPHS 27" },
  overbright: { name: "Too strong (overbright)", means: "the planet is so strong that its traits run to excess", src: "remedy rulebook" },
  pakka_ghar: { name: "Pakka ghar (Lal Kitab)", means: "the house Lal Kitab treats as the planet's permanent home; there it stays settled and dependable", src: "Lal Kitab 1952" },
  sleeping: { name: "Sleeping planet (Lal Kitab)", means: "Lal Kitab calls a planet asleep when its sight falls on an empty house, so it gives little until it is woken", src: "Lal Kitab 1952" }
};
// Tajika year-chart yogas, as the year engine defines them (astro-engine/engine/annual.py, Tajika Neelakanthi)
const TAJ_DEF = { Ithasala: "a faster planet is closing in on a slower one, so the two join up", Ishrafa: "the faster planet has just passed the slower one, so the link is fading", Kuttha: "both planets of the link are strong",
  "Duhphali-kuttha": "the stronger of the two planets carries the link", Nakta: "a faster third planet carries the link between two planets that do not meet on their own", Yamaya: "a slower third planet gathers the link between two planets that do not meet on their own",
  "Dutthottha-davira": "both planets of the matter are weak, but a strong third planet steps in to help", Tambira: "the link forms only after a planet changes sign", Radda: "the link exists but one planet is weak",
  Manau: "Mars or Saturn blocks the link", Durupha: "both planets are weak and do not link", Kamboola: "the Moon joins the link and helps it along", Khallasara: "the Moon links to no planet", "Gairi-kamboola": "the Moon links only after it changes sign" };
