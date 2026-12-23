// Tables that only the quick notes use. Everything else comes from facts.js.
const fs=require("fs");
module.exports=(lang)=>M=>{const D=require("./facts")(M),pg=require(`./${lang}/pages.json`),T=lang==="hi"?require("./words-hi"):require("./words-en"),row=a=>"| "+a.join(" | ")+" |";
 D.bookpages=()=>[row(T.qpHead),...T.qp.map(([what,here,ch])=>row([what,here,ch.map(c=>`${c} (${T.page} ${pg[c][1]})`).join(", ")]))];
 D.lordquick=()=>[row(T.lqHead),...T.lq.map((x,i)=>row([i+1,...x]))];
 // the contents table of the topics: page here (topics.json, written by pages.py) and page of the full lesson (pages.json, written by the build of the main book)
 D.topicpages=()=>{const f=`${__dirname}/${lang}-quick/topics.json`,here=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{},name=c=>fs.readFileSync(`${__dirname}/${lang}/${String(c).padStart(2,"0")}.txt`,"utf8").match(/^@ch \d+ \| ([^|]+)/m)[1].trim();
  return [row(T.tpHead),...Array.from({length:30},(_,i)=>i+1).map(c=>row([name(c),here[c]||0,`${c} (${T.page} ${pg[c][1]})`])),row([T.tpMore[0],here.set||0,`30 (${T.page} ${pg[30][1]})`]),row([T.tpMore[1],here[32]||0,`32 (${T.page} ${pg[32][1]})`])];};
 return D;};
