// Saves the first page of every chapter of the full book, so that the quick notes and the practice book can point to it.
// Usage: node ../kit/make.js en | node pages.js en
const fs=require("fs"),f=__dirname+"/pages.json",J=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{},t=fs.readFileSync(0,"utf8");
process.stdout.write(t);J[process.argv[2]]=Object.fromEntries(t.match(/chapters start (.+)/)[1].trim().split(" ").map(x=>x.split(":").map(Number)));fs.writeFileSync(f,JSON.stringify(J));
