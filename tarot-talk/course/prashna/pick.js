// Chooses the question moments of the course from a pool of real sky moments (made with charts.py and score.py). node pick.js <folder with p,c,s files>
const fs=require("fs"),X=require("./ctx"),J=require("./judge"),D=process.argv[2]||"/tmp/s";
const Q=require("./questions");
const days=new Set(),day=z=>z.p[1]+"/"+z.p[2];
const rd=f=>JSON.parse(fs.readFileSync(D+"/"+f)),used=new Set();
function pool(ns){const a=[];for(const i of ns){const p=rd(`p${i}.json`),c=rd(`c${i}.json`),s=rd(`s${i}.json`);for(const k in c)a.push({k,p:p[k],c:c[k],s:s[k],x:X(c[k],s[k])});}return a;}
for(const [set,ns] of [["main",[1,2]],["practice",[3,4]]]){const P=pool(ns),charts={},score={},people={_today:"2026-12-23"},cases={},rise={},meet={};
 for(const [id,topic,level,want,te,th,qe,qh] of Q[set]){let b=null,bs=-1e9;
  for(const z of P){if(used.has(z.k)||days.has(day(z))||z.p[1]===12&&z.p[2]>22)continue;const o=J(z.x,topic);if(o.level!==level||o.fired.length<(topic==="wish"||want==="collect"?2:4)||o.fired.length>9)continue;const m=o.t4.t||"vs";if(want&&want!=="step"&&m!==want)continue;if(want==="step"&&!o.step)continue;
   const L=z.x.L;let v=Math.min(o.fired.length,7)-4*(rise[L]||0)-(want?0:2*(meet[m]||0))+(o.fired.some(f=>J.combo(f.r))?2:0)+(o.S&&o.Q?1:0)-(z.x.deg<2||z.x.deg>28?5:0);const w=z.x.time(o.H);if(w.v>18)v-=4;if(level===2&&o.t4.r===0)v-=2;if(o.l===o.x)v-=3;
   if(v>bs){bs=v;b={z,o,m};}}
  if(!b){console.log("none for",id);continue;}used.add(b.z.k);days.add(day(b.z));charts[id]=b.z.c;score[id]=b.z.s;people[id]=b.z.p;cases[id]={topic,t:[te,th],q:[qe,qh]};rise[b.z.x.L]=(rise[b.z.x.L]||0)+1;meet[b.m]=(meet[b.m]||0)+1;
  console.log(set,id,topic,level,b.m,X.SG[b.z.x.L-1],"sum",b.o.sum,"S",b.o.S,"Q",b.o.Q,"step",b.o.step,b.z.c.birth);}
 for(const [f,o] of [["people",people],["charts",charts],["score",score],["cases",cases]])fs.writeFileSync(`${__dirname}/${set}/${f}.json`,JSON.stringify(o,null,f==="cases"||f==="people"?1:0));}
