process.env.L2_DATA=require.resolve("../practice/data.json");
module.exports=M=>({...require("../en/facts")(M),...require("../practice-people")("en")(M)});
