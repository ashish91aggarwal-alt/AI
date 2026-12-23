// The one place for every Lal Kitab fact in this course: tables, the rules a chart is checked with, and the drawings.
// Used by en/ and hi/ through their facts.js and comps.js. Sources are named in the chapters that print these tables.
const fs=require("fs"),path=require("path");
const P9="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split(" ");
const OWNER=[0,"Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"];
const FIXED={Sun:[1],Moon:[4],Mars:[3,8],Mercury:[7],Jupiter:[2,5,9,11],Venus:[7],Saturn:[8,10],Rahu:[12],Ketu:[6]};
const BEST={Sun:[1],Moon:[2],Mars:[10],Mercury:[6],Jupiter:[4],Venus:[12],Saturn:[7],Rahu:[3,6],Ketu:[9,12]};
const LOW={Sun:[7],Moon:[8],Mars:[4],Mercury:[12],Jupiter:[10],Venus:[6],Saturn:[1],Rahu:[9,12],Ketu:[3,6]};
const REL={Sun:["Jupiter Mars Moon","Venus Saturn Rahu"],Moon:["Sun Mercury","Rahu Ketu"],Mars:["Sun Moon Jupiter","Mercury Ketu"],Mercury:["Sun Venus Rahu","Moon"],Jupiter:["Sun Mars Moon","Venus Mercury"],Venus:["Saturn Mercury Ketu","Sun Moon Rahu"],Saturn:["Mercury Venus Rahu","Sun Moon Mars"],Rahu:["Mercury Saturn Ketu","Sun Venus Mars"],Ketu:["Venus Rahu","Moon Mars"]};
const LOOK={1:[7],2:[6],3:[9,11],4:[10],5:[9],6:[12],8:[2]},GRADE={1:"full",4:"full",3:"half",5:"half",2:"quarter",6:"quarter",8:"quarter"};
const WAKER=[0,"Mars","Moon","Mercury","Moon","Sun","Rahu","Venus","Moon","Jupiter","Saturn","Jupiter","Ketu"];
const AGE={Jupiter:16,Sun:22,Moon:24,Venus:25,Mars:28,Mercury:34,Saturn:36,Rahu:42,Ketu:48};
const CYCLE=[["Saturn",6],["Rahu",6],["Ketu",3],["Jupiter",6],["Sun",2],["Moon",1],["Venus",3],["Mars",6],["Mercury",2]];
const THIRD={Jupiter:"Ketu Jupiter Sun",Sun:"Sun Moon Mars",Moon:"Jupiter Sun Moon",Venus:"Mars Venus Mercury",Mars:"Mars Saturn Venus",Mercury:"Moon Mars Jupiter",Saturn:"Rahu Mercury Saturn",Rahu:"Mars Ketu Rahu",Ketu:"Saturn Rahu Ketu"};
const MINOR=[7,4,9,10,11,3,2,5,6,12,1,8];
// doubtful cells named in the 1940 book: planet, house, the planet whose remedy is done
const HELP=[["Jupiter",6,"Ketu"],["Jupiter",7,"Moon"],["Mars",4,"Moon"],["Mars",6,"Saturn"],["Mercury",10,"Saturn"],["Mercury",12,"Ketu"],["Saturn",6,"Rahu"],["Saturn",9,"Jupiter"],["Rahu",1,"Sun"],["Rahu",7,"Saturn"],["Ketu",4,"Jupiter"],["Ketu",10,"Mars"]];
const MADE=[["Jupiter","Sun Venus"],["Sun","Mercury Venus"],["Moon","Sun Jupiter"],["Venus","Rahu Ketu"],["Mars","Sun Mercury","good"],["Mars","Sun Saturn","bad"],["Mercury","Jupiter Rahu"],["Saturn","Venus Jupiter","ketu"],["Saturn","Mars Mercury","rahu"],["Rahu","Mars Saturn","high"],["Rahu","Sun Saturn","low"],["Ketu","Venus Saturn","high"],["Ketu","Moon Saturn","low"]];
// debts: key, planet that suffers, its houses, the planets that cause it there
const DEBT=[["anc","Jupiter",[2,5,9,12],"Venus Mercury Rahu"],["self","Sun",[5],"Venus Saturn Rahu Ketu"],["mother","Moon",[4],"Ketu"],["wife","Venus",[2,7],"Sun Moon Rahu"],["kin","Mars",[1,8],"Mercury Ketu"],["sister","Mercury",[3,6],"Moon"],["cruel","Saturn",[10,11],"Sun Moon Mars"],["unborn","Rahu",[12],"Sun Venus Mars"],["divine","Ketu",[6],"Moon Mars"]];
const YT=JSON.parse(fs.readFileSync(__dirname+"/year-table.json"));
const row12=y=>YT[y].slice(0,12);
const teva=c=>{const o={};c.planets.forEach(p=>o[p.name]=p.house);return o;};
const at=(T,h)=>P9.filter(p=>T[p]===h);
const yearly=(T,y)=>Object.fromEntries(P9.map(p=>[p,row12(y)[T[p]-1]]));
const monthly=(Y,m)=>{const s=Y.Sun;return Object.fromEntries(P9.map(p=>[p,((Y[p]-s+m-1)%12+12)%12+1]));};
const marks=(p,h)=>[OWNER[h]===p||(p==="Ketu"&&h===6)||(p==="Rahu"&&h===12)?"own":0,FIXED[p].includes(h)?"fixed":0,BEST[p].includes(h)?"best":0,LOW[p].includes(h)?"low":0].filter(Boolean);
const rel=(a,b)=>a===b?"self":REL[a][0].split(" ").includes(b)?"friend":REL[a][1].split(" ").includes(b)?"enemy":"equal";
const lookers=h=>Object.keys(LOOK).filter(k=>LOOK[k].includes(h)).map(Number);
// house 8 does not look back when the Sun, the Moon or Jupiter sits in it
const shut=T=>["Sun","Moon","Jupiter"].some(p=>T[p]===8);
const seers=(T,h)=>lookers(h).filter(x=>at(T,x).length&&!(x===8&&shut(T)));
// awake test: fixed house, or a planet in a house it looks at, or (houses 7 and 9 to 12) a planet that looks at it
function awake(T,p){const h=T[p];if(FIXED[p].includes(h))return "fixed";if(h===8&&shut(T))return "";if(LOOK[h])return LOOK[h].some(x=>at(T,x).length)?"sees":"";return seers(T,h).length?"seen":"";}
const houseAwake=(T,h)=>at(T,h).length?"full":seers(T,h).length?"seen":"";
function type(T){const k=[1,4,7,10].flatMap(h=>at(T,h)),r=[];
 if(!k.length||k.every(p=>["Saturn","Rahu","Ketu"].includes(p))||(k.length===1&&k[0]==="Mercury"))r.push("minor");
 const t=at(T,10);if(t.some(a=>t.some(b=>a!==b&&rel(a,b)==="enemy")))r.push("blind");
 if(T.Sun===4&&T.Saturn===7)r.push("half");
 const rk=T.Rahu===4||T.Ketu===4||T.Rahu===T.Moon||T.Ketu===T.Moon,s=T.Saturn===11||T.Saturn===T.Jupiter;if(rk&&s)r.push("pious");else if(rk||s)r.push("part");return r;}
