process.env.L2_DATA=require.resolve("../practice/data.json");
module.exports=M=>({...require("../hi/facts")(M),...require("../practice-people")("hi")(M)});
