// Weighing of the condition lists in Western charts. The lists stand in the chapters ("%list love-ruler"), their codes in codes.json, the charts in west.json.
// Codes: P or R7 (ruler of house 7), several with commas mean "one of them".
//   P@7,8 house   P%5,8 sign   P^ angle within 8 degrees   P^MC   P=own,exalted,detriment,fall,retro,combust,strong,weak
//   P+Q together   P~Q easy   P!Q hard   P*Q any aspect (Q may be Asc or MC, orb 3)   H7=0  H7>2 number of planets   C7%1,4 sign on the cusp   E.Water=0   & and |
const fs=require("fs"),path=require("path");
const RUL="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" "),TEN="Sun Moon Mercury Venus Mars Jupiter Saturn Uranus Neptune Pluto".split(" ");
const gap=(a,b)=>Math.abs(((a-b+540)%360)-180);
function name(c,x){const m=x.match(/^R(\d+)$/);return m?RUL[c.cusps[m[1]-1].sign-1]:x;}
function kind(c,a,b){if(a===b)return null;if(["Asc","MC"].includes(b)){const g=gap(c.planets[a].lon,c.angles[b].lon);return g<=3?"+":[60,120].some(z=>Math.abs(g-z)<=3)?"~":[90,180].some(z=>Math.abs(g-z)<=3)?"!":null;}
 const q=c.aspects.find(z=>z.a===a&&z.b===b||z.a===b&&z.b===a);return q?{conjunction:"+",trine:"~",sextile:"~",square:"!",opposition:"!"}[q.type]:null;}
const angle=(c,p,w)=>(w?[w]:["Asc","MC","Dsc","IC"]).some(k=>gap(c.planets[p].lon,c.angles[k].lon)<=8);
function force(c,p){const x=c.planets[p],w=c.weights[p];if(["own","exalted"].includes(x.dignity))return 1;if(["detriment","fall"].includes(x.dignity))return -1;return w.easy-w.hard>=2?1:w.hard-w.easy>=2?-1:0;}
function atom(c,s){let m;s=s.trim();const no=s[0]==="-";if(no)s=s.slice(1);let r;
 if(m=s.match(/^H(\d+)([=>])(\d+)$/)){const n=TEN.filter(p=>c.planets[p].house==m[1]).length;r=m[2]==="="?n==m[3]:n>+m[3];}
 else if(m=s.match(/^C(\d+)%([\d,]+)$/))r=m[2].split(",").map(Number).includes(c.cusps[m[1]-1].sign);
 else if(m=s.match(/^E\.(\w+)([=>])(\d+)$/)){const n=(c.elements[m[1]]||c.modes[m[1]]).length;r=m[2]==="="?n==m[3]:n>+m[3];}
 else{m=s.match(/^([A-Z][\w,]*)([@%^=+~!*])(.*)$/);if(!m)throw Error("western code: "+s);const L=m[1].split(",").map(x=>name(c,x)),o=m[2],v=m[3];
  r=L.some(p=>{const x=c.planets[p];if(!x)throw Error("western code: "+s);if(o==="@")return v.split(",").map(Number).includes(x.house);if(o==="%")return v.split(",").map(Number).includes(x.sign);if(o==="^")return angle(c,p,v);
   if(o==="=")return v.split(",").some(z=>z==="retro"?x.retro:z==="combust"?p!=="Sun"&&gap(x.lon,c.planets.Sun.lon)<=8.5:z==="strong"?force(c,p)>0:z==="weak"?force(c,p)<0:x.dignity===z);
   return v.split(",").map(z=>name(c,z)).some(q=>{const k=kind(c,p,q);return o==="*"?!!k:k===o;});});}
 return no?!r:r;}
const test=(c,code)=>code.split("|").some(a=>a.split("&").every(x=>atom(c,x)));
const first=(c,code)=>{const m=code.split(/[|&]/)[0].match(/^-?([A-Z]\w*)(,[\w,]+)?[@%^=+~!*]/);if(!m||m[2]||/^[HCE](\d|\.)/.test(code))return null;return name(c,m[1]);};
function lists(dir){const o={};for(const f of fs.readdirSync(dir).filter(x=>/^\d+\.txt$/.test(x)).sort()){let k=null;for(const l of fs.readFileSync(path.join(dir,f),"utf8").split("\n")){let m;if(m=l.match(/^%list ([\w-]+)/)){k=m[1];o[k]=[];}else if(k&&(m=l.match(/^!(if|combo) (.*?) :: (.*?)((?: ~[+~xn!] .*?)?) \^ (.*) =([+\-~])([1-5])$/))){
  const mk={};m[4].split(/\s(?=~[+~xn!] )/).filter(Boolean).forEach(z=>mk[z.trim()[1]]=z.trim().slice(3));o[k].push({kind:m[1],say:m[2],mean:m[3],mk,tone:m[6],pts:+m[7]});}}}return o;}
