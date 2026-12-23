// Writes the chapter with the client consultations: consult/en.txt and consult/hi.txt become en/44.txt and hi/44.txt.  Usage: node build.js en|hi, then cond/build.js, which fills the weighing tables.
// Blocks:  === name house house year | who | first question    then one letter or number in a line of its own (or in front of the text):
// C skills  > opening  1 ask  2 make  K text beside the birth chart  D the Lal Kitab chart  V marks || text  3 condition  4 fortune  5 houses  W weighing tables  6 periods  P  7 year  Y marks || c  G transits  8 together  9 Q "question" :: "answer"  10 remedy  R name :: why (from the set)  L letter  ? practice  X mistake  O point
const fs=require("fs"),path=require("path"),lang=process.argv[2]||"en",hi=lang==="hi",t=(e,h)=>hi?h:e;
const src=fs.readFileSync(path.join(__dirname,lang+".txt"),"utf8"),[head,...blocks]=src.split(/^=== /m),out=[head.trim()];
const STEP={1:["ask"],2:["make"],3:["read",t("The condition of each planet","Har planet ki condition")],4:["luck",t("The planet of fortune","Fortune planet")],5:["houses",t("Weigh the houses of the question","Question ke houses ka weight nikaaliye")],6:["dasha",t("Main period and inner period","Main period aur andar ka part")],7:["gochar",t("The yearly chart and the transits","Yearly chart aur transits")],8:["weigh",t("Put the answers together","Saare answers saath rakhiye")],9:["answer"],10:["remedy",t("One habit and one remedy","Ek habit aur ek remedy")]};
for(const b of blocks){const [h,...ls]=b.trimEnd().split("\n"),[a,who,q]=h.split(" | "),[n,h1,h2,yr]=a.split(" ");out.push(`@client ${n} | ${who} | ${q}`);const late=[];let skills="",open="";
 for(const l of ls){const m=l.match(/^(10|[1-9CKDVWPYGLQXOR>?])(?: (.*))?$/),k=m&&m[1],x=m&&m[2]||"";
  if(!m){out.push(l);continue;}
  if(k==="C"){skills=x;continue;}if(k===">"){open=x;continue;}
  if(STEP[k]&&!x){const [s,ti]=STEP[k];out.push(`%step ${s}${ti?" | "+ti:""}`);
   if(k==="1")out.push(">> "+open,`!tip ${t("You practise this here","Yahan aap yeh practice karte hain")}: ${skills}.`);
   if(k==="2")out.push(`### ${t("The birth chart","Birth chart")}`,`%data made_${n}`);
   if(k==="3")out.push(`%data teva_${n}`);if(k==="4")out.push(`%data fortune_${n}`);if(k==="6")out.push(`%data periods_${n}`);continue;}
  if(k==="K")out.push(`%kundli s=250 chart=${n} || ${x}`);
  else if(k==="D")out.push(`### ${t("The Lal Kitab chart","Lal Kitab chart")}`,x||t("Leave every planet in its house. Erase the numbers of the signs, and write 1 to 12 in the fixed order.","Har planet ko uske house mein rehne dijiye. Signs ke number mitaiye, aur fixed order mein 1 se 12 likhiye."));
  else if(k==="V")out.push(`%teva who=${n} s=260 hl=${x}`);
  else if(k==="W")for(const z of [h1,h2])out.push(`#### ${t("House","House")} ${z}`,`%% weigh ${n} ${z}`,"%% end weigh");
  else if(k==="P")out.push(x);
  else if(k==="Y")out.push(`### ${t("The yearly chart","Yearly chart")}`,`%pair who=${n} c1=${t("Birth","Birth")} y2=${yr} c2=${t("Running_year","Saal")}_${yr}`,`%data years_${n}`);
  else if(k==="G")out.push(`### ${t("The transits from the Moon","Chandra se transits")}`,`%data transits_${n}`,"^ Kalaprakasika, Chapter 36. Phaladeepika, Chapter 26");
  else if(k==="L")out.push("%step close",`!example ${x}`.trim());
  else if(k==="Q")out.push("!ask "+x.replace(/^"|"$/g,"").replace('" :: "'," :: "));
  else if(k==="R")out.push("%pick "+x);
  else if(k==="?")out.push("?? "+x);else if(k==="X")late.push("!mistake "+x);else if(k==="O")late.push("!point "+x);
  else throw Error(n+": "+l);}
 out.push(...late);}
fs.writeFileSync(path.join(__dirname,"..",lang,"44.txt"),out.join("\n").replace(/!example\n"/g,'!example "')+"\n");console.log(lang,blocks.length,"clients");