const debts=T=>DEBT.map(([k,o,hs,by])=>({k,o,hs,by,hit:hs.includes(T[o])&&!(0)?[]:by.split(" ").filter(p=>hs.includes(T[p])).map(p=>[p,T[p]])})).filter(d=>d.hit.length);
const made=T=>MADE.filter(([p,ab])=>{const [a,b]=ab.split(" ");return T[a]===T[b];});
const companions=T=>{const r=[];const home=p=>new Set([...FIXED[p],...BEST[p],...[...Array(12).keys()].map(i=>i+1).filter(h=>OWNER[h]===p)]);
 P9.forEach((a,i)=>P9.slice(i+1).forEach(b=>{if(T[a]!==T[b]&&home(a).has(T[b])&&home(b).has(T[a]))r.push([a,b]);}));return r;};
// search order for the fortune planet: exalted, own or fixed planets first, then the houses in the book's order
const FORT=[1,7,4,10,9,3,11,5,2,6,12,8];
module.exports={shut,seers,P9,OWNER,FIXED,BEST,LOW,REL,LOOK,GRADE,WAKER,AGE,CYCLE,THIRD,MINOR,HELP,MADE,DEBT,YT,row12,teva,at,yearly,monthly,marks,rel,lookers,awake,houseAwake,type,debts,made,companions,FORT};
if(require.main===module){const C=JSON.parse(fs.readFileSync(__dirname+"/../basic/charts.json"));
 for(const n of process.argv.slice(2).length?process.argv.slice(2):Object.keys(C)){const T=teva(C[n]);
  console.log("\n"+n,P9.map(p=>p.slice(0,3)+T[p]+":"+marks(p,T[p]).join("+")+(awake(T,p)?"":"(asleep)")).join(" "),"| type",type(T).join(),"| debts",debts(T).map(d=>d.k+":"+d.hit.map(x=>x[0].slice(0,3)+x[1])).join(" "),"| made",made(T).map(m=>m.join("=")).join("; "),"| comp",companions(T).join(" "),"| sleeping houses",[...Array(12)].map((_,i)=>i+1).filter(h=>!houseAwake(T,h)).join());}}
