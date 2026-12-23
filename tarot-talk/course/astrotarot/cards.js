// The 78 cards: links to planets, signs and parts of signs (Golden Dawn, Book T, 1888). Everything else is worked out from this file.
const fs=require("fs");
const SIGNS="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" ");
const SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split(" ");
const MP={Mercury:"M1",Moon:"M2",Venus:"M3",Jupiter:"M10",Mars:"M16",Sun:"M19",Saturn:"M21"};           // planet cards
const MS=["M4","M5","M6","M7","M8","M9","M11","M13","M14","M15","M17","M18"];                             // sign cards, Aries to Pisces
const ME={air:"M0",water:"M12",fire:"M20"};                                                              // element cards
const SUIT={W:0,P:1,S:2,C:3},SUITS="WPSC";                                                               // fire, earth, air, water: the same order as the signs
const CHALD="Mars Sun Venus Mercury Moon Saturn Jupiter".split(" ");                                      // order of the planets over the 36 parts
const DEC=[...Array(36).keys()].map(i=>{const s=Math.floor(i/3),k=i%3,m=s%3;return {i,sign:s,part:k,planet:CHALD[i%7],code:SUITS[s%4]+(m*3+2+k)};});
const decan=lon=>DEC[Math.floor(((lon%360)+360)%360/10)];
const COURT={};// a queen rules around a movable sign, a king around a fixed sign, a knight around a dual sign, from 20 degrees of the sign before
SIGNS.forEach((_,s)=>{COURT[SUITS[s%4]+"QKN"[s%3]]=s;});
const court=lon=>{const s=Math.floor((((lon+10)%360)+360)%360/30);return Object.keys(COURT).find(k=>COURT[k]===s);};
const EX={Sun:0,Moon:1,Mars:9,Mercury:5,Jupiter:3,Venus:11,Saturn:6};
const FR={Sun:"Moon Mars Jupiter",Moon:"Sun Mercury",Mars:"Sun Moon Jupiter",Mercury:"Sun Venus",Jupiter:"Sun Moon Mars",Venus:"Mercury Saturn",Saturn:"Mercury Venus"};
const EN={Sun:"Venus Saturn",Moon:"",Mars:"Mercury",Mercury:"Moon",Jupiter:"Mercury Venus",Venus:"Sun Moon",Saturn:"Sun Moon Mars"};
const dig=(p,s)=>EX[p]===s?"exalted":EX[p]===(s+6)%12?"debilitated":LORD[s]===p?"own":FR[p].split(" ").includes(LORD[s])?"friend":EN[p].split(" ").includes(LORD[s])?"enemy":"neutral";
const el=c=>{const s=c[0];if(s!=="M")return SUIT[s];const k=MS.indexOf(c);if(k>=0)return k%4;return {M0:2,M12:3,M20:0}[c]??null;};   // 0 fire, 1 earth, 2 air, 3 water; planet cards have no element in Book T
// neighbours: the same element makes a card stronger, fire and water or air and earth weaken each other, all other pairs are friends
const pair=(a,b)=>{const x=el(a),y=el(b);if(x===null||y===null)return "planet";if(x===y)return "same";return (x+y===3)?"against":"friend";};
const text=lang=>{const T={};for(const f of ["major","minor","court"]){let c=null,p=`${__dirname}/data/${f}.${lang}.txt`;if(!fs.existsSync(p))continue;for(const l of fs.readFileSync(p,"utf8").split("\n")){if(l[0]==="#")T[c=l.slice(1).trim()]={};else{const m=l.match(/^(\w+): (.*)$/);if(m)T[c][m[1]]=m[1]==="x"?m[2].split(" | ").map(x=>{const i=x.indexOf("=");return [x.slice(0,i),x.slice(i+1)];}):m[2];}}}return T;};
const ALL=[...Array(22).keys()].map(i=>"M"+i).concat(...["W","C","S","P"].map(s=>[...Array(10).keys()].map(i=>s+(i+1)).concat([s+"P",s+"N",s+"Q",s+"K"])));
const lon=p=>SIGNS.indexOf(p.sign)*30+p.deg;
module.exports={SIGNS,LORD,SEVEN,MP,MS,ME,SUIT,SUITS,CHALD,DEC,decan,COURT,court,dig,el,pair,text,ALL,lon,EX};
if(require.main===module){console.log(DEC.map(d=>`${d.code} ${d.planet} ${SIGNS[d.sign]} ${dig(d.planet,d.sign)}`).join("\n"));console.log(COURT);console.log(pair("W1","C1"),pair("S1","P1"),pair("W1","P1"),pair("W1","S1"),pair("C1","S1"),pair("C1","P1"));}
