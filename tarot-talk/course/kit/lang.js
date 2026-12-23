// Every fixed word the builder itself prints, in English and in Hinglish, plus the names used on charts.
const SIGN="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const EN={code:"en",signs:SIGN,planets:{Sun:"Sun",Moon:"Moon",Mars:"Mars",Mercury:"Mercury",Jupiter:"Jupiter",Venus:"Venus",Saturn:"Saturn",Rahu:"Rahu",Ketu:"Ketu"},
 box:{rule:"Rule",tip:"Tip",example:"Example",caution:"Caution",remedy:"Remedy",remember:"Remember",picture:"Picture it like this"},
 weak:{"~~":"When this is weaker","~+":"When this is better","~!":"Please note","~n":"Note"},
 quiz:"Check yourself",answers:"Answers",source:"Source",level:"Level",chapter:"Chapter",after:"After this level you will be able to",can:"After this chapter you will be able to",page:"page",volume:"Volume",volpage:"page {p} of Volume {v}",later:"a later page",cont:"continued",lesson:"Full lesson",contents:"Contents",
 num:"The number in each box is the",capSign:"sign",capHouse:"house",capCount:"count from the planet",rising:"Rising sign",years:"years",
 scale:[["High","All three votes say yes."],["Medium","Two votes say yes."],["Low","One vote or no vote says yes."]],
 halves:["Sun's half","Moon's half"],sky:"Earth (we are here)",east:"East",west:"West",horizon:"The sign rising here at the time of birth is the rising sign",newMoon:"New Moon",fullMoon:"Full Moon",waxing:"Growing Moon →",waning:"Shrinking Moon →",naks:["27 nakshatras","12 signs"],
 body:["Head","Face and throat","Arms and shoulders","Chest","Upper belly","Waist and intestines","Lower belly","Private parts","Thighs","Knees","Calves and ankles","Feet"],house:"House",
 practice:{sheet:"Sheet",what:"What you practise",level:"Level",time:"Time",min:"minutes",learn:"Learn first",chapter:n=>`Chapter${/[, ]/.test(n)?"s":""} ${n.replace(/, (\d+)$/," and $1")}`,answer:"Answers",date:"Date",name:"Name",points:"Points",easy:"Easy",medium:"Medium",hard:"Hard",form:"Blank form"}};
const HI={...EN,code:"hi",planets:{Sun:"Surya",Moon:"Chandra",Mars:"Mangal",Mercury:"Budh",Jupiter:"Guru",Venus:"Shukra",Saturn:"Shani",Rahu:"Rahu",Ketu:"Ketu"},
 box:{rule:"Rule",tip:"Tip",example:"Example",caution:"Dhyan rakhiye",remedy:"Remedy",remember:"Yaad rakhiye",picture:"Aise samjhiye"},
 weak:{"~~":"Yeh kab kam lagta hai","~+":"Yeh kab behtar hota hai","~!":"Dhyan rakhiye","~n":"Note"},
 quiz:"Khud check kijiye",answers:"Answers",after:"Is level ke baad aap yeh kar payenge",can:"Is chapter ke baad aap yeh kar payenge",later:"aage ke page",volpage:"Volume {v} ke page {p}",cont:"aage",lesson:"Poora lesson",
 num:"Har box ka number =",capSign:"sign",capHouse:"house",capCount:"planet se ginti",rising:"Lagna",years:"saal",
 scale:[["High","Teeno votes haan bolte hain."],["Medium","Do votes haan bolte hain."],["Low","Ek ya koi vote haan nahi bolta."]],
 halves:["Surya ka half","Chandra ka half"],sky:"Earth (hum yahan hain)",horizon:"Birth ke time yahan jo sign ug raha hai, wahi Lagna (rising sign) hai",waxing:"Badhta Chandra →",waning:"Ghatta Chandra →",
 body:["Sir","Face aur gala","Arms aur shoulders","Chest","Upper pet","Kamar aur intestines","Lower pet","Private parts","Thighs","Knees","Calves aur ankles","Feet"],
 practice:{...EN.practice,what:"Kya practice hogi",min:"minutes",learn:"Pehle seekhiye",chapter:n=>`Chapter ${n.replace(/, (\d+)$/," aur $1")}`,date:"Date",form:"Khaali form"}};
module.exports={en:EN,hi:HI};
