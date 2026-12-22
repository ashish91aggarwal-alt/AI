// All course text for the sample. Rules carry their source; ids refer to astro-engine/rules/corpus.
exports.PARTS = [
 {n:1,name:"Neev",sub:"Jyotish ki buniyaad",color:"#22379a",ch:[["Jyotish aur kundli banana",14],["Nau grah","60","grah"],["Barah rashiyan",30],["Barah ghar (bhav)",36],["Ghar ke swami, drishti aur yuti",24],["Grah ki taakat",18],["Har lagna ke shubh grah",28],["Nakshatra",22],["Dasha aur gochar",24],["Yog aur dosh ka cancel hona",28]]},
 {n:2,name:"Reading method",sub:"Har sawaal ke 7 kadam",color:"#7A1F2B",ch:[["7-step method",16,"method"],["Divisional chart: D9, D10, D7",14],["Poori kundli padhna",10]]},
 {n:3,name:"Consultation",sub:"Client ke asli sawaal",color:"#b0431e",ch:[["Health",16],["Match making aur shaadi",24],["Bachche",14],["Profession",22,"prof"],["Paisa, bachat aur karz",18],["Sasural aur parivar",14],["Court case aur virodhi",14],["Jadu tona, nazar aur darr",14],["Property aur vahan",12],["Padhai",12],["Videsh yatra",12]]},
 {n:4,name:"Client ke saath",sub:"Session, bhasha aur zimmedari",color:"#2f6b4f",ch:[["45 minute ka session",12],["Mushkil baat kaise kahein",8],["Privacy, fees, mana karna",8],["Safe aur saste upay",16]]},
 {n:5,name:"Practice",sub:"Abhyas aur quick guide",color:"#8a6a14",ch:[["5 practice kundli, jawab",30],["Quiz, jawab ke saath",14],["Cheat sheets",16],["Shabd-kosh aur kitabein",10]]},
];
exports.FRONT = 10;

exports.SHANI = {
 facts:[["Din","Shanivaar"],["Disha","Paschim (west)"],["Dhatu","Loha"],["Anaaj","Til"],["Mahadasha","19 saal"],["Ek rashi mein","Lagbhag 2.5 saal"]],
 intro:"Shani dheere chalne wala grah hai. Parampara mein ise mehnat, anushasan (discipline) aur sabr ka karak maante hain. Kehte hain ki iska phal der se aata hai, par tikta hai. <b>Karak</b> ka matlab hai woh grah jo kisi vishay ko darshata hai.",
 rules:["Umar aur sehat ki dekhbhal","Naukri, mazdoor aur sevak","Karz aur lambi zimmedari","Loha, tel aur kheti ke auzaar","Jod, pair, daant aur maanspeshi","Budhapa, akelapan aur sabr"],
 rel:[["Dost","Budh, Shukra"],["Sam (neutral)","Guru"],["Shatru","Surya, Chandra, Mangal"]],
 dignity:[["Uchch","Tula","Sabse majboot. 20° par sabse zyada.","up"],["Swarashi","Makar, Kumbh","Apna ghar. Shani yahan aaram se kaam karta hai.","own"],["Neech","Mesh","Sabse kamzor. Yahan sahara dhoondhna padta hai.","down"]],
 good:["Lambi mehnat karne ki taakat","Pad, vahan aur property","Group ko lead karna","Dhan, vidya aur samman"],
 hard:["Kaam mein deri aur thakan","Karz ya kisi par nirbharta","Darr aur udaasi","Sevak ya staff ka chhod jaana"],
 rule:"Agar Shani apni rashi, uchch rashi, 3rd house ya 11th house mein ho, to uski dasha pad, dhan aur samman ka sanket deti hai.",
 ruleSrc:"BPHS 47.53-56",
 caution:"Shani ko hamesha bura mat boliye. Vrishabh lagna mein Shani raja yog (bade pad ka yog) banata hai, aur Tula lagna mein bhi woh shubh grah hai.",
 cautionSrc:"BPHS 34.23-24, 34.33-34",
 remedy:"Shani mazdoor aur sevak ka karak hai, isliye unka poora paisa samay par dijiye. Shanivaar ko Shiv ji ki pooja kijiye. Skanda Purana Shani ke liye yahi pooja batata hai.",
 remedySrc:"Pehla: parampara, karak Phaladeepika 2.7 se. Doosra: Skanda Purana, Prabhasa 1.49",
 remember:"Shani deri karta hai. Deri ka matlab inkaar nahi hai.",
 drishti:"Drishti ka matlab hai grah ki nazar. Har grah apne se 7th house ko dekhta hai. Shani iske alawa 3rd aur 10th house ko bhi poori nazar se dekhta hai.",
};

