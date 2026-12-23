// Hinglish words of lib.js. Everything that is not named here stays as in English.
module.exports=EN=>({
 cond:"Agar yeh condition hai{36}",mean:"To matlab yeh hai",good:"Achhi side",care:"Hurdle",adv:"Advice",say:"Client ke liye ek line",kw:"Short mein",
 love:"Question love ke baare mein hai",work:"Question kaam ke baare mein hai",money:"Question paise ke baare mein hai",home:"Question ghar ke baare mein hai",who:"Card kisi insaan ko dikhata hai",
 well:"Neighbours help karte hain",ill:"Neighbours opposite hain",rev:"Card reversed hai",
 pS:p=>`Birth chart mein ${p} strong hai.`,pW:p=>`Birth chart mein ${p} weak hai.`,pD:p=>`${p} ki dasha chal rahi hai.`,
 sS:s=>`Lagna ya Chandra ${s} mein hai.`,sW:p=>`Is sign ka lord ${p} weak hai.`,sD:s=>`Dasha planet ${s} mein hai.`,
 eS:e=>`Teen ya zyada planets ${e} signs mein hain.`,eW:e=>`Koi planet ${e} sign mein nahi hai.`,eD:e=>`Dasha planet ${e} sign mein hai.`,
 zS:"Lagna, Chandra ya Surya is card ke zone mein hai.",zW:"Koi planet is card ke zone mein nahi hai.",zD:"Dasha planet is card ke zone mein hai.",
 g:{if:"Agar yeh ho",then:"To iska matlab",pts:"Points",mark:{"+":"Zyada asar","~":"Kam asar",x:"Cancel","!":"Dhyan rakhiye"},parts:(s,a,b,c)=>`**Client ka koi planet ${s} mein hai:** 0 se 10 degrees ke liye ${a}, 10 se 20 degrees ke liye ${b}, aur 20 se 30 degrees ke liye ${c} is card ke saath padhiye.`,kw:"Key words",cond:"Conditions aur unke matlab",spec:"Special combinations",cards:"Is chapter ke cards",ch:"Chapter",pg:"page",love:"Love",work:"Kaam",money:"Paisa",home:"Ghar",well:"Neighbours help karte hain",ill:"Neighbours opposite hain",rev:"Reversed",up:"Jab support bada ho",dn:"Jab pressure bada ho"},
 nx:n=>`${n} ke saath`,legend:"Sources: core, neighbours aur insaan ke liye Book T; reversed card ke liye Waite; topics, chart aur pairs ke liye modern practice.",elcards:e=>`${e} ka ace aur court cards`,inpart:d=>`Client ka koi planet ${d} mein hai`,speaks:n=>`${n} is card ke saath padha jaata hai.`,hlist:p=>`Yeh card aur ${p} ka house`,decs:"Is card ke number cards",suith:(s,n,h)=>`House ${n}, ${h}: ${s} card`,
 two:(a,b,p,q)=>`${a} aur ${b}, ya dasha mein ${p} aur ${q}`,twice:p=>`Mahadasha aur antardasha dono ${p} ki hain`,together:a=>a.join(" aur "),
 pairnote:", special pair",mainnote:", main card",whyup:"Paas mein same element ka card hai.",whydn:"Paas mein opposite element ka card hai.",lordup:"Is card ke liye jo strength chahiye, woh insaan mein hai.",lorddn:"Is card ko use karne ke liye insaan ko support chahiye.",dashaon:"Is card ka topic is period mein active hai.",wh:["Spread mein yeh hai","Matlab","Points"],sup:"Support",pre:"Pressure",the:p=>p,thel:p=>p,
 f:{planet:"Planet",sign:"Sign",part:"Sign ka part",lord:"Sign ka lord",state:"Is sign mein planet",element:"Element",number:"Number",kind:"Type",zone:"Zone",title:"Purana title",cards:"Andar ke number cards",seat:"Kiski seat"},
 dig:{exalted:"exalted",own:"apna sign",friend:"friend ka sign",neutral:"neutral sign",enemy:"enemy ka sign",debilitated:"debilitated"},
 deg:(a,b,s)=>`${s} ke ${a} se ${b} degrees`,zone:(a,b)=>`20 degrees ${a} se 20 degrees ${b} tak`,quarter:"Zodiac mein koi zone nahi",
 h:{...EN.h,word:"Short mein",first:"0 se 10 degrees",second:"10 se 20 degrees",third:"20 se 30 degrees",three:"Teen number cards",own:"Planet card",list:"Card aur uski key",mean:"Matlab",dig:"Sign mein planet ki condition",pc:"Cards ka pair",from:"Kahan se",to:"Kahan tak",twop:"Planets"},
 // translate.py copies %tick and %marks lines from the English pages unchanged; gen.js puts these words in
 fixed:{"You said that there is no guarantee.":"Aapne bataya ki guarantee nahi hai.","You made the question clear.":"Aapne question saaf kiya.","You named the good side first.":"Aapne pehle achhi side batayi.","You created no fear.":"Aapne darr paida nahi kiya.","You gave one step.":"Aapne ek step diya.","You asked how the client feels.":"Aapne poochha ki client kaisa mehsoos kar raha hai.","Rising sign":"Lagna"},
 hub:["36 parts","10 degrees har ek"],lagna:"Lagna",as:(p,l)=>`${p} (sign ke lord ${l} ka card)`,rk:"Apna koi card nahi",and:" aur ",upto:"se",inn:(d,s)=>`${s} ke ${d} degrees`
});
