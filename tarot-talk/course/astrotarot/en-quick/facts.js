module.exports=M=>{const L=require("../lib")("en"),fs=require("fs"),f=__dirname+"/../charts.json";if(fs.existsSync(f))L.people(JSON.parse(fs.readFileSync(f)));return L.D;};