exports.STEPS = [
 ["House","Sawaal kis ghar ka hai? Us ghar mein kaunsi rashi hai, aur kaunse grah use dekh rahe hain?","Profession ke liye 10th house"],
 ["House ka swami","Us rashi ka maalik grah kahan baitha hai? Woh majboot hai ya kamzor?","10th house ka swami"],
 ["Ghar mein baithe grah","Ghar ke andar kaun hai? Shubh grah aksar madad karta hai, paap grah aksar rukawat laata hai.","10th mein Shani, Mangal, Guru..."],
 ["Karak grah","Us vishay ka natural grah kaisa hai?","Kaam ke liye Budh, Surya, Guru, Shani"],
 ["Divisional chart","Kya baarik chart bhi wahi baat kehta hai?","Profession ke liye D9 aur D10"],
 ["Dasha aur gochar","Kya us ghar ka samay abhi chal raha hai?","10th ke swami ki dasha"],
];

exports.RULES = [
 {if:"10th house ka swami majboot ho, yaani apni rashi, uchch rashi ya D9 mein apni rashi mein ho",then:"kaam se naam aur pita se sukh milne ka sanket hai.",weak:"Swami Surya ke bahut paas (ast) ho, 8th house mein ho, ya janm kundli mein neech ho, aur koi shubh grah saath na de.",src:"BPHS 21.2. Kamzori: Phaladeepika 15.3"},
 {if:"10th house ka swami kamzor ya neech ho",then:"kaam mein baar-baar rukawat ka sanket hai.",weak:"Neech bhang ho. Yaani neech rashi ka swami, ya us grah ki uchch rashi ka swami, lagna ya Chandra se 1, 4, 7 ya 10 mein ho.",src:"BPHS 21.3. Cancel: Phaladeepika 7.26"},
 {if:"10th house ka swami shubh grah ke saath ya achhe ghar mein ho",then:"sarkar, bade logon ya vyapaar se lagataar laabh ka sanket hai.",weak:"Swami 6, 8 ya 12 mein ho, ya paap grah ke saath ho. Tab phal ulta ho sakta hai.",src:"BPHS 21.4. Kamzori: Phaladeepika 2.36"},
 {if:"Shani 10th house mein ho",then:"dhan, vidya aur kisi group ko lead karne ka sanket hai.",weak:"Shani ke saath paap grah ho. Tab career mein rukawat aati hai. Shubh grah saath ho to safalta milti hai.",src:"Saravali 30.83. Kamzori: Bhrigu Sutras 7.44-45"},
 {if:"10th ka swami D9 mein kisi grah ki rashi mein ho",then:"us grah se jude kaam ka sanket hai. Jaise Mangal ki rashi se dhatu ya zameen.",weak:"Kitab lagna, Chandra aur Surya mein se sabse majboot se ginti karne ko kehti hai. Teeno alag bolein to ek pesha pakka mat boliye.",src:"Phaladeepika 5.1-5.8; Brihat Jataka 10.1-3. Pesha wali line: course ki salah"},
 {if:"D10 mein 2, 6 aur 10 majboot hon",then:"naukri ka sanket hai. 3, 7 aur 11 majboot hon to apne kaam ka sanket hai.",weak:"Janm samay pakka na ho. D10 ka lagna lagbhag 12 minute mein badal jaata hai.",src:"P.V.R. Narasimha Rao, Lessons on Vedic Astrology II, p.89 (modern). Kamzori: course ki salah"},
];

exports.WORK = [["Surya","Dawai, sarkari seva, dhatu"],["Chandra","Paani ki cheezein, kheti, kapda"],["Mangal","Dhatu, zameen, hathiyar, rasoi"],["Budh","Lekhan, hisaab, clerical, jyotish"],["Guru","Padhana, salah, dharm, finance"],["Shukra","Kala, sangeet, gehne, sundarta"],["Shani","Shram, lakdi, shilp, phal-anaaj"]];

exports.WORDS = [["Lagna","Janm ke samay purab mein ugti rashi. Yahi 1st house hai."],["Swami","Kisi rashi ya house ka maalik grah."],["Shubh aur paap grah","Guru, Shukra aur badhta Chandra shubh hain. Shani, Mangal, Surya, Rahu, Ketu aur ghatta Chandra paap hain. Budh jiske saath baithe, waisa ho jaata hai."],["Uchch aur neech","Grah ki sabse majboot aur sabse kamzor rashi."],["Dasha","Kisi grah ka samay. Mahadasha badi hoti hai, antardasha uske andar chhoti."],["Gochar","Grah aaj aasman mein kahan hai."],["Kendra","1st, 4th, 7th aur 10th house."],["D9 aur D10","Janm kundli se bane baarik chart."],["Karak","Kisi vishay ka natural grah."],["BPHS","Brihat Parashara Hora Shastra. “BPHS 21.3” yaani chapter 21, shlok 3 (Santhanam edition)."]];
