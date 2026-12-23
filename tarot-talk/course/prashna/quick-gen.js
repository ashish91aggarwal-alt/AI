// Macros of the quick notes. The page numbers of the full book come from pages-<lang>.json, which build.sh writes after the full book is made.
const fs=require("fs");
module.exports=K=>{const f=`${__dirname}/pages-${K.hi?"hi":"en"}.json`,P=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};
 return {ref(...c){return [`**${K.t("Full book","Full book")}:** ${c.map(n=>K.t(`Chapter ${n}, page ${P[n]}`,`Chapter ${n}, page ${P[n]}`)).join("; ")}.`];}};};
