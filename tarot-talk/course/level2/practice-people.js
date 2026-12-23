// The table of the made-up people of the practice book.
const B=require("./practice/people.json"),C=require("./practice/charts.json");
const MON="January February March April May June July August September October November December".split(" "),SG=require("../kit/lang").en.signs;
module.exports=lang=>M=>({people:()=>{const t=(e,h)=>lang==="hi"?h:e,row=M.row;return [row([t("Person","Client"),t("Date of birth","Birth date"),t("Time","Time"),t("Place","Jagah"),t("Rising sign","Lagna"),t("Moon sign","Moon sign")]),...Object.entries(B).filter(([k])=>k[0]!=="_").map(([k,b])=>row([k[0].toUpperCase()+k.slice(1),`${b[2]} ${MON[b[1]-1]} ${b[0]}`,`${b[3]}:${String(b[4]).padStart(2,"0")}`,b[7],M.R[SG.indexOf(C[k].lagna.sign)],M.R[SG.indexOf(C[k].planets[1].sign)]]))];}});
