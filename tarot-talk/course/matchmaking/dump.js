const M=require("../kit/master")("en",JSON.parse(require("fs").readFileSync("score.json")));Object.assign(M.DATA,require("./facts.js")("en")(M));
for(const k of process.argv.slice(2))console.log("== "+k+"\n"+M.DATA[k]().join("\n"))
