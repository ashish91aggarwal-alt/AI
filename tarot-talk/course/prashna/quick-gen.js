// Macro of the quick guide: the title of a topic comes from the full book, and everything else is printed by %guide of the kit.
const fs=require("fs");
module.exports=K=>{const lang=K.hi?"hi":"en",D=`${__dirname}/src/${lang}/`,T={};
 for(const x of fs.readdirSync(D).filter(x=>/\.txt$/.test(x)))for(const m of fs.readFileSync(D+x,"utf8").matchAll(/^@ch (\d+) \| ([^|]+?) \|/gm))T[m[1]]=m[2];
 return {title(n){if(!T[n])throw Error("no chapter "+n);return [`@sec ${T[n]}`];}};};
