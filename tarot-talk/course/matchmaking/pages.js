// Saves the first page of every chapter of the full book, so that the quick notes and the practice book can point to it.
// Usage: node ../kit/make.js en | node pages.js en
// The quick notes also keep the first page of their own sections: node ../kit/make.js en-quick | node pages.js en-quick (build twice when a section has moved)
const fs=require("fs"),f=__dirname+"/pages.json",J=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{},t=fs.readFileSync(0,"utf8");
process.stdout.write(t);const d=process.argv[2];
if(/-quick$/.test(d)){const b=JSON.parse(fs.readFileSync(__dirname+"/"+d+"/book.json")),h=fs.readFileSync(__dirname+"/out/"+b.file+".html","utf8").split('<section class="page').slice(1);J[d]=h.flatMap((s,i)=>/<h1/.test(s)?[i+1]:[]).slice(2);}
else J[d]=Object.fromEntries(t.match(/chapters start (.+)/)[1].trim().split(" ").map(x=>x.split(":").map(Number)));
fs.writeFileSync(f,JSON.stringify(J));
