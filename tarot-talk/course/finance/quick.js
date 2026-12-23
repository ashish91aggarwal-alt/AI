// Tables that only the quick notes use. Everything else comes from facts.js.
module.exports=(lang)=>M=>{const D=require("./facts")(M),pg=require(`./${lang}/pages.json`),T=lang==="hi"?require("./words-hi"):require("./words-en"),row=a=>"| "+a.join(" | ")+" |";
 D.bookpages=()=>[row(T.qpHead),...T.qp.map(([what,here,ch])=>row([what,here,ch.map(c=>`${c} (${T.page} ${pg[c]})`).join(", ")]))];
 D.lordquick=()=>[row(T.lqHead),...T.lq.map((x,i)=>row([i+1,...x]))];
 return D;};
