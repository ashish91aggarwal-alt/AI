// node year.js rohan 31 : the yearly chart, the month in which each planet of the year shows, for checking the text of the course
const L=require("./lk"),C=JSON.parse(require("fs").readFileSync(__dirname+"/../basic/charts.json"));
const [,,n,y]=process.argv,T=L.teva(C[n]),Y=L.yearly(T,+y),s=p=>p.slice(0,3);
console.log("birth",L.P9.map(p=>s(p)+T[p]).join(" "));console.log("year",y,L.P9.map(p=>s(p)+Y[p]+(L.marks(p,Y[p]).join("+")?":"+L.marks(p,Y[p]).join("+"):":"+L.rel(p,L.OWNER[Y[p]]))+(L.awake(Y,p)?"":"*asleep")).join(" "));
for(let m=1;m<=12;m++)console.log("month",m,L.P9.map(p=>s(p)+L.monthly(Y,m)[p]).join(" "));