const sent=s=>(s.match(/^.*?[.!?]["”]?(?= [A-Z"“]|$)/)||[s])[0];
// the five steps of Chapter 21
function weigh(c,L,C,names){const hit=[];for(const n of names){if(!L[n])throw Error("no list "+n);if(!C[n]||C[n].length!==L[n].length)throw Error(`codes.json: ${n} has ${C[n]&&C[n].length} codes, the list has ${L[n].length} lines`);
  L[n].forEach((x,i)=>{const [code,dn,up]=C[n][i].split(" ? ").map(z=>z.trim());if(test(c,code))hit.push({...x,code,parts:code.split("&"),down:!!dn&&dn!=="0"&&test(c,dn),up:!!up&&test(c,up)});});}
 const inside=(q,r)=>{if(q===r)return true;const a=q.match(/^([^@%^=+~!*]+)([@%=+~!*])(.+)$/),b=r.match(/^([^@%^=+~!*]+)([@%=+~!*])(.+)$/);return !!a&&!!b&&a[2]===b[2]&&b[1].split(",").every(z=>a[1].split(",").includes(z))&&b[3].split(",").every(z=>a[3].split(",").includes(z));};
 const cov=hit.filter(x=>x.kind==="combo").map(x=>x.code.split("|").filter(a=>test(c,a)).flatMap(a=>a.split("&")));
 const rows=hit.filter(x=>x.kind==="combo"||!cov.some(p=>x.code.split("|").some(a=>a.split("&").every(q=>p.some(r=>inside(q,r)))))).map(x=>{const p=first(c,x.code),said=/=/.test(x.code)&&!/^[HCE]/.test(x.code),f=x.kind==="if"&&p&&!said&&x.tone!=="~"?force(c,p):0,d=Math.sign((x.up?1:0)-(x.down?1:0)+(x.tone==="+"?f:-f)),n=Math.max(1,Math.min(5,x.pts+d));return {...x,p,f,n,d:n-x.pts};});
 // one planet that says two opposite things: only the difference stays
 const by={},notes=[];let S=0,Q=0,mx=0;rows.forEach((x,i)=>{const k=x.kind==="if"&&x.p||"_"+i,g=by[k]=by[k]||{p:x.p,s:0,q:0};if(x.tone==="+")g.s+=x.n;else if(x.tone==="-")g.q+=x.n;else mx+=x.n;});
 Object.values(by).forEach(g=>{if(g.s&&g.q){const r=g.s-g.q;notes.push([g.p,g.s,g.q,r]);if(r>=0){g.s=r;g.q=0;}else{g.q=-r;g.s=0;}}S+=g.s;Q+=g.q;});
 return {rows,notes,S,Q,mx,v:S+Q<3?"low":S>=2*Q?"yes":Q>=2*S?"no":S===Q?"even":"mix"};}
// two charts: "Sun~Moon" works in both directions, "Sun@7" is a planet of one person in the other person's house, "Asc=ok" the rising signs fit by element
function pair(D,a,b,L,C,names){const X=(D._pairs[a+"_"+b]||D._pairs[b+"_"+a]);if(!D._pairs[a+"_"+b])throw Error("no pair "+a+" "+b);const ac=D[a],bc=D[b];
 const K={conjunction:"+",trine:"~",sextile:"~",square:"!",opposition:"!"};
 const at=s=>{let m;if(m=s.match(/^Asc=(ok|no)$/)){const ok=(ac.cusps[0].sign+bc.cusps[0].sign)%2===0;return ok===(m[1]==="ok")?[["Asc",0,"Asc",1]]:[];}
  m=s.match(/^([A-Z][\w,]*)([@+~!*])(.+)$/);if(!m)throw Error("pair code: "+s);const o=m[2],out=[];
  for(const w of [0,1]){const me=w?bc:ac,you=w?ac:bc,P=m[1].split(",").map(x=>name(me,x));
   if(o==="@"){const h=(w?X.b_in_a:X.a_in_b);P.forEach(p=>{if(m[3].split(",").includes(String(h[p])))out.push([p,w,+h[p]]);});continue;}
   const Q=m[3].split(",").map(x=>name(you,x));X.aspects.forEach(z=>{const [p,q]=w?[z.b,z.a]:[z.a,z.b];if(P.includes(p)&&Q.includes(q)&&(o==="*"||K[z.type]===o)&&!out.some(t=>t[0]===q&&t[1]===1-w&&t[2]===p))out.push([p,w,q,1-w]);});}
  return out;};
 const hit=[];for(const n of names){if(!L[n]||!C[n]||L[n].length!==C[n].length)throw Error("pair list "+n+" "+(L[n]||[]).length+" "+(C[n]||[]).length);L[n].forEach((x,i)=>{for(const alt of C[n][i].split("|")){const parts=alt.split("&"),h=parts.map(at);if(h.every(z=>z.length)){hit.push({...x,parts,who:h.flat()});break;}}});}
 const key=z=>[z.slice(0,2),z.slice(2)].map(String).sort().join(),cov=new Set(hit.filter(x=>x.kind==="combo").flatMap(x=>x.who.map(key))),rows=hit.filter(x=>x.kind==="combo"||!x.who.every(z=>cov.has(key(z))));let S=0,Q=0,mx=0;rows.forEach(x=>{if(x.tone==="+")S+=x.pts;else if(x.tone==="-")Q+=x.pts;else mx+=x.pts;});
 return {rows,S,Q,mx,v:S+Q<3?"low":S>=2*Q?"yes":Q>=2*S?"no":S===Q?"even":"mix"};}
module.exports={pair,test,force,weigh,lists,sent,name,kind,TEN,RUL,angle};
